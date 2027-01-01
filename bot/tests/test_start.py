import unittest
from unittest import mock

from aiogram import Bot

from bot import refuse_busy_bot


class BusyBotTest(unittest.IsolatedAsyncioTestCase):
    def bot(self, webhook):
        bot = mock.create_autospec(Bot, instance=True)
        bot.get_webhook_info.return_value = mock.Mock(url=webhook)
        return bot

    async def test_a_bot_of_another_project_is_left_alone(self):
        bot = self.bot("https://game.example/hook")
        with self.assertRaisesRegex(SystemExit, "another project uses it"):
            await refuse_busy_bot(bot)
        bot.delete_webhook.assert_not_called()

    async def test_a_free_bot_may_start(self):
        await refuse_busy_bot(self.bot(""))
