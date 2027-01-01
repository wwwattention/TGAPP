import unittest
from datetime import UTC, datetime
from unittest import mock

from aiogram import Bot
from aiogram.types import Update

from bot import dispatcher
from services.backend import Backend

ANN = {"id": 1, "is_bot": False, "first_name": "Ann", "username": "ann", "language_code": "ru"}


class BotTestCase(unittest.IsolatedAsyncioTestCase):
    """Feeds real updates through all handlers and collects the calls of the Bot API."""

    def setUp(self):
        self.backend = mock.create_autospec(Backend, instance=True)
        self.outbox = mock.Mock()
        self.bot = Bot("1:test")
        self.calls = []
        patcher = mock.patch.object(Bot, "__call__", self.answer)
        patcher.start()
        self.addCleanup(patcher.stop)

    async def answer(self, method, request_timeout=None):
        self.calls.append(method)
        return mock.Mock()

    async def feed(self, **update):
        update = Update.model_validate({"update_id": 1, **update}, context={"bot": self.bot})
        await dispatcher.feed_update(self.bot, update, backend=self.backend, outbox=self.outbox)

    def message(self, sender=ANN, **fields):
        chat = {"id": sender["id"], "type": "private"}
        fields = {"message_id": 1, "date": datetime.now(UTC), "chat": chat, "from": sender} | fields
        if fields.get("text", "").startswith("/"):
            length = len(fields["text"].split()[0])
            fields["entities"] = [{"type": "bot_command", "offset": 0, "length": length}]
        return fields

    def sent(self, kind) -> list:
        return [call for call in self.calls if isinstance(call, kind)]
