"""Refunds that a person starts in the admin."""

from shop.models import Order

from . import stars
from .orders import mark_refunded


def refund_now(order: Order) -> None:
    """Send the Stars or the bonuses back."""
    if order.method == Order.Method.STARS:
        stars.refund(order.code)
    elif order.method == Order.Method.BONUSES:
        close_paid(order)
    else:
        raise ValueError(
            "Nothing was sent. Return card and TON money by hand, then mark the order as refunded."
        )


def record_manual_refund(order: Order) -> None:
    """The money of a card or TON order is already back, only the order is still open."""
    if order.method not in (Order.Method.CARD, Order.Method.TON):
        raise ValueError("Stars and bonuses go back by themselves, use the other refund action.")
    close_paid(order)


def close_paid(order: Order) -> None:
    if order.status != Order.Status.PAID:
        raise ValueError("Only a paid order can be refunded.")
    mark_refunded(order.code)
