"""Payments in TON for goods.

The app sends a transfer with the order code as its comment. The server never
trusts the app that it was sent: it looks for the transfer on the chain.
"""

import base64
import logging
from datetime import timedelta
from decimal import ROUND_UP, Decimal

import httpx
from django.conf import settings
from django.core.cache import cache
from django.db.models import QuerySet
from django.utils import timezone

from config.errors import Refusal
from shop.models import Order

from .orders import mark_paid, report_wrong_transfer, with_items
from .ton_rate import ton_rate

logger = logging.getLogger(__name__)

HOSTS = {"mainnet": "https://toncenter.com", "testnet": "https://testnet.toncenter.com"}
# Transfers come from the network in order, a small overlap covers clock drift.
OVERLAP_SECONDS = 600
# The app asks about its order often, the free API of the chain allows little.
CHECK_EVERY_SECONDS = 5
# The rate moves, so the amount fixed at checkout is good only for this long.
PRICE_HOLDS = timedelta(hours=1)
# Late transfers do not pay, but somebody has to know about them. Later nobody looks.
WAIT = timedelta(days=3)
PAGE = 1000
MAX_PAGES = 20
NANO = 10**9


class ChainUnavailable(Exception):
    pass


def amount_for(total: int) -> Decimal:
    """The price in TON for a total in cents, rounded up to 0.01 TON."""
    rate = ton_rate()
    if rate is None:
        raise Refusal("method_not_allowed")
    return (Decimal(total) / 100 / rate).quantize(Decimal("0.01"), ROUND_UP)


def price_holds(order: Order) -> bool:
    return timezone.now() < order.created_at + PRICE_HOLDS


def nanotons(order: Order) -> int:
    return int(order.ton_amount * NANO)


def comment_payload(text: str) -> str:
    """A transfer comment as TON Connect wants it: one cell, in a bag of cells, in base64."""
    data = b"\0\0\0\0" + text.encode()
    if len(data) > 127:
        raise ValueError("A comment must fit in one cell.")
    cell = bytes([0, len(data) * 2]) + data
    # magic, one byte sizes, 1 cell, 1 root, 0 absent, total size, root index
    header = bytes.fromhex("b5ee9c72") + bytes([1, 1, 1, 1, 0, len(cell), 0])
    return base64.b64encode(header + cell).decode()


def fetch_transactions(since: int) -> list[dict]:
    """What happened on our wallet since the given time.

    https://docs.ton.org/ecosystem/api/toncenter/v3/blockchain-data/get-transactions
    """
    headers = {"X-API-Key": settings.TONCENTER_API_KEY} if settings.TONCENTER_API_KEY else {}
    params = {"account": settings.TON_WALLET, "start_utime": since, "limit": PAGE, "sort": "desc"}
    transactions: list[dict] = []
    try:
        for page in range(MAX_PAGES):
            response = httpx.get(
                f"{HOSTS[settings.TON_NETWORK]}/api/v3/transactions",
                params=params | {"offset": page * PAGE},
                headers=headers,
                timeout=10,
            )
            response.raise_for_status()
            rows = response.json()["transactions"]
            transactions += rows
            if len(rows) < PAGE:
                break
    except (httpx.HTTPError, KeyError, ValueError) as error:
        logger.warning("TON check failed: %s", type(error).__name__)
        raise ChainUnavailable from error
    return transactions


def received(transaction: dict) -> tuple[str, int]:
    """The comment and the nanotons that stayed on our wallet."""
    message = transaction.get("in_msg") or {}
    # A bounce phase means the money went back to the buyer. "aborted" alone does not:
    # a wallet without code aborts every transfer and still keeps the money.
    if transaction["description"].get("bounce") or message.get("bounced"):
        return "", 0
    content = message.get("message_content") or {}
    comment = (content.get("decoded") or {}).get("comment") or ""
    return comment.strip(), int(message.get("value") or 0)


def waiting_orders() -> QuerySet[Order]:
    return Order.objects.filter(
        method=Order.Method.TON,
        status=Order.Status.PENDING,
        created_at__gte=timezone.now() - WAIT,
    )


def find_problem(order: Order, amount: int, sent_at: int) -> str:
    """Why this transfer does not pay the order. Empty when it does."""
    came = f"{(Decimal(amount) / NANO).normalize():f} GRAM came"
    if amount < nanotons(order):
        return f"{came}, the price is {order.ton_amount.normalize():f}"
    if sent_at > (order.created_at + PRICE_HOLDS).timestamp():
        return f"{came} later than an hour after the checkout"
    return ""


def settle_orders() -> int:
    """Mark the orders whose transfer has arrived. Returns how many."""
    waiting = {order.code: order for order in waiting_orders()}
    if not waiting:
        return 0
    since = int(min(order.created_at for order in waiting.values()).timestamp()) - OVERLAP_SECONDS
    settled = 0
    # Oldest first: a wrong transfer is reported even if the right one came after it.
    for transaction in reversed(fetch_transactions(since)):
        code, amount = received(transaction)
        order = waiting.get(code)
        if not amount or order is None or transaction["hash"] in order.wrong_transfers:
            continue
        if problem := find_problem(order, amount, transaction["now"]):
            report_wrong_transfer(code, transaction["hash"], problem)
            continue
        del waiting[code]
        mark_paid(code, transaction["hash"])
        settled += 1
    return settled


def refresh(order: Order) -> Order:
    """The order after a look at the chain, if there is a reason to look."""
    waiting = order.method == Order.Method.TON and order.status == Order.Status.PENDING
    # One key for all buyers: the limit of the network is for all of them together.
    if waiting and settings.TON_WALLET and cache.add("ton-check", True, CHECK_EVERY_SECONDS):
        try:
            settle_orders()
        except ChainUnavailable:
            return order
        return with_items(Order.objects.filter(pk=order.pk)).get()
    return order


def transfer_for(order: Order) -> dict[str, str]:
    return {
        "address": settings.TON_WALLET,
        "network": settings.TON_NETWORK,
        "amount": str(nanotons(order)),
        "payload": comment_payload(order.code),
    }
