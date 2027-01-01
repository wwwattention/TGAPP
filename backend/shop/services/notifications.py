"""Messages of the bot about orders. Call them after the commit, not before it."""

from html import escape

from django.conf import settings
from django.db.models import prefetch_related_objects

from shop.models import Order
from shop.texts import text
from telegram.bot_api import Message, send_messages

# In the public folder of the app.
DELIVERED_PICTURE = "/art/delivered.jpg"


def order_paid(order_id: int) -> None:
    order = Order.objects.prefetch_related("items__product").get(pk=order_id)
    send_messages([thanks(order), *to_admins(words_for_admin(order))])


def step_changed(order: Order) -> None:
    prefetch_related_objects([order], "items__product")
    picture = DELIVERED_PICTURE if order.step == Order.Step.DELIVERED else ""
    send_messages([about_order(order, order.step, picture)])


def wrong_transfer(order: Order, problem: str) -> None:
    report = f"{order} is not paid: {problem}. Return the money or settle it with the buyer."
    send_messages(to_admins(report))


def to_admins(report: str) -> list[Message]:
    return [Message(admin_id, escape(report, quote=False)) for admin_id in settings.ADMIN_IDS]


def thanks(order: Order) -> Message:
    if order.method != Order.Method.STARS:
        return about_order(order, "paid_goods")
    product = order.items.all()[0].product
    title, _ = product.words(order.language)
    words = text("paid_digital", order.language, title=title)
    return to_buyer(order, words, "open_guide", f"/read/{product.slug}")


def about_order(order: Order, key: str, picture: str = "") -> Message:
    items = "\n".join(item.label(order.language) for item in order.items.all())
    words = text(key, order.language, number=order.pk, items=items)
    return to_buyer(order, words, "open_order", f"/orders/{order.code}", picture)


def to_buyer(order: Order, words: str, button: str, path: str, picture: str = "") -> Message:
    site = settings.WEB_APP_URL
    if not site:
        return Message(order.user_id, words)
    return Message(
        order.user_id,
        words,
        picture=picture and site + picture,
        button=(text(button, order.language), site + path),
    )


def words_for_admin(order: Order) -> str:
    lines = [f"New order {order.pk}"]
    lines += [item.label("en") for item in order.items.all()]
    lines.append(f"Total: {total_for_admin(order)}")
    if order.address:
        lines.append(f"Address: {order.address}")
    if order.comment:
        lines.append(f"Comment: {order.comment}")
    return "\n".join(lines)


def total_for_admin(order: Order) -> str:
    if order.method == Order.Method.STARS:
        return f"{order.total} Stars"
    money = f"{order.total / 100:.2f} {settings.CURRENCY}"
    if order.method == Order.Method.TON:
        return f"{money}, paid {order.ton_amount.normalize():f} GRAM"
    return f"{money}, paid by {order.get_method_display().lower()}"
