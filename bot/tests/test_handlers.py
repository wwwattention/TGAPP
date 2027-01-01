from unittest import mock

from aiogram.exceptions import TelegramBadRequest
from aiogram.methods import AnswerPreCheckoutQuery, SendMessage, SendPhoto

from handlers import payments
from services.backend import BackendUnavailable
from texts import EN, RU

from .base import ANN, BotTestCase


class PaymentsTest(BotTestCase):
    async def pre_checkout(self, language="ru"):
        buyer = ANN | {"language_code": language}
        query = {"currency": "XTR", "total_amount": 50, "invoice_payload": "order"}
        await self.feed(pre_checkout_query={"id": "q", "from": buyer} | query)
        [answer] = self.sent(AnswerPreCheckoutQuery)
        self.calls.clear()
        return answer.ok, answer.error_message

    async def test_pre_checkout_lets_a_good_payment_through(self):
        self.backend.pre_checkout_error.return_value = ""
        self.assertEqual(await self.pre_checkout(), (True, None))

    async def test_a_refusal_speaks_the_language_of_the_buyer(self):
        for code in ("invalid_invoice", "already_paid", "not_sold", "already_owned"):
            self.backend.pre_checkout_error.return_value = code
            for language, texts in (("ru", RU), ("en", EN)):
                with self.subTest(code, language=language):
                    self.assertEqual(await self.pre_checkout(language), (False, texts[code]))

    async def test_no_money_is_taken_while_the_backend_is_down(self):
        self.backend.pre_checkout_error.side_effect = BackendUnavailable("down")
        self.assertEqual(await self.pre_checkout(), (False, RU["pay_later"]))

    async def test_a_payment_goes_to_the_outbox(self):
        payment = {
            "currency": "XTR",
            "total_amount": 50,
            "invoice_payload": "order",
            "telegram_payment_charge_id": "charge",
            "provider_payment_charge_id": "",
        }
        await self.feed(message=self.message(successful_payment=payment))
        path, data = self.outbox.put.call_args.args
        self.assertEqual((path, data["code"], data["charge_id"]), ("payments/", "order", "charge"))

    async def test_support_and_terms_answer(self):
        with (
            mock.patch.object(payments, "SUPPORT_CONTACT", "@help"),
            mock.patch.object(payments, "TERMS_URL", "https://example.com/terms"),
        ):
            await self.feed(message=self.message(text="/support"))
            await self.feed(message=self.message(text="/terms"))
        support, terms = self.sent(SendMessage)
        self.assertEqual(support.text, RU["support"])
        self.assertIn("https://example.com/terms", terms.text)


class StartTest(BotTestCase):
    async def test_answers_and_saves_the_inviter(self):
        await self.feed(message=self.message(text="/start ref_ABC"))
        [answer] = self.sent(SendPhoto)
        self.assertEqual(answer.caption, RU["welcome"])
        self.backend.save_user.assert_awaited_once_with(1, "ann", "Ann", "ref_ABC")

    async def test_answers_even_if_the_backend_is_down(self):
        self.backend.save_user.side_effect = BackendUnavailable("down")
        with self.assertLogs("handlers.start", "WARNING"):
            await self.feed(message=self.message(text="/start"))
        self.assertEqual(len(self.sent(SendPhoto)), 1)

    async def test_welcomes_even_if_the_reaction_fails(self):
        refusal = TelegramBadRequest(mock.Mock(), "REACTION_INVALID")
        with (
            mock.patch("aiogram.types.Message.react", side_effect=refusal),
            self.assertLogs("handlers.start", "WARNING"),
        ):
            await self.feed(message=self.message(text="/start"))
        self.assertEqual(len(self.sent(SendPhoto)), 1)

    def test_both_languages_have_the_same_texts(self):
        self.assertEqual(EN.keys(), RU.keys())
