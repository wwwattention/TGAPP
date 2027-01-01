import uuid
from functools import partial

from django.test import override_settings

from config.errors import Refusal
from config.tests.race import RaceTestCase
from ledger.models import Entry
from shop.models import Order
from shop.services import checkout
from shop.services.invoices import apply_payment
from shop.services.orders import mark_refunded
from users.models import CustomUser

from .base import add_products

LATTE = [{"slug": "latte", "quantity": 1}]
GUIDE = [{"slug": "guide", "quantity": 1}]


def create_order(*order, key=None):
    user_id, items, method, *address = order
    return checkout.create_order(
        user_id, key or uuid.uuid4(), items=items, method=method, address="".join(address)
    )


@override_settings(INVITE_BONUS=500)
class ShopRaceTest(RaceTestCase):
    def setUp(self):
        add_products()
        self.inviter = CustomUser.objects.create_user(5)
        CustomUser.objects.create_user(1, balance=1000, referred_by=self.inviter)

    def balance(self, pk=1):
        return CustomUser.objects.get(pk=pk).balance

    def refusals(self, results):
        return [str(r.detail.code) for r in results if isinstance(r, Refusal)]

    def test_orders_at_once_cannot_spend_the_same_bonuses(self):
        results = self.run_together(*[partial(create_order, 1, LATTE, "bonuses", "Home")] * 8)
        self.assertEqual(self.refusals(results), ["not_enough_bonuses"] * 6)
        self.assertEqual((Order.objects.count(), self.balance()), (2, 100))

    def test_the_same_checkout_sent_many_times_at_once_is_one_order(self):
        for number, method in enumerate(("bonuses", "card"), 1):
            job = partial(create_order, 1, LATTE, method, "Home", key=uuid.uuid4())
            results = self.run_together(*[job] * 8)
            self.assertEqual(len({order.code for order in results}), 1)
            self.assertEqual((Order.objects.count(), self.balance()), (number, 550))

    def test_quick_taps_open_one_invoice_for_a_guide(self):
        results = self.run_together(*[partial(create_order, 1, GUIDE, "stars")] * 8)
        self.assertEqual(len({order.code for order in results}), 1)

    def pay(self, *charges):
        order = create_order(1, LATTE, "card", "Home")
        return self.run_together(
            *(partial(apply_payment, order.code, 1, "USD", 450, charge) for charge in charges)
        )

    def test_a_payment_reported_many_times_at_once_counts_once(self):
        results = self.pay(*["charge"] * 8)
        self.assertEqual({getattr(r, "status", r) for r in results}, {"paid"})
        self.assertEqual(self.balance(5), 500)

    def test_only_one_of_two_charges_at_once_pays_the_order(self):
        with self.assertLogs("shop.services.invoices", "ERROR"):
            results = self.pay(*(f"charge-{number}" for number in range(8)))
        self.assertEqual(self.refusals(results), ["mismatch"] * 7)

    def test_orders_of_one_friend_paid_at_once_give_one_bonus(self):
        orders = [create_order(1, LATTE, "card", "Home") for _ in range(8)]
        self.run_together(
            *(partial(apply_payment, o.code, 1, "USD", 450, f"charge-{o.pk}") for o in orders)
        )
        self.assertEqual(self.balance(5), 500)
        self.assertEqual(Order.objects.filter(status="paid", invite_bonus=500).count(), 1)

    def test_a_refund_started_twice_returns_the_bonuses_once(self):
        order = create_order(1, LATTE, "bonuses", "Home")
        self.run_together(*[partial(mark_refunded, order.code)] * 8)
        self.assertEqual(self.balance(), 1000)
        self.assertEqual(Entry.objects.filter(kind="refund").count(), 1)
