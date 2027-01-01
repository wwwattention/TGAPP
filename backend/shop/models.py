import secrets
import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q


class Product(models.Model):
    class Kind(models.TextChoices):
        GOODS = "goods", "Goods, brought to the buyer"
        DIGITAL = "digital", "Digital, read in the app"

    slug = models.SlugField(unique=True)
    kind = models.CharField(max_length=16, choices=Kind)
    title_en = models.CharField(max_length=32)
    title_ru = models.CharField(max_length=32)
    text_en = models.CharField(max_length=255)
    text_ru = models.CharField(max_length=255)
    image = models.CharField(
        max_length=500, help_text="A path like /products/latte.svg or a full URL."
    )
    price = models.PositiveIntegerField(
        null=True, blank=True, help_text="For goods, in cents: 450 is 4.50."
    )
    price_stars = models.PositiveIntegerField(
        null=True, blank=True, help_text="For digital products."
    )
    position = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["position", "id"]
        constraints = [
            # Telegram allows only Stars for digital products, and a bot can be
            # banned for anything else: https://core.telegram.org/bots/payments-stars
            models.CheckConstraint(
                name="digital_is_sold_for_stars",
                condition=~Q(kind="digital")
                | Q(price=None, price_stars__isnull=False, price_stars__gt=0),
                violation_error_message="Digital products are sold for Stars only: "
                "fill in the price in Stars and leave the other price empty.",
            ),
            models.CheckConstraint(
                name="goods_are_sold_for_money",
                condition=~Q(kind="goods") | Q(price_stars=None, price__isnull=False, price__gt=0),
                violation_error_message="Goods are never sold for Stars: "
                "fill in the price in cents and leave the price in Stars empty.",
            ),
        ]

    def __str__(self):
        return self.title_en

    def words(self, language: str) -> tuple[str, str]:
        """The title and the text."""
        if language == "ru":
            return self.title_ru, self.text_ru
        return self.title_en, self.text_en


class Chapter(models.Model):
    """A part of a digital product. The buyer reads it in the app."""

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="chapters")
    position = models.PositiveSmallIntegerField(default=0)
    title_en = models.CharField(max_length=64)
    title_ru = models.CharField(max_length=64)
    note_en = models.CharField(max_length=32, blank=True, help_text="For example: 6 min")
    note_ru = models.CharField(max_length=32, blank=True, help_text="For example: 6 мин")
    text_en = models.TextField(help_text="The first line is what you need, the others are steps.")
    text_ru = models.TextField(help_text="The first line is what you need, the others are steps.")

    class Meta:
        ordering = ["position", "id"]

    def __str__(self):
        return self.title_en

    def words(self, language: str) -> tuple[str, str, str]:
        """The title, the note and the text."""
        if language == "ru":
            return self.title_ru, self.note_ru, self.text_ru
        return self.title_en, self.note_en, self.text_en


def order_code() -> str:
    return secrets.token_hex(8)


class Order(models.Model):
    class Method(models.TextChoices):
        CARD = "card", "Card"
        TON = "ton", "TON"
        BONUSES = "bonuses", "Bonuses"
        STARS = "stars", "Stars"

    class Status(models.TextChoices):
        PENDING = "pending"
        PAID = "paid"
        REFUNDING = "refunding"
        REFUNDED = "refunded"

    class Step(models.TextChoices):
        MAKING = "making", "Being made"
        ON_THE_WAY = "on_the_way", "On the way"
        DELIVERED = "delivered", "Delivered"

    # Goes out as the invoice payload and as the comment of a TON transfer.
    code = models.CharField(max_length=32, unique=True, default=order_code, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="orders"
    )
    # The app makes it for one attempt to buy, so a repeated request finds this order.
    key = models.UUIDField(default=uuid.uuid4, editable=False)
    method = models.CharField(max_length=8, choices=Method)
    status = models.CharField(max_length=16, choices=Status, default=Status.PENDING)
    step = models.CharField(max_length=16, choices=Step, null=True, blank=True)
    total = models.PositiveBigIntegerField(help_text="Stars for a Stars order, otherwise cents.")
    # Fixed at checkout, so a new rate does not touch the order.
    ton_amount = models.DecimalField(max_digits=18, decimal_places=9, null=True, blank=True)
    address = models.CharField(max_length=500, blank=True)
    comment = models.CharField(max_length=500, blank=True)
    language = models.CharField(max_length=2, default="en", help_text="The bot writes in it.")
    invite_bonus = models.PositiveIntegerField(
        default=0, help_text="What the inviter got for this order."
    )
    # Telegram charge id or TON transaction hash.
    external_id = models.CharField(max_length=255, unique=True, null=True, blank=True)
    wrong_transfers = models.TextField(
        blank=True, help_text="TON that came late or was too little. It did not pay the order."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-id"]
        indexes = [
            models.Index(fields=["method", "status"]),
            models.Index(fields=["user", "-id"]),
        ]
        constraints = [
            models.UniqueConstraint(fields=["user", "key"], name="one_order_per_attempt"),
            models.CheckConstraint(
                name="only_paid_goods_have_a_step",
                condition=Q(step=None) | (Q(status="paid") & ~Q(method="stars")),
            ),
        ]

    def __str__(self):
        return f"Order {self.pk}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="order_items")
    quantity = models.PositiveSmallIntegerField(default=1)
    # What was agreed at checkout, so a later price change does not touch the order.
    price = models.PositiveIntegerField(help_text="For one.")

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.label("en")

    @property
    def total(self) -> int:
        return self.price * self.quantity

    def label(self, language: str) -> str:
        return f"{self.quantity} × {self.product.words(language)[0]}"
