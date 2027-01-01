"""What happens to an order after checkout."""

import logging
from functools import partial

from django.db import transaction
from django.db.models import Prefetch, QuerySet
from django.utils import timezone

from shop.models import Order, OrderItem, Product

from . import bonuses, notifications

logger = logging.getLogger(__name__)

ORDER_ITEMS = Prefetch("items", OrderItem.objects.select_related("product"))


def with_items(orders: QuerySet[Order]) -> QuerySet[Order]:
    return orders.prefetch_related(ORDER_ITEMS)


def owned_products(user_id: int) -> set[int]:
    """The digital products that this person has paid for."""
    paid = OrderItem.objects.filter(
        order__user_id=user_id,
        order__status=Order.Status.PAID,
        product__kind=Product.Kind.DIGITAL,
    )
    return set(paid.values_list("product_id", flat=True))


def owns(user_id: int, product: Product) -> bool:
    return product.pk in owned_products(user_id)


@transaction.atomic
def mark_paid(code: str, external_id: str | None) -> Order:
    """Accept the order. Safe to call again."""
    order = Order.objects.select_for_update().get(code=code)
    if order.status != Order.Status.PENDING:
        return order
    order.status = Order.Status.PAID
    order.external_id = external_id
    order.paid_at = timezone.now()
    if order.method != Order.Method.STARS:
        order.step = Order.Step.MAKING
    if order.method in (Order.Method.CARD, Order.Method.TON):
        order.invite_bonus = bonuses.reward_inviter(order)
    order.save(update_fields=["status", "external_id", "paid_at", "step", "invite_bonus"])
    transaction.on_commit(partial(notifications.order_paid, order.pk), robust=True)
    return order


@transaction.atomic
def report_wrong_transfer(code: str, transfer: str, problem: str) -> None:
    """Money came that does not pay the order. Tells the admins once about every transfer."""
    order = Order.objects.select_for_update().get(code=code)
    if transfer in order.wrong_transfers:
        return
    order.wrong_transfers += f"{transfer}: {problem}\n"
    order.save(update_fields=["wrong_transfers"])
    logger.warning("Order %s, transfer %s: %s", code, transfer, problem)
    transaction.on_commit(partial(notifications.wrong_transfer, order, problem), robust=True)


@transaction.atomic
def move_to_step(code: str, step: str) -> None:
    order = Order.objects.select_for_update().get(code=code)
    if order.step is None:
        raise ValueError("Only paid goods can be made and delivered.")
    if order.step == step:
        return
    order.step = step
    order.save(update_fields=["step"])
    transaction.on_commit(partial(notifications.step_changed, order), robust=True)


@transaction.atomic
def mark_refunded(code: str) -> Order:
    """Close a refunded order and correct the bonuses. Safe to call again."""
    order = Order.objects.select_for_update().get(code=code)
    if order.status not in (Order.Status.PAID, Order.Status.REFUNDING):
        return order
    order.status = Order.Status.REFUNDED
    order.step = None
    order.save(update_fields=["status", "step"])
    if order.method == Order.Method.BONUSES:
        bonuses.give_back(order)
    if order.invite_bonus:
        bonuses.take_back_invite_bonus(order)
    return order
