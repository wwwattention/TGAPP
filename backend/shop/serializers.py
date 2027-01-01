from rest_framework import serializers

from .models import Chapter, Order, OrderItem, Product


class ProductSerializer(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    text = serializers.SerializerMethodField()
    owned = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = ("slug", "kind", "title", "text", "image", "price", "price_stars", "owned")

    def get_title(self, product) -> str:
        return product.words(self.context["language"])[0]

    def get_text(self, product) -> str:
        return product.words(self.context["language"])[1]

    def get_owned(self, product) -> bool:
        return product.pk in self.context["owned"]


class ChapterSerializer(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    note = serializers.SerializerMethodField()
    text = serializers.SerializerMethodField(help_text="Null until the product is bought.")

    class Meta:
        model = Chapter
        fields = ("title", "note", "text")

    def get_title(self, chapter) -> str:
        return chapter.words(self.context["language"])[0]

    def get_note(self, chapter) -> str:
        return chapter.words(self.context["language"])[1]

    def get_text(self, chapter) -> str | None:
        return chapter.words(self.context["language"])[2] if self.context["owned"] else None


class LineSerializer(serializers.Serializer):
    slug = serializers.SlugField(max_length=50)
    quantity = serializers.IntegerField(min_value=1, max_value=20)


class CheckoutSerializer(serializers.Serializer):
    key = serializers.UUIDField(help_text="New for every attempt to buy, the same in a retry.")
    items = LineSerializer(many=True, allow_empty=False, max_length=50)
    method = serializers.ChoiceField(choices=Order.Method.choices)
    address = serializers.CharField(max_length=500, allow_blank=True, default="")
    comment = serializers.CharField(max_length=500, allow_blank=True, default="")

    def validate_items(self, items) -> list[dict]:
        if len({item["slug"] for item in items}) < len(items):
            raise serializers.ValidationError("Every product goes on one line.", code="repeated")
        return items


class TransferSerializer(serializers.Serializer):
    """What TON Connect needs to send the payment."""

    address = serializers.CharField()
    network = serializers.CharField()
    amount = serializers.CharField(help_text="In nanotons.")
    payload = serializers.CharField()


class OrderItemSerializer(serializers.ModelSerializer):
    slug = serializers.SlugField(source="product.slug")
    title = serializers.SerializerMethodField()
    image = serializers.CharField(source="product.image")

    class Meta:
        model = OrderItem
        fields = ("slug", "title", "image", "quantity", "price")

    def get_title(self, item) -> str:
        return item.product.words(self.context["language"])[0]


class OrderSerializer(serializers.ModelSerializer):
    number = serializers.IntegerField(source="pk")
    items = OrderItemSerializer(many=True)

    class Meta:
        model = Order
        fields = (
            "number",
            "code",
            "method",
            "status",
            "step",
            "total",
            "ton_amount",
            "address",
            "comment",
            "created_at",
            "items",
        )
        # "3.9", not "3.900000000".
        extra_kwargs = {"ton_amount": {"normalize_output": True}}


class CheckoutResultSerializer(serializers.Serializer):
    order = OrderSerializer()
    invoice_link = serializers.CharField(required=False)
    transfer = TransferSerializer(required=False)


class ManifestSerializer(serializers.Serializer):
    url = serializers.CharField()
    name = serializers.CharField()
    iconUrl = serializers.CharField()


class PreCheckoutSerializer(serializers.Serializer):
    code = serializers.CharField(max_length=128)
    user_id = serializers.IntegerField()
    currency = serializers.CharField(max_length=8)
    amount = serializers.IntegerField()


class PaymentSerializer(PreCheckoutSerializer):
    charge_id = serializers.CharField(max_length=255)


class RefundSerializer(serializers.Serializer):
    charge_id = serializers.CharField(max_length=255)
