from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from shop.models import Chapter, Product
from shop.services.orders import mark_paid
from users.models import CustomUser

from .base import ShopTestCase


class ProductListTest(ShopTestCase):
    def products(self, language="en"):
        return self.api.get("/api/products/", headers={"Accept-Language": language}).json()

    def test_words_follow_the_language(self):
        titles = [self.products(language)[0]["title"] for language in ("ru", "en")]
        self.assertEqual(titles, ["Латте", "Latte"])

    def test_every_kind_has_its_own_price(self):
        prices = [(p["slug"], p["price"], p["price_stars"]) for p in self.products()]
        self.assertEqual(
            prices, [("latte", 450, None), ("croissant", 340, None), ("guide", None, 150)]
        )

    def test_only_a_paid_digital_product_is_owned(self):
        for cart, method in (({"latte": 1}, "card"), ({"guide": 1}, "stars")):
            code = self.code(cart, method)
            self.assertFalse(any(product["owned"] for product in self.products()))
            mark_paid(code, code)
        self.assertEqual([p["slug"] for p in self.products() if p["owned"]], ["guide"])

    def test_a_guide_off_sale_is_listed_only_for_those_who_bought_it(self):
        mark_paid(self.code({"guide": 1}, "stars"), "charge")
        Product.objects.update(is_active=False)
        self.assertEqual([p["slug"] for p in self.products()], ["guide"])
        self.api.force_authenticate(CustomUser.objects.create_user(2))
        self.assertEqual(self.products(), [])

    def test_the_number_of_queries_does_not_grow(self):
        for number in range(20):
            Product.objects.create(slug=f"item-{number}", kind="goods", price=1)
        with self.assertNumQueries(2):
            self.assertEqual(len(self.products()), 23)


class ChaptersTest(ShopTestCase):
    path = "/api/products/guide/chapters/"

    def buy_guide(self):
        mark_paid(self.code({"guide": 1}, "stars"), "charge")

    def test_the_text_opens_after_the_payment(self):
        locked = {"title": "Mocha", "note": "6 min", "text": None}
        self.assertEqual(self.api.get(self.path).json()[0], locked)
        self.code({"guide": 1}, "stars")
        self.assertEqual(self.api.get(self.path).json()[0], locked)

        self.buy_guide()
        self.assertEqual(self.api.get(self.path).json()[0], locked | {"text": "Milk"})

    def test_a_product_off_sale_stays_open_for_those_who_bought_it(self):
        Product.objects.filter(slug="guide").update(is_active=False)
        self.assertEqual(self.api.get(self.path).status_code, 404)
        Product.objects.filter(slug="guide").update(is_active=True)
        self.buy_guide()
        Product.objects.filter(slug="guide").update(is_active=False)
        self.assertEqual(self.api.get(self.path).json()[0]["text"], "Milk")

    def test_the_number_of_queries_does_not_grow(self):
        guide = Product.objects.get(slug="guide")
        Chapter.objects.bulk_create(Chapter(product=guide) for _ in range(20))
        with self.assertNumQueries(3):
            self.assertEqual(len(self.api.get(self.path).json()), 22)


class RulesTest(ShopTestCase):
    def test_wrong_prices_are_refused_by_the_form_and_by_the_database(self):
        for slug, change, message in (
            ("guide", {"price": 100}, "Digital products are sold for Stars only"),
            ("guide", {"price": 100, "price_stars": None}, "Digital products are sold for Stars"),
            ("guide", {"price_stars": None}, "Digital products are sold for Stars only"),
            ("latte", {"price_stars": 1}, "Goods are never sold for Stars"),
            ("latte", {"price": None}, "Goods are never sold for Stars"),
            ("latte", {"price": 0}, "Goods are never sold for Stars"),
        ):
            product = Product.objects.get(slug=slug)
            for name, value in change.items():
                setattr(product, name, value)
            with self.subTest(f"{slug} {change}"):
                with self.assertRaisesMessage(ValidationError, message):
                    product.full_clean()
                with self.assertRaises(IntegrityError), transaction.atomic():
                    product.save()
