"""Payments by card for goods, through a payment provider connected in @BotFather."""

from django.conf import settings

from shop.models import Order
from shop.texts import text

# https://core.telegram.org/bots/api#createinvoicelink
MAX_DESCRIPTION = 255


def invoice(order: Order) -> dict:
    prices = [
        {"label": item.label(order.language), "amount": item.total} for item in order.items.all()
    ]
    return {
        "title": text("invoice", order.language, number=order.pk),
        "description": ", ".join(price["label"] for price in prices)[:MAX_DESCRIPTION],
        "currency": settings.CURRENCY,
        "prices": prices,
        "provider_token": settings.PROVIDER_TOKEN,
    }
