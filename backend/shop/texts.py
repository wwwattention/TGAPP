"""What the shop writes to buyers, in HTML of Telegram. Messages for admins stay in English."""

from html import escape

# Animated emoji, from the getForumTopicIconStickers method. Telegram shows them when the
# owner of the bot has Premium, and the plain ones inside the tags to everybody else.
ANIMATED = {
    "✅": "5237699328843200968",
    "☕": "5350392020785437399",
    "🚗": "5312322066328853156",
    "🎉": "5310228579009699834",
    "❤️": "5312138559556164615",
}

EN = {
    "invoice": "Order {number}",
    "paid_goods": "✅ <b>Order {number} is paid</b>\n\n{items}\n\n"
    "We are making it and will write when it leaves.",
    "paid_digital": "🎉 <b>Thank you!</b>\n\n{title} is open in the app and stays yours.",
    "making": "☕ <b>We are making order {number}</b>",
    "on_the_way": "🚗 <b>Order {number} is on the way</b>\n\n{items}\n\n"
    "We will write when it is at your door.",
    "delivered": "🎉 <b>Order {number} is delivered</b>\n\n{items}\n\nEnjoy! ❤️",
    "open_order": "Open the order",
    "open_guide": "Read",
}

RU = {
    "invoice": "Заказ {number}",
    "paid_goods": "✅ <b>Заказ {number} оплачен</b>\n\n{items}\n\n"
    "Уже готовим. Напишем, когда он будет в пути.",
    "paid_digital": "🎉 <b>Спасибо!</b>\n\n«{title}» уже в приложении и останется у тебя.",
    "making": "☕ <b>Готовим заказ {number}</b>",
    "on_the_way": "🚗 <b>Заказ {number} уже в пути</b>\n\n{items}\n\n"
    "Напишем, когда он будет у двери.",
    "delivered": "🎉 <b>Заказ {number} доставлен</b>\n\n{items}\n\nПриятного аппетита! ❤️",
    "open_order": "Открыть заказ",
    "open_guide": "Читать",
}


def animate(words: str) -> str:
    for emoji, number in ANIMATED.items():
        words = words.replace(emoji, f'<tg-emoji emoji-id="{number}">{emoji}</tg-emoji>')
    return words


def text(key: str, language: str, **values) -> str:
    words = animate((RU if language == "ru" else EN)[key])
    return words.format(**{name: escape(str(value)) for name, value in values.items()})
