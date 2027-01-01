import uuid
from contextlib import contextmanager
from unittest import mock

from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from shop.models import Chapter, Product
from users.models import CustomUser


def add_products():
    """Two goods and a digital product with two chapters."""
    products = (
        {
            "slug": "latte",
            "kind": "goods",
            "title_en": "Latte",
            "title_ru": "Латте",
            "price": 450,
        },
        {
            "slug": "croissant",
            "kind": "goods",
            "title_en": "Croissant",
            "title_ru": "Круассан",
            "price": 340,
        },
        {
            "slug": "guide",
            "kind": "digital",
            "title_en": "Guide",
            "title_ru": "Гид",
            "price_stars": 150,
        },
    )
    for position, fields in enumerate(products):
        product = Product.objects.create(position=position, **fields)
    for title in ("Mocha", "Cocoa"):
        Chapter.objects.create(product=product, title_en=title, note_en="6 min", text_en="Milk")


# 2 × 4.50 + 3.40
CART = {"latte": 2, "croissant": 1}
CART_TOTAL = 1240


class ShopTestCase(TestCase):
    """The products above and one buyer without bonuses."""

    @classmethod
    def setUpTestData(cls):
        add_products()
        cls.user = CustomUser.objects.create_user(1)

    def setUp(self):
        cache.clear()
        self.api = APIClient()
        self.api.force_authenticate(self.user)

    def buy(self, cart, method, language="en", **extra):
        order = {
            "key": str(uuid.uuid4()),
            "items": [{"slug": slug, "quantity": quantity} for slug, quantity in cart.items()],
            "method": method,
            "address": "12 Green Street",
        }
        return self.api.post(
            "/api/orders/", order | extra, format="json", headers={"Accept-Language": language}
        )

    def code(self, cart, method, **extra) -> str:
        return self.buy(cart, method, **extra).json()["order"]["code"]

    def look(self, code) -> dict:
        return self.api.get(f"/api/orders/{code}/").json()

    def assertRefused(self, response, code):
        self.assertEqual((response.status_code, response.json().get("code")), (409, code))

    def balance(self, pk=1):
        return CustomUser.objects.get(pk=pk).balance

    @contextmanager
    def messages(self):
        """Collects what the bot sends after the commit, as they are."""
        sent = []
        with (
            mock.patch(
                "shop.services.notifications.send_messages",
                side_effect=sent.extend,
            ),
            self.captureOnCommitCallbacks(execute=True),
        ):
            yield sent
