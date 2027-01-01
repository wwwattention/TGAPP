import asyncio
import logging
from collections.abc import Awaitable, Callable

from aiogram.exceptions import TelegramAPIError, TelegramRetryAfter

logger = logging.getLogger(__name__)

# Telegram allows about 30 messages a second, the rest is left for normal answers.
INTERVAL = 1 / 25


class Pace:
    """Lets the sends through one at a time. A pause stops all of them."""

    def __init__(self):
        self._next = 0.0

    async def turn(self) -> None:
        now = asyncio.get_running_loop().time()
        start = max(now, self._next)
        self._next = start + INTERVAL
        await asyncio.sleep(start - now)

    def pause(self, seconds: float) -> None:
        until = asyncio.get_running_loop().time() + seconds
        self._next = max(self._next, until)


async def send_to_all(send: Callable[[int], Awaitable], user_ids: list[int]) -> int:
    """Send one message to everybody. Returns how many people got it."""
    pace = Pace()

    async def deliver(user_id: int) -> bool:
        while True:
            try:
                await send(user_id)
                return True
            except TelegramRetryAfter as error:
                pace.pause(error.retry_after)
                await pace.turn()
            except TelegramAPIError as error:
                # Mostly people who blocked the bot. After a network error the
                # message may have arrived, so it is not sent again.
                logger.info("Not delivered to %s: %s", user_id, type(error).__name__)
                return False

    async with asyncio.TaskGroup() as group:
        tasks = []
        for user_id in user_ids:
            await pace.turn()
            tasks.append(group.create_task(deliver(user_id)))
    return sum(task.result() for task in tasks)
