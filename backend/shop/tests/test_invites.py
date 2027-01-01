from django.test import override_settings

from ledger.models import Entry
from ledger.services import post_entry
from shop.models import Order
from shop.services.orders import mark_paid, mark_refunded
from users.models import CustomUser

from .base import CART, ShopTestCase


@override_settings(INVITE_BONUS=500)
class InviteBonusTest(ShopTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.user.referred_by = CustomUser.objects.create_user(5)
        cls.user.save()

    def pay(self, method="card", cart=CART):
        code = self.code(cart, method)
        mark_paid(code, code)
        return code

    def test_comes_with_the_first_paid_order_and_only_once(self):
        self.code(CART, "card")
        self.assertEqual(self.balance(5), 0)
        for method in ("ton", "card"):
            self.pay(method)
            self.assertEqual(self.balance(5), 500)

    def test_bonuses_and_stars_do_not_count(self):
        post_entry(1, 5000, Entry.Kind.ADJUSTMENT, "test")
        self.buy(CART, "bonuses")
        self.pay("stars", {"guide": 1})
        self.assertEqual(self.balance(5), 0)

    def test_a_buyer_nobody_invited_pays_as_usual(self):
        CustomUser.objects.filter(pk=1).update(referred_by=None)
        self.pay()
        self.assertEqual(Order.objects.get().status, "paid")
        self.assertFalse(Entry.objects.exists())

    @override_settings(INVITE_BONUS=0)
    def test_can_be_turned_off(self):
        self.pay()
        self.assertEqual(self.balance(5), 0)

    def test_goes_back_with_the_first_order_and_never_returns(self):
        first, second = self.pay(), self.pay()
        mark_refunded(second)
        self.assertEqual(self.balance(5), 500)
        for _ in range(2):
            mark_refunded(first)
        self.assertEqual(self.balance(5), 0)
        self.pay()
        self.assertEqual(self.balance(5), 0)

    def test_spent_bonuses_do_not_make_the_balance_negative(self):
        code = self.pay()
        post_entry(5, -450, Entry.Kind.SPEND, "test")
        mark_refunded(code)
        self.assertEqual(self.balance(5), 0)
