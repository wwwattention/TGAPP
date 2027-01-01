from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from shop.demo.products import PRODUCTS
from shop.demo.recipes import RECIPES
from shop.models import Chapter, Product
from users.models import CustomUser


class Command(BaseCommand):
    help = "Adds the demo products. Products you have changed stay as they are."

    def handle(self, **options):
        self.add_products()
        if settings.EMULATOR:
            self.add_admin()

    @transaction.atomic
    def add_products(self):
        for position, fields in enumerate(PRODUCTS):
            product = Product(**fields, position=position, image=f"/products/{fields['slug']}.svg")
            if Product.objects.filter(slug=product.slug).exists():
                continue
            product.full_clean()
            product.save()
            if product.kind == Product.Kind.DIGITAL:
                self.add_recipes(product)
            self.stdout.write(f"Added {product}")

    def add_recipes(self, product):
        Chapter.objects.bulk_create(
            Chapter(product=product, position=position, **fields)
            for position, fields in enumerate(RECIPES)
        )

    def add_admin(self):
        """The first user of the emulator can open the admin too. Never exists on a server."""
        if CustomUser.objects.filter(is_superuser=True).exists():
            return
        admin, _ = CustomUser.objects.get_or_create(pk=1)
        admin.is_staff = admin.is_superuser = True
        admin.set_password("admin")
        admin.save(update_fields=["is_staff", "is_superuser", "password"])
        self.stdout.write("Added an administrator, ID 1, password admin")
