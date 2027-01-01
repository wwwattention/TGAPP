"""Payments in Telegram Stars, the only currency allowed for digital products.

https://core.telegram.org/bots/payments-stars
"""

import logging

from django.conf import settings
from django.db import transaction

from shop.models import Order
from telegram import bot_api

from .orders import mark_refunded

logger = logging.getLogger(__name__)

CURRENCY = "XTR"


def invoice(order: Order) -> dict:
    title, text = order.items.all()[0].product.words(order.language)
    return {
        "title": title,
        "description": text,
        "currency": CURRENCY,
        "prices": [{"label": title, "amount": order.total}],
    }


def refund(code: str) -> None:
    """Return the Stars, then close the order."""
    with transaction.atomic():
        order = Order.objects.select_for_update().get(code=code)
        if order.method != Order.Method.STARS or order.status not in (
            Order.Status.PAID,
            Order.Status.REFUNDING,
        ):
            raise ValueError("Only a paid Stars order can be refunded in Stars.")
        order.status = Order.Status.REFUNDING
        order.save(update_fields=["status"])

    # Outside the transaction: a slow network must not hold the row lock.
    # If the answer is lost, the order stays in "refunding" and can be retried.
    if not settings.EMULATOR:
        try:
            bot_api.call(
                "refundStarPayment",
                user_id=order.user_id,
                telegram_payment_charge_id=order.external_id,
            )
        except bot_api.TelegramError as error:
            if "CHARGE_ALREADY_REFUNDED" not in str(error):
                raise
    mark_refunded(code)


def apply_refund(charge_id: str) -> None:
    """Telegram told the bot about a refund, maybe one made outside the admin."""
    order = Order.objects.filter(external_id=charge_id, method=Order.Method.STARS).first()
    if order is None:
        logger.warning("Refund for an unknown charge")
        return
    mark_refunded(order.code)
