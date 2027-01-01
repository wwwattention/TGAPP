"""Everything the bot answers to users. Messages for admins stay in English.

What it writes about orders comes from the backend, see backend/shop/texts.py.
"""

from config import APP_NAME, SUPPORT_CONTACT

EN = {
    "welcome": f"Hi! 👋 This is {APP_NAME}.\n\n"
    "☕ Coffee and fresh pastries, brought to your door 🥐\n\n"
    "Open the menu and pick what you like 👇",
    "open": "Open the menu",
    "community": "Community",
    "pay_later": "Payments are not available right now. Try again in a minute.",
    "invalid_invoice": "This invoice is not valid. Open the menu and order again.",
    "already_paid": "This order is already paid.",
    "not_sold": "Something in this order is no longer sold. Open the menu and order again.",
    "already_owned": "You already have this.",
    "support": f"Something wrong with an order or a payment? Write to {SUPPORT_CONTACT} "
    "and add the order number. Telegram support cannot help with orders in this shop.",
    "terms": "Terms of use: {url}",
}

RU = {
    "welcome": f"Привет! 👋 Это {APP_NAME}.\n\n"
    "☕ Кофе и свежая выпечка с доставкой 🥐\n\n"
    "Открой меню и выбери, что нравится 👇",
    "open": "Открыть меню",
    "community": "Сообщество",
    "pay_later": "Оплата сейчас недоступна. Попробуй через минуту.",
    "invalid_invoice": "Этот счёт не подходит. Открой меню и собери заказ ещё раз.",
    "already_paid": "Этот заказ уже оплачен.",
    "not_sold": "Чего-то из заказа больше нет в продаже. Открой меню и собери заказ ещё раз.",
    "already_owned": "У тебя это уже есть.",
    "support": f"Что-то не так с заказом или оплатой? Напиши {SUPPORT_CONTACT} "
    "и укажи номер заказа. Поддержка Telegram с заказами этого магазина не поможет.",
    "terms": "Условия использования: {url}",
}


def text(key: str, language: str | None, **values) -> str:
    table = RU if (language or "").startswith("ru") else EN
    return table[key].format(**values)
