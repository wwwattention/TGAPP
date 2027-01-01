from unittest import mock

from django.test import override_settings

from shop.models import Order, Product
from shop.services import stars
from telegram.bot_api import TelegramError

from .base import CART, CART_TOTAL, ShopTestCase

BOT = {"X-Bot-Secret": "s3cret"}


@override_settings(BOT_SECRET="s3cret", EMULATOR=False, PROVIDER_TOKEN="1:TEST", CURRENCY="EUR")
class InvoiceTestCase(ShopTestCase):
    def open_invoice(self, cart, method, **extra):
        """The payment that Telegram would report, and the invoice we have asked for."""
        with mock.patch("telegram.bot_api.call", return_value="https://t.me/$x") as call:
            answer = self.buy(cart, method, **extra).json()
        self.assertEqual(answer["invoice_link"], "https://t.me/$x")
        payment = {
            "code": answer["order"]["code"],
            "user_id": 1,
            "currency": call.call_args.kwargs["currency"],
            "amount": answer["order"]["total"],
            "charge_id": "charge-1",
        }
        return payment, call.call_args.kwargs

    def bot(self, path, data):
        return self.client.post(f"/api/bot/{path}/", data, "application/json", headers=BOT)

    def pre_checkout(self, payment, **change):
        return self.bot("pre-checkout", payment | change).json()["error"]


class CardTest(InvoiceTestCase):
    def test_the_invoice_has_a_line_for_every_item(self):
        payment, invoice = self.open_invoice(CART, "card", language="ru")
        number = Order.objects.get().pk
        self.assertEqual(
            invoice,
            {
                "title": f"Заказ {number}",
                "description": "2 × Латте, 1 × Круассан",
                "payload": payment["code"],
                "currency": "EUR",
                "prices": [
                    {"label": "2 × Латте", "amount": 900},
                    {"label": "1 × Круассан", "amount": 340},
                ],
                "provider_token": "1:TEST",
            },
        )

    def test_a_payment_starts_the_work(self):
        payment, _ = self.open_invoice(CART, "card")
        self.assertEqual(self.pre_checkout(payment), "")
        self.assertEqual(self.bot("payments", payment).json(), {"status": "paid"})
        self.assertEqual(self.look(payment["code"])["step"], "making")

    def test_cents_cannot_be_paid_with_stars(self):
        payment, _ = self.open_invoice(CART, "card")
        self.assertEqual(self.pre_checkout(payment, currency="XTR"), "invalid_invoice")
        self.assertRefused(self.bot("payments", payment | {"currency": "XTR"}), "mismatch")


class StarsTest(InvoiceTestCase):
    def test_the_invoice_is_in_stars(self):
        payment, invoice = self.open_invoice({"guide": 1}, "stars")
        self.assertEqual(
            (invoice["currency"], invoice["payload"], invoice["prices"]),
            ("XTR", payment["code"], [{"label": "Guide", "amount": 150}]),
        )

    def test_a_guide_bought_through_another_invoice_is_not_sold_again(self):
        old, _ = self.open_invoice({"guide": 1}, "stars")
        Product.objects.filter(slug="guide").update(price_stars=99)
        new, _ = self.open_invoice({"guide": 1}, "stars")
        self.bot("payments", new)
        self.assertEqual(self.pre_checkout(old), "already_owned")


class PaymentTest(InvoiceTestCase):
    """The same for cards and for Stars."""

    def setUp(self):
        super().setUp()
        self.payment, _ = self.open_invoice(CART, "card")

    def status(self):
        return Order.objects.get().status

    def test_an_invoice_that_does_not_match_is_refused(self):
        for change in (
            {"user_id": 2},
            {"amount": CART_TOTAL - 1},
            {"currency": "USD"},
            {"code": "no"},
        ):
            with self.subTest(change), self.assertLogs("shop.services.invoices", "ERROR"):
                self.assertEqual(self.pre_checkout(self.payment, **change), "invalid_invoice")
                self.assertRefused(self.bot("payments", self.payment | change), "mismatch")
        self.assertEqual(self.status(), "pending")

    def test_a_paid_order_is_not_paid_again(self):
        self.bot("payments", self.payment)
        self.assertEqual(self.pre_checkout(self.payment), "already_paid")

    def test_a_product_taken_off_sale_stops_the_payment(self):
        Product.objects.filter(slug="croissant").update(is_active=False)
        self.assertEqual(self.pre_checkout(self.payment), "not_sold")

    def test_a_second_charge_for_one_order_is_reported(self):
        self.bot("payments", self.payment)
        with self.assertLogs("shop.services.invoices", "ERROR"):
            answer = self.bot("payments", self.payment | {"charge_id": "charge-2"})
        self.assertRefused(answer, "mismatch")

    def test_a_silent_telegram_asks_to_try_later(self):
        with mock.patch("telegram.bot_api.call", side_effect=TelegramError("timeout")):
            response = self.buy(CART, "card")
        self.assertEqual((response.status_code, response.json()["code"]), (503, "try_later"))

    def test_payments_need_the_bot_secret(self):
        response = self.client.post("/api/bot/payments/", self.payment, "application/json")
        self.assertEqual(response.status_code, 403)


class StarsRefundTest(InvoiceTestCase):
    def setUp(self):
        super().setUp()
        self.payment, _ = self.open_invoice({"guide": 1}, "stars")
        self.bot("payments", self.payment)

    def status(self):
        return Order.objects.get().status

    def test_returns_the_stars_and_closes_the_guide(self):
        with mock.patch("telegram.bot_api.call") as call:
            stars.refund(self.payment["code"])
        call.assert_called_once_with(
            "refundStarPayment", user_id=1, telegram_payment_charge_id="charge-1"
        )
        self.assertEqual(self.status(), "refunded")
        self.assertFalse(any(p["owned"] for p in self.api.get("/api/products/").json()))

    def test_a_lost_answer_can_be_retried(self):
        with (
            mock.patch("telegram.bot_api.call", side_effect=TelegramError("timeout")),
            self.assertRaises(TelegramError),
        ):
            stars.refund(self.payment["code"])
        self.assertEqual(self.status(), "refunding")

        done = TelegramError("Bad Request: CHARGE_ALREADY_REFUNDED")
        with mock.patch("telegram.bot_api.call", side_effect=done):
            stars.refund(self.payment["code"])
        self.assertEqual(self.status(), "refunded")

    def test_a_refund_made_outside_the_admin_closes_the_order(self):
        for _ in range(2):
            self.assertEqual(self.bot("refunds", {"charge_id": "charge-1"}).status_code, 200)
        self.assertEqual(self.status(), "refunded")
