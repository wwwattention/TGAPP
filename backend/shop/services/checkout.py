"""From a cart to an order."""

from uuid import UUID

from django.conf import settings
from django.db import IntegrityError, transaction

from config.errors import Refusal
from shop.models import Order, OrderItem, Product
from users.models import CustomUser

from . import bonuses, ton
from .orders import mark_paid, owns
from .ton_rate import ton_rate

GOODS_METHODS = (Order.Method.CARD, Order.Method.TON, Order.Method.BONUSES)


def is_offered(method: str) -> bool:
    if method == Order.Method.CARD:
        return bool(settings.PROVIDER_TOKEN) or settings.EMULATOR
    if method == Order.Method.TON:
        return ton_rate() is not None
    return True


def goods_methods() -> list[str]:
    return [method.value for method in GOODS_METHODS if is_offered(method)]


def create_order(user_id: int, key: UUID, **cart) -> Order:
    """The order of this attempt to buy. The same key gives the same order, charged once."""
    same = Order.objects.filter(user_id=user_id, key=key)
    if order := same.first():
        return order
    try:
        return place_order(user_id, key, **cart)
    except IntegrityError:
        # The same request, sent at the same moment, was faster.
        return same.get()


def place_order(
    user_id: int,
    key: UUID,
    items: list[dict],
    method: str,
    address: str = "",
    comment: str = "",
    language: str = "en",
) -> Order:
    """Only slugs and quantities come from the app, the prices are ours."""
    lines = find_lines(items)
    check_method(lines, method)
    if method == Order.Method.STARS:
        return create_digital_order(user_id, key, lines[0], language)

    if not address.strip():
        raise Refusal("address_required")
    total = sum(line.total for line in lines)
    order = Order(
        user_id=user_id,
        key=key,
        method=method,
        total=total,
        # May ask the network for the rate, so it happens before the transaction.
        ton_amount=ton.amount_for(total) if method == Order.Method.TON else None,
        address=address.strip(),
        comment=comment.strip(),
        language=language,
    )
    return create_goods_order(order, lines)


def find_lines(items: list[dict]) -> list[OrderItem]:
    products = Product.objects.filter(is_active=True).in_bulk(
        [item["slug"] for item in items], field_name="slug"
    )
    if len(products) < len(items):
        raise Refusal("not_sold")
    lines = []
    for item in items:
        product = products[item["slug"]]
        price = product.price_stars if product.kind == Product.Kind.DIGITAL else product.price
        lines.append(OrderItem(product=product, quantity=item["quantity"], price=price))
    return lines


def check_method(lines: list[OrderItem], method: str) -> None:
    kinds = {line.product.kind for line in lines}
    if method == Order.Method.STARS:
        # A digital product is bought alone, and one copy is enough.
        allowed = kinds == {Product.Kind.DIGITAL} and len(lines) == lines[0].quantity == 1
    else:
        allowed = kinds == {Product.Kind.GOODS} and is_offered(method)
    if not allowed:
        raise Refusal("method_not_allowed")


@transaction.atomic
def create_goods_order(order: Order, lines: list[OrderItem]) -> Order:
    save_with_lines(order, lines)
    if order.method == Order.Method.BONUSES:
        bonuses.pay(order)
        return mark_paid(order.code, None)
    return order


@transaction.atomic
def create_digital_order(user_id: int, key: UUID, line: OrderItem, language: str) -> Order:
    # Locks the buyer, so two taps cannot make two orders.
    CustomUser.objects.select_for_update().get(pk=user_id)
    if owns(user_id, line.product):
        raise Refusal("already_owned")
    # Two open invoices for one product could both be paid.
    order = Order.objects.filter(
        user_id=user_id,
        method=Order.Method.STARS,
        status=Order.Status.PENDING,
        total=line.price,
        items__product=line.product,
    ).first()
    if order is None:
        order = Order(
            user_id=user_id,
            key=key,
            method=Order.Method.STARS,
            total=line.price,
            language=language,
        )
        save_with_lines(order, [line])
    elif order.language != language:
        order.language = language
        order.save(update_fields=["language"])
    return order


def save_with_lines(order: Order, lines: list[OrderItem]) -> None:
    order.save()
    for line in lines:
        line.order = order
    OrderItem.objects.bulk_create(lines)
