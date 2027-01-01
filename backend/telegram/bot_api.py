import logging
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from html import unescape
from typing import Any

import httpx
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone
from django.utils.html import strip_tags

logger = logging.getLogger(__name__)

EMULATOR_CHAT = "emulator-chat"


# One thread per process sends the messages, so nobody waits for them. It starts with the
# first message, after gunicorn has made its workers, and finishes its work before an exit.
# It must not touch the database: nobody would close its connection.
background = ThreadPoolExecutor(max_workers=1, thread_name_prefix="bot-messages")


@dataclass(frozen=True)
class Message:
    chat_id: int
    # HTML of Telegram, so everything that a person typed must be escaped.
    text: str
    picture: str = ""
    # The words on it and the address in the app.
    button: tuple[str, str] | None = None

    def params(self) -> dict[str, Any]:
        params: dict[str, Any] = {"chat_id": self.chat_id, "parse_mode": "HTML"}
        if self.button:
            words, url = self.button
            button = {"text": words, "style": "primary", "web_app": {"url": url}}
            params["reply_markup"] = {"inline_keyboard": [[button]]}
        return params


class TelegramError(Exception):
    pass


class TelegramUnavailable(TelegramError):
    """No answer at all, unlike a refusal."""


def call(method: str, *, client: httpx.Client | None = None, timeout: float = 10, **params) -> Any:
    """Call the Bot API. https://core.telegram.org/bots/api"""
    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/{method}"
    try:
        answer = (client or httpx).post(url, json=params, timeout=timeout).json()
    except (httpx.HTTPError, ValueError) as error:
        # The error text holds the URL, and the URL holds the bot token.
        raise TelegramUnavailable(f"{method}: {type(error).__name__}") from None
    if not answer.get("ok"):
        raise TelegramError(answer.get("description", "unknown error"))
    return answer["result"]


def send_messages(messages: list[Message]) -> None:
    """Returns at once. A message that fails is only logged."""
    if settings.EMULATOR:
        # The emulator shows them in place of a chat, see emulator/views.py.
        now = timezone.now()
        new = [
            {"chat_id": m.chat_id, "text": unescape(strip_tags(m.text)), "sent_at": now}
            for m in messages
        ]
        cache.set(EMULATOR_CHAT, [*cache.get(EMULATOR_CHAT, []), *new][-20:], None)
        for message in new:
            logger.info("The bot writes to %s: %s", message["chat_id"], message["text"])
        return
    background.submit(deliver, messages)


def deliver(messages: list[Message]) -> None:
    with httpx.Client() as client:
        for number, message in enumerate(messages):
            try:
                send(message, client)
            except TelegramUnavailable as error:
                # The next ones would only wait for the same timeout.
                logger.warning("%s messages not sent: %s", len(messages) - number, error)
                return
            except TelegramError as error:
                # People block the bot, the others still get their message.
                logger.warning("No message to %s: %s", message.chat_id, error)


def send(message: Message, client: httpx.Client) -> None:
    params = message.params()
    if message.picture:
        try:
            # Telegram downloads the picture itself, that takes longer than a text.
            photo = {"photo": message.picture, "caption": message.text}
            call("sendPhoto", client=client, timeout=10, **params, **photo)
            return
        except TelegramUnavailable:
            raise
        except TelegramError as error:
            logger.warning("No picture for %s: %s", message.chat_id, error)
    call("sendMessage", client=client, timeout=3, **params, text=message.text)


def bot_username() -> str:
    """Needed for invite links. Asked once an hour, not on every visit."""
    if settings.EMULATOR:
        return "your_bot"
    name = cache.get("bot_username")
    if name is None:
        try:
            name, seconds = call("getMe")["username"], 3600
        except TelegramError as error:
            logger.warning("Cannot get the bot username: %s", error)
            # Remember a failure too, or every visitor would wait for a dead Telegram.
            name, seconds = "", 30
        cache.set("bot_username", name, seconds)
    return name
