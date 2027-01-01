"""Plays the part of Telegram on a developer machine.

These endpoints are added only when settings.EMULATOR is on. They sign users
in and mark orders as paid without money, so never include them elsewhere.
"""

import uuid

from django.conf import settings
from django.core.cache import cache
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response

from config.errors import Refusal
from config.views import OpenView
from shop.models import Order
from shop.services import invoices
from shop.services.orders import mark_paid, with_items
from telegram.bot_api import EMULATOR_CHAT
from telegram.init_data import sign_init_data


class PersonSerializer(serializers.Serializer):
    id = serializers.IntegerField(min_value=1, default=1)
    name = serializers.CharField(default="Alex")
    username = serializers.CharField(default="alex", allow_blank=True)
    language = serializers.CharField(default="en")
    start_param = serializers.CharField(default="", allow_blank=True)


@extend_schema(exclude=True)
class InitDataView(OpenView):
    def get(self, request):
        serializer = PersonSerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        person = serializer.validated_data
        user = {
            "id": person["id"],
            "first_name": person["name"],
            "username": person["username"],
            "language_code": person["language"],
        }
        init_data = sign_init_data(user, settings.TELEGRAM_BOT_TOKEN, person["start_param"])
        return Response({"init_data": init_data})


@extend_schema(exclude=True)
class InvoiceView(OpenView):
    """What the payment sheet shows, and what happens when it is confirmed."""

    def get_order(self, code) -> Order:
        orders = with_items(Order.objects.filter(method__in=invoices.KINDS))
        return get_object_or_404(orders, code=code)

    def get(self, request, code):
        order = self.get_order(code)
        invoice = invoices.invoice_for(order)
        return Response(
            {
                "title": invoice["title"],
                "lines": invoice["prices"],
                "amount": order.total,
                "currency": invoice["currency"],
            }
        )

    def post(self, request, code):
        order = self.get_order(code)
        payment = {
            "code": code,
            "user_id": order.user_id,
            "currency": invoices.invoice_for(order)["currency"],
            "amount": order.total,
        }
        # The same two steps that the real bot goes through.
        if invoices.pre_checkout_error(**payment):
            raise Refusal("payment_failed")
        invoices.apply_payment(**payment, charge_id=f"dev-{uuid.uuid4().hex}")
        return Response({"status": "paid"})


@extend_schema(exclude=True)
class TransferView(OpenView):
    """Pretends that a TON transfer has arrived."""

    def post(self, request, code):
        order = get_object_or_404(Order, code=code, method=Order.Method.TON)
        mark_paid(order.code, f"dev-{uuid.uuid4().hex}")
        return Response({"status": "paid"})


@extend_schema(exclude=True)
class MessagesView(OpenView):
    """The last messages of the bot, oldest first."""

    def get(self, request):
        return Response(cache.get(EMULATOR_CHAT, []))
