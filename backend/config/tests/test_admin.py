from django.test import TestCase
from django.urls import reverse

from ledger.models import Entry
from ledger.services import post_entry
from shop.models import Chapter, Order, OrderItem, Product
from users.models import CustomUser


class PagesTest(TestCase):
    def test_every_page_opens(self):
        self.client.force_login(CustomUser.objects.create_superuser(1))
        user = CustomUser.objects.create_user(2)
        product = Product.objects.create(slug="guide", kind="digital", price_stars=5)
        entry, _ = post_entry(2, 10, Entry.Kind.ADJUSTMENT, "test")
        Chapter.objects.create(product=product, title_en="Mocha")
        order = Order.objects.create(user=user, method="stars", total=5)
        OrderItem.objects.create(order=order, product=product, price=5)

        pages = [reverse("admin:index"), reverse("admin:shop_product_add")]
        for item in (user, product, order, entry):
            name = f"admin:{item._meta.app_label}_{item._meta.model_name}"
            pages += [reverse(f"{name}_changelist"), reverse(f"{name}_change", args=[item.pk])]
        for page in pages:
            with self.subTest(page):
                self.assertEqual(self.client.get(page).status_code, 200)
