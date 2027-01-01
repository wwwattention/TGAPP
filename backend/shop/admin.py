from django.contrib import admin, messages
from unfold.admin import ModelAdmin, StackedInline, TabularInline

from telegram.bot_api import TelegramError

from .models import Chapter, Order, OrderItem, Product
from .services import refunds
from .services.orders import move_to_step, with_items


class ChapterInline(StackedInline):
    """The content of a digital product. Goods leave it empty."""

    model = Chapter
    extra = 0


@admin.register(Product)
class ProductAdmin(ModelAdmin):
    list_display = ("title_en", "kind", "price", "price_stars", "position", "is_active")
    list_editable = ("position", "is_active")
    list_filter = ("kind", "is_active")
    prepopulated_fields = {"slug": ("title_en",)}
    inlines = [ChapterInline]


class OrderItemInline(TabularInline):
    model = OrderItem
    fields = ("product", "quantity", "price")
    extra = 0

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("product")


@admin.register(Order)
class OrderAdmin(ModelAdmin):
    """An order is changed only by the actions of the list."""

    list_display = (
        "id",
        "status",
        "step",
        "contents",
        "total",
        "method",
        "address",
        "user",
        "created_at",
    )
    list_filter = ("status", "step", "method", "created_at")
    list_select_related = ("user",)
    search_fields = ("=id", "code", "external_id", "user__telegram_id", "user__username")
    inlines = [OrderItemInline]
    actions = [
        "being_made",
        "on_the_way",
        "delivered",
        "refund_now",
        "record_manual_refund",
    ]

    def get_queryset(self, request):
        return with_items(super().get_queryset(request))

    @admin.display(description="Items")
    def contents(self, order):
        return ", ".join(str(item) for item in order.items.all())

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_move_permission(self, request):
        return request.user.has_perm("shop.change_order")

    def has_refund_permission(self, request):
        return request.user.is_superuser

    def apply(self, request, orders, action, done):
        for order in orders:
            try:
                action(order)
            except (ValueError, TelegramError) as error:
                self.message_user(request, f"{order}: {error}", messages.ERROR)
            else:
                self.message_user(request, f"{order}: {done}", messages.SUCCESS)

    def move(self, request, orders, step):
        self.apply(
            request, orders, lambda order: move_to_step(order.code, step), step.label.lower()
        )

    @admin.action(description="Step: being made", permissions=["move"])
    def being_made(self, request, queryset):
        self.move(request, queryset, Order.Step.MAKING)

    @admin.action(description="Step: on the way", permissions=["move"])
    def on_the_way(self, request, queryset):
        self.move(request, queryset, Order.Step.ON_THE_WAY)

    @admin.action(description="Step: delivered", permissions=["move"])
    def delivered(self, request, queryset):
        self.move(request, queryset, Order.Step.DELIVERED)

    @admin.action(description="Refund now: send the Stars or bonuses back", permissions=["refund"])
    def refund_now(self, request, queryset):
        self.apply(request, queryset, refunds.refund_now, "refunded")

    @admin.action(
        description="Mark as refunded: I have already returned the card or TON money",
        permissions=["refund"],
    )
    def record_manual_refund(self, request, queryset):
        self.apply(request, queryset, refunds.record_manual_refund, "marked as refunded")
