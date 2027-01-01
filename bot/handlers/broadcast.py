import asyncio
import logging

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.filters.callback_data import CallbackData
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from config import ADMIN_IDS
from handlers.start import open_app
from services.backend import Backend, BackendRefused, BackendUnavailable
from services.broadcast import send_to_all

logger = logging.getLogger(__name__)
router = Router()
router.message.filter(F.from_user.id.in_(ADMIN_IDS))
router.callback_query.filter(F.from_user.id.in_(ADMIN_IDS))

sending = asyncio.Lock()


class Send(CallbackData, prefix="broadcast"):
    message_id: int


CANCEL = "broadcast-cancel"


def confirm(message_id: int) -> InlineKeyboardMarkup:
    send = InlineKeyboardButton(text="Send", callback_data=Send(message_id=message_id).pack())
    cancel = InlineKeyboardButton(text="Cancel", callback_data=CANCEL)
    return InlineKeyboardMarkup(inline_keyboard=[[send, cancel]])


def with_button(language: str | None) -> InlineKeyboardMarkup | None:
    button = open_app(language)
    return InlineKeyboardMarkup(inline_keyboard=[[button]]) if button else None


@router.message(Command("broadcast"), F.reply_to_message)
async def preview(message: Message, bot: Bot, backend: Backend) -> None:
    source = message.reply_to_message.message_id
    keyboard = with_button(message.from_user.language_code)
    try:
        people = len(await backend.user_ids())
        await bot.copy_message(message.chat.id, message.chat.id, source, reply_markup=keyboard)
    except (BackendUnavailable, BackendRefused) as error:
        logger.error("No list of users: %s", error)
        await message.answer("The backend does not answer. Try again later.")
    except TelegramBadRequest:
        await message.answer("Telegram cannot copy this message. Try another one.")
    else:
        await message.answer(
            f"This is how it will look. People: {people}.", reply_markup=confirm(source)
        )


@router.message(Command("broadcast"))
async def explain(message: Message) -> None:
    await message.answer("Write a message here, then reply to it with /broadcast.")


@router.callback_query(Send.filter())
async def start_sending(
    query: CallbackQuery, callback_data: Send, bot: Bot, backend: Backend
) -> None:
    if sending.locked():
        await query.answer("Another broadcast is running.", show_alert=True)
        return
    async with sending:
        try:
            # Telegram refuses to remove the buttons twice, so a second tap ends here.
            await query.message.edit_reply_markup(reply_markup=None)
            await query.answer()
            user_ids = await backend.user_ids()
        except TelegramBadRequest:
            return
        except (BackendUnavailable, BackendRefused) as error:
            logger.error("No list of users: %s", error)
            await query.message.edit_text("The backend does not answer. Nothing was sent.")
            return

        await query.message.edit_text(f"Sending. People: {len(user_ids)}.")
        keyboard = with_button(query.from_user.language_code)
        chat_id = query.message.chat.id
        sent = await send_to_all(
            lambda user_id: bot.copy_message(
                user_id, chat_id, callback_data.message_id, reply_markup=keyboard
            ),
            user_ids,
        )
        await query.message.edit_text(f"Sent: {sent}. Not delivered: {len(user_ids) - sent}.")


@router.callback_query(F.data == CANCEL)
async def cancel(query: CallbackQuery) -> None:
    await query.answer()
    await query.message.edit_text("Cancelled.")
