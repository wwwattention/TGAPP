from django.conf import settings
from django.db.models import Q, prefetch_related_objects
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import NotFound
from rest_framework.generics import ListAPIView, get_object_or_404
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from config.views import OpenView
from telegram.bot_view import BotView

from .models import Order, Product
from .pagination import OrderPagination
from .serializers import (
    ChapterSerializer,
    CheckoutResultSerializer,
    CheckoutSerializer,
    ManifestSerializer,
    OrderSerializer,
    PaymentSerializer,
    PreCheckoutSerializer,
    ProductSerializer,
    RefundSerializer,
)
from .services import invoices, stars, ton
from .services.checkout import create_order
from .services.orders import ORDER_ITEMS, owned_products, owns, with_items


def language_of(request) -> str:
    return "ru" if request.headers.get("Accept-Language", "").startswith("ru") else "en"


def way_to_pay(order: Order) -> dict:
    """What the app needs to take the money. Empty when there is nothing to pay any more."""
    if order.status == Order.Status.PENDING:
        if order.method in invoices.KINDS:
            return {"invoice_link": invoices.invoice_link(order)}
        if order.method == Order.Method.TON and ton.price_holds(order):
            return {"transfer": ton.transfer_for(order)}
    return {}


class ProductListView(APIView):
    @extend_schema(responses=ProductSerializer(many=True))
    def get(self, request):
        owned = owned_products(request.user.pk)
        # What is bought stays with the buyer, also when it is off sale.
        products = Product.objects.filter(Q(is_active=True) | Q(pk__in=owned))
        context = {"language": language_of(request), "owned": owned}
        return Response(ProductSerializer(products, many=True, context=context).data)


class ChapterListView(APIView):
    """What is inside a digital product. Before buying, only the titles."""

    @extend_schema(responses=ChapterSerializer(many=True))
    def get(self, request, slug):
        product = get_object_or_404(Product, slug=slug)
        owned = owns(request.user.pk, product)
        if not (product.is_active or owned):
            raise NotFound
        context = {"language": language_of(request), "owned": owned}
        return Response(ChapterSerializer(product.chapters, many=True, context=context).data)


class OrderListView(ListAPIView):
    """GET is the history of the buyer, POST is the checkout."""

    serializer_class = OrderSerializer
    pagination_class = OrderPagination
    throttle_scope = "checkout"
    # The schema reads the model from here.
    queryset = Order.objects.none()

    def get_throttles(self):
        return [ScopedRateThrottle()] if self.request.method == "POST" else []

    def get_serializer_context(self):
        return super().get_serializer_context() | {"language": language_of(self.request)}

    def get_queryset(self):
        paid = Q(status__in=(Order.Status.PAID, Order.Status.REFUNDING, Order.Status.REFUNDED))
        # The transfer may be on its way, the buyer has to find such an order again.
        waiting = Q(
            method=Order.Method.TON,
            status=Order.Status.PENDING,
            created_at__gt=timezone.now() - ton.PRICE_HOLDS,
        )
        return with_items(Order.objects.filter(paid | waiting, user=self.request.user))

    @extend_schema(request=CheckoutSerializer, responses={201: CheckoutResultSerializer})
    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = create_order(
            request.user.pk, **serializer.validated_data, language=language_of(request)
        )
        # One query for the invoice and for the answer.
        prefetch_related_objects([order], ORDER_ITEMS)
        result = {"order": order} | way_to_pay(order)
        answer = CheckoutResultSerializer(result, context=self.get_serializer_context())
        return Response(answer.data, status=status.HTTP_201_CREATED)


class OrderView(APIView):
    @extend_schema(responses=OrderSerializer)
    def get(self, request, code):
        order = get_object_or_404(with_items(Order.objects.filter(user=request.user)), code=code)
        context = {"language": language_of(request)}
        return Response(OrderSerializer(ton.refresh(order), context=context).data)


class TonConnectManifestView(OpenView):
    """Tells a wallet which app asks for the payment."""

    @extend_schema(responses=ManifestSerializer)
    def get(self, request):
        origin = request.build_absolute_uri("/").rstrip("/")
        manifest = {"url": origin, "name": settings.APP_NAME, "iconUrl": f"{origin}/icon.png"}
        # Some wallets are web pages and read this file from their own domain.
        return Response(manifest, headers={"Access-Control-Allow-Origin": "*"})


class PreCheckoutView(BotView):
    serializer_class = PreCheckoutSerializer

    def post(self, request):
        return Response({"error": invoices.pre_checkout_error(**self.validated(request))})


class PaymentView(BotView):
    serializer_class = PaymentSerializer

    def post(self, request):
        order = invoices.apply_payment(**self.validated(request))
        return Response({"status": order.status})


class RefundView(BotView):
    serializer_class = RefundSerializer

    def post(self, request):
        stars.apply_refund(**self.validated(request))
        return Response({"status": "ok"})
