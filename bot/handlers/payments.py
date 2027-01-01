import logging

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message, PreCheckoutQuery

from config import SUPPORT_CONTACT, TERMS_URL
from services.backend import Backend, BackendRefused, BackendUnavailable
from services.outbox import Outbox
from texts import text

logger = logging.getLogger(__name__)
router = Router()


@router.pre_checkout_query()
async def pre_checkout(query: PreCheckoutQuery, backend: Backend) -> None:
    """The last chance to stop a payment."""
    try:
        code = await backend.pre_checkout_error(
            query.invoice_payload, query.from_user.id, query.currency, query.total_amount
        )
        error = text(code, query.from_user.language_code) if code else None
    except (BackendUnavailable, BackendRefused) as reason:
        logger.error("Pre checkout failed: %s", reason)
        error = text("pay_later", query.from_user.language_code)
    await query.answer(ok=not error, error_message=error)


@router.message(F.successful_payment)
async def successful_payment(message: Message, outbox: Outbox) -> None:
    payment = message.successful_payment
    outbox.put(
        "payments/",
        {
            "code": payment.invoice_payload,
            "user_id": message.from_user.id,
            "currency": payment.currency,
            "amount": payment.total_amount,
            "charge_id": payment.telegram_payment_charge_id,
        },
    )


@router.message(F.refunded_payment)
async def refunded_payment(message: Message, outbox: Outbox) -> None:
    charge_id = message.refunded_payment.telegram_payment_charge_id
    outbox.put("refunds/", {"charge_id": charge_id})


# Telegram requires a bot that takes payments to answer these commands.
@router.message(Command("paysupport", "support"))
async def pay_support(message: Message) -> None:
    if not SUPPORT_CONTACT:
        logger.error("Set SUPPORT_CONTACT in .env, /paysupport has nothing to say")
        return
    await message.answer(text("support", message.from_user.language_code))


@router.message(Command("terms"))
async def terms(message: Message) -> None:
    if not TERMS_URL:
        logger.error("Set TERMS_URL in .env, /terms has nothing to say")
        return
    await message.answer(text("terms", message.from_user.language_code, url=TERMS_URL))
