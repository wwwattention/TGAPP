from django.contrib.auth.models import Permission
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from ledger.models import Entry
from ledger.services import post_entry
from shop.models import Order, OrderItem, Product
from shop.services.orders import mark_paid
from users.models import CustomUser

from .base import CART, ShopTestCase

ORDERS = "admin:shop_order_changelist"


class ShopAdminTest(ShopTestCase):
    def setUp(self):
        super().setUp()
        self.client.force_login(CustomUser.objects.create_superuser(9))

    def add_rows(self, first_id):
        for pk in range(first_id, first_id + 5):
            user = CustomUser.objects.create_user(pk)
            product = Product.objects.create(slug=f"item-{pk}", kind="goods", price=1)
            order = Order.objects.create(user=user, method="card", total=1)
            OrderItem.objects.create(order=order, product=product, price=1)
            post_entry(pk, 1, Entry.Kind.ADJUSTMENT, f"test:{pk}")

    def count_queries(self, page):
        with CaptureQueriesContext(connection) as queries:
            self.client.get(page)
        return len(queries)

    def test_lists_cost_the_same_with_more_rows(self):
        pages = (reverse(ORDERS), reverse("admin:ledger_entry_changelist"))
        self.add_rows(100)
        before = [self.count_queries(page) for page in pages]
        self.add_rows(200)
        self.assertEqual([self.count_queries(page) for page in pages], before)

    def test_an_order_page_costs_the_same_with_more_items(self):
        order = Order.objects.create(user=self.user, method="card", total=1)
        page = reverse("admin:shop_order_change", args=[order.pk])
        # The first visit also fills the caches of Django.
        self.client.get(page)
        costs = set()
        for product in Product.objects.filter(kind="goods"):
            OrderItem.objects.create(order=order, product=product, price=1)
            costs.add(self.count_queries(page))
        self.assertEqual(len(costs), 1)

    def pay(self, cart, method):
        code = self.code(cart, method)
        return mark_paid(code, code)

    def run_action(self, action):
        data = {
            "action": action,
            "_selected_action": list(Order.objects.values_list("pk", flat=True)),
        }
        return self.client.post(reverse(ORDERS), data, follow=True)

    def test_a_step_moves_paid_goods_and_writes_to_the_buyer(self):
        order, guide = self.pay(CART, "card"), self.pay({"guide": 1}, "stars")
        with self.messages() as sent:
            page = self.run_action("on_the_way")
        self.assertContains(page, f"{order}: on the way")
        self.assertContains(page, f"{guide}: Only paid goods can be made and delivered.")
        order.refresh_from_db()
        self.assertEqual((order.step, len(sent)), ("on_the_way", 1))

    def test_staff_who_only_look_cannot_move_or_refund(self):
        order = self.pay(CART, "card")
        staff = CustomUser.objects.create_user(3, is_staff=True)
        staff.user_permissions.add(Permission.objects.get(codename="view_order"))
        self.client.force_login(staff)
        for action in ("delivered", "refund_now", "record_manual_refund"):
            self.run_action(action)
        order.refresh_from_db()
        self.assertEqual((order.status, order.step), ("paid", "making"))

    def pay_every_way(self):
        post_entry(1, 1240, Entry.Kind.ADJUSTMENT, "test")
        self.buy(CART, "bonuses")
        self.pay({"guide": 1}, "stars")
        self.pay(CART, "card")
        self.pay(CART, "ton")
        self.code(CART, "card")

    def statuses(self):
        return list(Order.objects.order_by("id").values_list("method", "status"))

    def test_refund_now_sends_back_only_stars_and_bonuses(self):
        self.pay_every_way()
        page = self.run_action("refund_now")
        self.assertContains(page, "Nothing was sent.", count=3)
        self.assertEqual(
            self.statuses(),
            [
                ("bonuses", "refunded"),
                ("stars", "refunded"),
                ("card", "paid"),
                ("ton", "paid"),
                ("card", "pending"),
            ],
        )
        self.assertEqual(self.balance(), 1240)
        self.run_action("refund_now")
        self.assertEqual(self.balance(), 1240)

    def test_a_refund_by_hand_is_recorded_only_for_card_and_ton(self):
        self.pay_every_way()
        page = self.run_action("record_manual_refund")
        self.assertContains(page, "Only a paid order can be refunded.", count=1)
        self.assertEqual(
            self.statuses(),
            [
                ("bonuses", "paid"),
                ("stars", "paid"),
                ("card", "refunded"),
                ("ton", "refunded"),
                ("card", "pending"),
            ],
        )
