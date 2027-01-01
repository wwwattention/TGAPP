import base64
from datetime import timedelta
from decimal import Decimal
from io import StringIO
from unittest import mock

import httpx
from django.core.cache import cache
from django.core.management import call_command
from django.test import SimpleTestCase, override_settings
from django.utils import timezone

from shop.models import Order
from shop.services.ton import comment_payload
from telegram.bot_api import Message

from .base import CART, ShopTestCase


class CommentPayloadTest(SimpleTestCase):
    def test_builds_the_cell_that_wallets_expect(self):
        # Magic, sizes, one root, 12 bytes of cells; no refs, 10 bytes, opcode 0, text.
        expected = "b5ee9c72" + "0101" + "0101" + "00" + "0c" + "00" + "0014" + "00000000"
        self.assertEqual(
            base64.b64decode(comment_payload("order1")).hex(), expected + b"order1".hex()
        )

    def test_refuses_a_comment_that_needs_two_cells(self):
        with self.assertRaises(ValueError):
            comment_payload("x" * 124)


@override_settings(TON_WALLET="UQshop", TON_NETWORK="testnet", EMULATOR=False)
class TonTest(ShopTestCase):
    def setUp(self):
        super().setUp()
        # 12.40 for 3.18 a piece is 3.8993..., the shop rounds up.
        rate = mock.patch("shop.services.ton.ton_rate", return_value=Decimal("3.18"))
        self.rate = rate.start()
        self.addCleanup(rate.stop)
        offered = mock.patch("shop.services.checkout.ton_rate", self.rate)
        offered.start()
        self.addCleanup(offered.stop)
        answer = self.order_coffee()
        self.transfer = answer["transfer"]
        self.code = answer["order"]["code"]

    def order_coffee(self):
        return self.buy(CART, "ton").json()

    def network(self, *transactions, status=200):
        def get(url, params, **options):
            rows = transactions[params["offset"] : params["offset"] + params["limit"]]
            request = httpx.Request("GET", url)
            return httpx.Response(status, request=request, json={"transactions": rows})

        return mock.patch("shop.services.ton.httpx.get", side_effect=get)

    def ask(self, code):
        return self.api.get(f"/api/orders/{code}/")

    def check(self, *transactions, **answer):
        cache.clear()
        with self.network(*transactions, **answer):
            return self.ask(self.code)

    def run_command(self, *transactions):
        with self.network(*transactions) as network:
            call_command("check_ton_payments", stdout=StringIO())
        return network

    def transaction(self, code=None, tx_hash="tx1", description=None, sent_at=None, **message):
        """The fields we read, as toncenter names them."""
        comment = {"@type": "text_comment", "comment": code or self.code}
        return {
            "hash": tx_hash,
            "now": int((sent_at or timezone.now()).timestamp()),
            "description": {"type": "ord", "aborted": False} | (description or {}),
            "in_msg": {
                "value": str(3_900_000_000),
                "bounce": False,
                "bounced": False,
                "message_content": {"decoded": comment},
            }
            | message,
        }

    def test_asks_for_the_right_transfer(self):
        self.assertEqual(self.transfer["address"], "UQshop")
        self.assertEqual(self.transfer["amount"], "3900000000")
        self.assertIn(self.code.encode(), base64.b64decode(self.transfer["payload"]))

    def test_the_amount_is_fixed_in_the_order(self):
        self.rate.return_value = Decimal("1")
        self.assertEqual(self.check(self.transaction()).json()["ton_amount"], "3.9")
        self.assertEqual(Order.objects.get().status, "paid")

    def test_no_rate_means_no_ton(self):
        self.rate.return_value = None
        self.assertRefused(self.buy(CART, "ton"), "method_not_allowed")

    def test_an_arrived_transfer_pays_the_order(self):
        self.assertEqual(self.check(self.transaction()).json()["status"], "paid")
        self.assertEqual(Order.objects.get().external_id, "tx1")

    def test_a_transfer_that_went_back_to_the_buyer_does_not_pay(self):
        sent_back = {"aborted": True, "bounce": {"type": "ok"}}
        answer = self.check(self.transaction(bounce=True, description=sent_back))
        self.assertEqual(answer.json()["status"], "pending")

    def test_money_that_stays_on_a_wallet_without_code_pays(self):
        skipped = {"aborted": True, "compute_ph": {"skipped": True, "reason": "no_state"}}
        answer = self.check(self.transaction(description=skipped))
        self.assertEqual(answer.json()["status"], "paid")

    def test_wrong_transfers_do_not_pay(self):
        for change in (
            {"value": "3899999999"},
            {"value": None},
            {"bounced": True},
            {"message_content": {"decoded": {"comment": "someone else"}}},
            {"message_content": {"decoded": None}},
            {"message_content": None},
        ):
            with self.subTest(change):
                status = self.check(self.transaction(**change)).json()["status"]
                self.assertEqual(status, "pending")

    def test_a_transaction_without_a_message_does_not_pay(self):
        answer = self.check(self.transaction() | {"in_msg": None})
        self.assertEqual(answer.json()["status"], "pending")

    def test_finds_a_transfer_behind_the_first_page(self):
        others = [self.transaction("other", f"tx-{number}") for number in range(4)]
        with mock.patch("shop.services.ton.PAGE", 2):
            answer = self.check(*others, self.transaction())
        self.assertEqual(answer.json()["status"], "paid")

    def test_a_silent_network_does_not_hide_the_order(self):
        response = self.check(status=500)
        self.assertEqual((response.status_code, response.json()["status"]), (200, "pending"))

    def test_impatient_buyers_together_ask_the_network_once(self):
        other = self.order_coffee()["order"]["code"]
        with self.network() as network:
            for code in (self.code, other) * 3:
                self.assertEqual(self.ask(code).status_code, 200)
        network.assert_called_once()

    def test_one_look_settles_the_orders_of_all_buyers(self):
        other = self.order_coffee()["order"]["code"]
        self.check(self.transaction(), self.transaction(other, "tx2"))
        paid = Order.objects.filter(status="paid").values_list("code", flat=True)
        self.assertEqual(set(paid), {self.code, other})

    def test_finds_the_payment_of_a_buyer_who_closed_the_app(self):
        self.run_command(self.transaction())
        self.assertEqual(Order.objects.get().status, "paid")

    def test_the_network_is_left_alone_when_nobody_waits(self):
        self.run_command(self.transaction())
        self.run_command().assert_not_called()

    def test_an_order_is_looked_for_during_three_days(self):
        for age, status in ((4, "pending"), (2, "paid")):
            created_at = timezone.now() - timedelta(days=age)
            Order.objects.update(created_at=created_at)
            self.run_command(self.transaction(sent_at=created_at + timedelta(minutes=59)))
            with self.subTest(days=age):
                self.assertEqual(Order.objects.get().status, status)

    @override_settings(ADMIN_IDS=[8])
    def test_a_late_or_small_transfer_is_reported_once_and_does_not_pay(self):
        order = Order.objects.get()
        late = order.created_at + timedelta(minutes=61)
        wrong = (
            self.transaction(tx_hash="tx1", value="1500000000"),
            self.transaction(tx_hash="tx2", sent_at=late),
        )
        with self.messages() as sent, self.assertLogs("shop.services.orders", "WARNING") as logs:
            for _ in range(2):
                self.run_command(*wrong)
        reports = [
            f"{order} is not paid: {problem}. Return the money or settle it with the buyer."
            for problem in (
                "3.9 GRAM came later than an hour after the checkout",
                "1.5 GRAM came, the price is 3.9",
            )
        ]
        self.assertEqual(sent, [Message(8, report) for report in reports])
        self.assertEqual(len(logs.output), 2)
        order.refresh_from_db()
        self.assertEqual((order.status, order.wrong_transfers.count("\n")), ("pending", 2))

    def test_a_full_transfer_after_a_small_one_pays(self):
        small = self.transaction(tx_hash="tx1", value="1")
        with self.assertLogs("shop.services.orders", "WARNING"):
            self.run_command(self.transaction(tx_hash="tx2"), small)
        order = Order.objects.get()
        self.assertEqual((order.status, order.external_id), ("paid", "tx2"))

    def test_an_old_order_gives_no_transfer(self):
        """The buyer would pay a price that does not hold any more."""
        key = str(Order.objects.get().key)
        Order.objects.update(created_at=timezone.now() - timedelta(minutes=61))
        self.assertNotIn("transfer", self.buy(CART, "ton", key=key).json())

    def test_a_wallet_can_read_who_asks_for_money(self):
        with self.settings(APP_NAME="Corner Coffee"):
            response = self.client.get("/api/tonconnect-manifest.json", secure=True)
        self.assertEqual(
            response.json(),
            {
                "url": "https://testserver",
                "name": "Corner Coffee",
                "iconUrl": "https://testserver/icon.png",
            },
        )
        self.assertEqual(response.headers["Access-Control-Allow-Origin"], "*")
