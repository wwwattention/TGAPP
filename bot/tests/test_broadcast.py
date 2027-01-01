import asyncio
import unittest
from unittest import mock

from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError, TelegramRetryAfter
from aiogram.methods import (
    AnswerCallbackQuery,
    CopyMessage,
    EditMessageReplyMarkup,
    EditMessageText,
    SendMessage,
)

from config import ADMIN_IDS
from handlers.broadcast import Send
from services import broadcast

from .base import ANN, BotTestCase

BOSS = ANN | {"id": 9}


class BroadcastTest(BotTestCase):
    def setUp(self):
        super().setUp()
        ADMIN_IDS.add(BOSS["id"])
        self.addCleanup(ADMIN_IDS.discard, BOSS["id"])
        self.backend.user_ids.return_value = [1, 2, 3]
        self.errors = {}
        self.confirmed = False
        pace = mock.patch.object(broadcast, "INTERVAL", 0)
        pace.start()
        self.addCleanup(pace.stop)

    async def answer(self, method, request_timeout=None):
        await super().answer(method)
        if isinstance(method, CopyMessage) and self.errors.get(method.chat_id):
            raise self.errors[method.chat_id].pop()
        if isinstance(method, EditMessageReplyMarkup):
            if self.confirmed:
                raise TelegramBadRequest(method, "message is not modified")
            self.confirmed = True

    async def ask(self, sender=BOSS):
        post = self.message(sender, message_id=5, text="News")
        await self.feed(message=self.message(sender, text="/broadcast", reply_to_message=post))

    async def tap_send(self, sender=BOSS):
        data = Send(message_id=5).pack()
        query = {"id": "q", "chat_instance": "c", "data": data, "from": sender}
        await self.feed(callback_query=query | {"message": self.message(sender)})

    def recipients(self):
        return [call.chat_id for call in self.sent(CopyMessage)]

    async def test_shows_a_copy_and_asks_first(self):
        await self.ask()
        self.assertEqual(self.recipients(), [BOSS["id"]])
        [question] = self.sent(SendMessage)
        self.assertIn("People: 3", question.text)
        send = question.reply_markup.inline_keyboard[0][0]
        self.assertEqual(send.callback_data, Send(message_id=5).pack())

    async def test_sends_the_message_to_everybody(self):
        await self.tap_send()
        self.assertEqual(self.recipients(), [1, 2, 3])
        self.assertEqual({call.message_id for call in self.sent(CopyMessage)}, {5})
        self.assertEqual(self.sent(EditMessageText)[-1].text, "Sent: 3. Not delivered: 0.")

    async def test_waits_when_telegram_asks_and_counts_who_blocked_the_bot(self):
        self.errors = {
            1: [TelegramRetryAfter(mock.Mock(), "slow down", 0)] * 4,
            2: [TelegramForbiddenError(mock.Mock(), "blocked")],
        }
        await self.tap_send()
        self.assertEqual(sorted(self.recipients()), [1, 1, 1, 1, 1, 2, 3])
        self.assertEqual(self.sent(EditMessageText)[-1].text, "Sent: 2. Not delivered: 1.")

    async def test_a_second_tap_during_the_broadcast_is_refused(self):
        release = asyncio.Event()

        async def slow_user_ids():
            await release.wait()
            return [1, 2, 3]

        self.backend.user_ids.side_effect = slow_user_ids
        first = asyncio.create_task(self.tap_send())
        while not self.backend.user_ids.called:
            await asyncio.sleep(0)
        await self.tap_send()
        self.assertEqual(self.sent(AnswerCallbackQuery)[-1].text, "Another broadcast is running.")

        release.set()
        await first
        self.assertEqual(self.recipients(), [1, 2, 3])

    async def test_a_second_tap_after_the_broadcast_does_nothing(self):
        for _ in range(2):
            await self.tap_send()
        self.assertEqual(self.recipients(), [1, 2, 3])

    async def test_strangers_cannot_send(self):
        await self.ask(ANN)
        await self.tap_send(ANN)
        self.assertEqual(self.calls, [])


class PaceTest(unittest.IsolatedAsyncioTestCase):
    async def send_times(self, interval, pause=0):
        """When each send started, counted from the start of the broadcast."""
        clock = asyncio.get_running_loop().time
        start, times = clock(), []

        async def send(user_id):
            times.append(clock() - start)
            if pause and len(times) == 1:
                raise TelegramRetryAfter(mock.Mock(), "slow down", pause)

        with mock.patch.object(broadcast, "INTERVAL", interval):
            self.assertEqual(await broadcast.send_to_all(send, [1, 2, 3, 4]), 4)
        return times

    async def test_messages_never_go_faster_than_allowed(self):
        times = await self.send_times(interval=0.02)
        for number, time in enumerate(times):
            self.assertGreater(time, number * 0.02 - 0.005)

    async def test_a_flood_wait_stops_everybody(self):
        times = await self.send_times(interval=0.01, pause=0.2)
        # One send may already be on its way when Telegram asks to wait.
        self.assertGreater(times[2], 0.19)
        self.assertEqual(len(times), 5)
