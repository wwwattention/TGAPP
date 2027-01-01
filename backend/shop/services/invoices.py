"""Invoices of Telegram: one path for cards and for Stars.

https://core.telegram.org/bots/payments
"""

import logging

from django.conf import settings

from config.errors import Refusal, TryLater
from shop.models import Order
from telegram import bot_api

from . import card, stars
from .orders import mark_paid, owns, with_items

logger = logging.getLogger(__name__)

KINDS = {Order.Method.CARD: card, Order.Method.STARS: stars}


def invoice_for(order: Order) -> dict:
    """What the buyer sees: the title, the lines with prices, the currency."""
    return KINDS[order.method].invoice(order)


def invoice_link(order: Order) -> str:
    if settings.EMULATOR:
        return f"https://t.me/$dev-{order.code}"
    try:
        return bot_api.call("createInvoiceLink", payload=order.code, **invoice_for(order))
    except bot_api.TelegramError as error:
        logger.error("No invoice link for order %s: %s", order.code, error)
        raise TryLater from error


def find_order(code: str, user_id: int, currency: str, amount: int) -> Order | None:
    """The order that this payment is for, only if everything matches."""
    method = {settings.CURRENCY: Order.Method.CARD, stars.CURRENCY: Order.Method.STARS}.get(
        currency
    )
    orders = Order.objects.filter(code=code, user_id=user_id, total=amount, method=method)
    return with_items(orders).first()


def pre_checkout_error(code: str, user_id: int, currency: str, amount: int) -> str:
    """Why Telegram must not take the money. Empty when it may."""
    order = find_order(code, user_id, currency, amount)
    if order is None:
        return "invalid_invoice"
    if order.status != Order.Status.PENDING:
        return "already_paid"
    products = [item.product for item in order.items.all()]
    if not all(product.is_active for product in products):
        return "not_sold"
    if order.method == Order.Method.STARS and owns(user_id, products[0]):
        return "already_owned"
    return ""


def apply_payment(code: str, user_id: int, currency: str, amount: int, charge_id: str) -> Order:
    """The money has been taken. Telegram may report it more than once.

    A mismatch means money came in and there is nothing to give for it: a person must look.
    """
    if find_order(code, user_id, currency, amount) is None:
        logger.error("Payment %s does not match order %s", charge_id, code)
        raise Refusal("mismatch")
    order = mark_paid(code, charge_id)
    if order.external_id != charge_id:
        logger.error("Payment %s is a second one for order %s", charge_id, code)
        raise Refusal("mismatch")
    return order
