import asyncio
import logging
from functools import partial

from aiogram import Bot, Dispatcher
from aiogram.exceptions import TelegramAPIError

from config import ADMIN_IDS, BACKEND_URL, BOT_SECRET, OUTBOX_PATH, TELEGRAM_BOT_TOKEN
from handlers import broadcast, payments, start
from services.backend import Backend
from services.outbox import Outbox

logger = logging.getLogger(__name__)

dispatcher = Dispatcher()
# Payments go first: no other handler may take a message that carries money.
dispatcher.include_routers(payments.router, broadcast.router, start.router)


async def tell_admins(bot: Bot, path: str, data: dict) -> None:
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(
                admin_id, f"The backend refused {path}. Check it by hand: {data}"
            )
        except TelegramAPIError as error:
            logger.warning("Admin %s got no message: %s", admin_id, type(error).__name__)


async def refuse_busy_bot(bot: Bot) -> None:
    """Polling needs the webhook gone, and that would cut off the project that set it."""
    if (await bot.get_webhook_info()).url:
        raise SystemExit(
            "This bot has a webhook, another project uses it. Take a new bot from @BotFather, "
            "or remove the webhook yourself with the deleteWebhook method."
        )


async def main() -> None:
    if not TELEGRAM_BOT_TOKEN or not BOT_SECRET:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN and BOT_SECRET in .env")

    bot = Bot(TELEGRAM_BOT_TOKEN)
    async with bot:
        await refuse_busy_bot(bot)
    backend = Backend(BACKEND_URL, BOT_SECRET)
    outbox = Outbox(OUTBOX_PATH, backend, partial(tell_admins, bot))

    sender = asyncio.create_task(outbox.run())
    try:
        await dispatcher.start_polling(bot, backend=backend, outbox=outbox)
    finally:
        sender.cancel()
        await backend.close()
        outbox.close()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )
    asyncio.run(main())
