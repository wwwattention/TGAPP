import uuid
from datetime import timedelta

from django.utils import timezone

from ledger.models import Entry
from ledger.services import post_entry
from shop.models import Order, Product
from shop.services.orders import mark_paid
from users.models import CustomUser

from .base import CART, CART_TOTAL, ShopTestCase


class CheckoutTest(ShopTestCase):
    def test_the_order_keeps_the_prices_of_the_moment(self):
        code = self.code(CART, "card", comment="Ring twice")
        Product.objects.update(price=1, price_stars=None, kind="goods")
        order = self.look(code)
        self.assertEqual((order["total"], order["status"], order["step"]), (1240, "pending", None))
        self.assertEqual((order["address"], order["comment"]), ("12 Green Street", "Ring twice"))
        lines = [(item["title"], item["quantity"], item["price"]) for item in order["items"]]
        self.assertEqual(lines, [("Latte", 2, 450), ("Croissant", 1, 340)])

    def test_prices_sent_by_the_app_are_ignored(self):
        items = [{"slug": "latte", "quantity": 1, "price": 1}]
        answer = self.buy({}, "card", items=items, total=1, ton_amount="0.01").json()
        self.assertEqual(answer["order"]["total"], 450)

    def test_forged_items_are_form_errors(self):
        for items in (
            [],
            [{"slug": "latte", "quantity": 0}],
            [{"slug": "latte", "quantity": -1}],
            [{"slug": "latte", "quantity": 21}],
            [{"slug": "latte", "quantity": 1.5}],
            [{"slug": "latte", "quantity": 1}] * 2,
            [{"slug": f"item-{number}", "quantity": 1} for number in range(51)],
        ):
            with self.subTest(items[:2]):
                response = self.buy({}, "card", items=items)
                self.assertEqual((response.status_code, response.json()["code"]), (400, "invalid"))

    def test_a_product_taken_off_sale_is_refused(self):
        Product.objects.filter(slug="croissant").update(is_active=False)
        self.assertRefused(self.buy(CART, "card"), "not_sold")
        self.assertRefused(self.buy({"no-such": 1}, "card"), "not_sold")

    def test_goods_need_an_address(self):
        self.assertRefused(self.buy(CART, "card", address=" "), "address_required")

    def test_stars_and_money_are_never_mixed(self):
        for cart, method in (
            ({"latte": 1}, "stars"),
            ({"guide": 1}, "card"),
            ({"guide": 1}, "ton"),
            ({"guide": 1}, "bonuses"),
            ({"guide": 1, "latte": 1}, "stars"),
            ({"guide": 1, "latte": 1}, "card"),
            ({"guide": 2}, "stars"),
        ):
            with self.subTest(cart, method=method):
                self.assertRefused(self.buy(cart, method), "method_not_allowed")
        self.assertFalse(Order.objects.exists())

    def test_a_method_without_settings_is_refused(self):
        with self.settings(EMULATOR=False, PROVIDER_TOKEN="", TON_WALLET=""):
            for method in ("card", "ton"):
                with self.subTest(method):
                    self.assertRefused(self.buy(CART, method), "method_not_allowed")

    def test_one_person_cannot_flood_the_shop_with_orders(self):
        answers = [self.buy(CART, "card") for _ in range(21)]
        self.assertEqual([answer.status_code for answer in answers], [201] * 20 + [429])
        self.assertEqual(self.api.get("/api/orders/").status_code, 200)

    def test_a_bigger_cart_costs_the_same_queries(self):
        for number in range(48):
            Product.objects.create(slug=f"item-{number}", kind="goods", price=1)
        cart = CART | {f"item-{number}": 1 for number in range(48)}
        # The key, products, the order and its lines in a savepoint, the lines for the answer.
        with self.assertNumQueries(7):
            self.assertEqual(self.buy(cart, "card").status_code, 201)


class RepeatedCheckoutTest(ShopTestCase):
    key = "7f3b2f1e-6a0c-4b6e-9d53-0c7e3f7f9d11"

    def test_a_retry_gets_the_same_order_and_a_way_to_pay_it(self):
        for cart, method, way in (
            (CART, "card", "invoice_link"),
            (CART, "ton", "transfer"),
            ({"guide": 1}, "stars", "invoice_link"),
        ):
            with self.subTest(method):
                key = str(uuid.uuid4())
                first, again = (self.buy(cart, method, key=key).json() for _ in range(2))
                self.assertEqual(first, again)
                self.assertIn(way, again)
        self.assertEqual(Order.objects.count(), 3)

    def test_a_retry_does_not_charge_bonuses_again(self):
        post_entry(1, CART_TOTAL, Entry.Kind.ADJUSTMENT, "test")
        first, again = (self.buy(CART, "bonuses", key=self.key).json() for _ in range(2))
        self.assertEqual(first, again)
        self.assertEqual((again["order"]["status"], self.balance()), ("paid", 0))

    def test_a_retry_after_the_payment_does_not_ask_for_money(self):
        mark_paid(self.code(CART, "card", key=self.key), "charge")
        Product.objects.update(is_active=False)
        answer = self.buy(CART, "card", key=self.key).json()
        self.assertEqual((answer.keys(), answer["order"]["status"]), ({"order"}, "paid"))

    def test_the_key_of_another_person_opens_nothing(self):
        code = self.code(CART, "card", key=self.key)
        self.api.force_authenticate(CustomUser.objects.create_user(2))
        self.assertNotEqual(self.code(CART, "card", key=self.key), code)

    def test_a_checkout_needs_a_key(self):
        self.assertEqual(self.buy(CART, "card", key="1").status_code, 400)


class BonusesTest(ShopTestCase):
    def test_bonuses_pay_the_whole_order_at_once(self):
        post_entry(1, 1500, Entry.Kind.ADJUSTMENT, "test")
        order = self.buy(CART, "bonuses").json()["order"]
        self.assertEqual((order["status"], order["step"]), ("paid", "making"))
        self.assertEqual(self.balance(), 1500 - CART_TOTAL)

    def test_too_few_bonuses_leave_no_order(self):
        post_entry(1, CART_TOTAL - 1, Entry.Kind.ADJUSTMENT, "test")
        self.assertRefused(self.buy(CART, "bonuses"), "not_enough_bonuses")
        self.assertFalse(Order.objects.exists())
        self.assertEqual(self.balance(), CART_TOTAL - 1)


class DigitalTest(ShopTestCase):
    guide = {"guide": 1}

    def test_two_taps_share_one_open_invoice(self):
        self.assertEqual(self.code(self.guide, "stars"), self.code(self.guide, "stars"))

    def test_a_new_price_makes_a_new_invoice(self):
        old = self.code(self.guide, "stars")
        Product.objects.filter(slug="guide").update(price_stars=99)
        self.assertNotEqual(self.code(self.guide, "stars"), old)

    def test_the_open_invoice_follows_the_language(self):
        self.buy(self.guide, "stars")
        self.buy(self.guide, "stars", language="ru")
        self.assertEqual(Order.objects.get().language, "ru")

    def test_it_is_bought_once(self):
        mark_paid(self.code(self.guide, "stars"), "charge")
        self.assertRefused(self.buy(self.guide, "stars"), "already_owned")


class OrderListTest(ShopTestCase):
    def test_shows_own_paid_and_refunded_orders_newest_first(self):
        for status in ("pending", "paid", "refunded"):
            Order.objects.create(user=self.user, method="card", total=1, status=status)
        stranger = CustomUser.objects.create_user(2)
        order = Order.objects.create(user=stranger, method="card", total=1, status="paid")
        page = self.api.get("/api/orders/").json()
        self.assertEqual([row["status"] for row in page["results"]], ["refunded", "paid"])
        self.assertEqual(self.api.get(f"/api/orders/{order.code}/").status_code, 404)

    def test_a_ton_order_is_shown_while_its_price_holds(self):
        code = self.code(CART, "ton")
        for minutes, codes in ((59, [code]), (61, [])):
            Order.objects.update(created_at=timezone.now() - timedelta(minutes=minutes))
            with self.subTest(minutes=minutes):
                page = self.api.get("/api/orders/").json()
                self.assertEqual([row["code"] for row in page["results"]], codes)

    def test_next_leads_through_all_orders(self):
        orders = [
            Order.objects.create(user=self.user, method="card", total=1, status="paid").pk
            for _ in range(45)
        ]
        path, numbers = "orders/", []
        while path:
            page = self.api.get(f"/api/{path}").json()
            numbers += [row["number"] for row in page["results"]]
            path = page["next"]
        self.assertEqual(numbers, orders[::-1])

    def test_a_made_up_cursor_is_not_found(self):
        # "p=abc" in base64
        self.assertEqual(self.api.get("/api/orders/?cursor=cD1hYmM=").status_code, 404)

    def test_a_page_costs_two_queries(self):
        for _ in range(5):
            mark_paid(self.code(CART, "card"), None)
        with self.assertNumQueries(2):
            self.assertEqual(len(self.api.get("/api/orders/").json()["results"]), 5)
