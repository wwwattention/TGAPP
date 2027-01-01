"""How much one TON costs in our currency.

https://docs.tonconsole.com/tonapi/rest-api/rates
"""

import logging
from decimal import ROUND_DOWN, Decimal

import httpx
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)

URL = "https://tonapi.io/v2/rates"
# The coin of TON has been called Gram since June 2026, the network is still TON.
COIN = "gram"
EMULATOR_RATE = Decimal("3.18")
FRESH_SECONDS = 300
# Remember a failure too, or every visitor would wait for a dead service.
RETRY_SECONDS = 60
TIMEOUT_SECONDS = 3


def ton_rate() -> Decimal | None:
    """None when there is no wallet or no fresh rate: then TON is not offered."""
    if settings.EMULATOR:
        return EMULATOR_RATE
    if not settings.TON_WALLET:
        return None
    key = f"ton-rate:{settings.CURRENCY}"
    saved = cache.get(key)
    if saved is None:
        rate = fetch_rate()
        saved = str(rate or "")
        cache.set(key, saved, FRESH_SECONDS if rate else RETRY_SECONDS)
    return Decimal(saved) if saved else None


def fetch_rate() -> Decimal | None:
    params = {"tokens": COIN, "currencies": settings.CURRENCY.lower()}
    try:
        response = httpx.get(URL, params=params, timeout=TIMEOUT_SECONDS)
        response.raise_for_status()
        # We asked for one coin, so there is one answer.
        [coin] = response.json()["rates"].values()
        rate = Decimal(str(coin["prices"][settings.CURRENCY])).quantize(
            Decimal("0.0001"), ROUND_DOWN
        )
    except (httpx.HTTPError, ArithmeticError, AttributeError, KeyError, TypeError, ValueError) as e:
        logger.warning("No TON rate: %s", type(e).__name__)
        return None
    return rate if rate.is_finite() and rate > 0 else None
