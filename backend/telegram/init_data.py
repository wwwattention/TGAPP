"""Telegram signs the data it gives to a Mini App. This checks that signature.

https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app
"""

import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from urllib.parse import parse_qsl, urlencode

CLOCK_SKEW_SECONDS = 300


class InvalidInitData(Exception):
    pass


class ExpiredInitData(InvalidInitData):
    pass


@dataclass(frozen=True)
class InitData:
    user: dict
    start_param: str


def _signature(fields: dict[str, str], bot_token: str) -> str:
    check_string = "\n".join(f"{key}={value}" for key, value in sorted(fields.items()))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    return hmac.new(secret, check_string.encode(), hashlib.sha256).hexdigest()


def sign_init_data(user: dict, bot_token: str, start_param: str = "") -> str:
    """Build init data the way Telegram does. For tests and the emulator."""
    fields = {"auth_date": str(int(time.time())), "user": json.dumps(user, separators=(",", ":"))}
    if start_param:
        fields["start_param"] = start_param
    return urlencode(fields | {"hash": _signature(fields, bot_token)})


def check_init_data(raw: str, bot_token: str, max_age: int) -> InitData:
    fields = dict(parse_qsl(raw, keep_blank_values=True))
    received = fields.pop("hash", "")
    if not hmac.compare_digest(_signature(fields, bot_token).encode(), received.encode()):
        raise InvalidInitData("bad signature")

    try:
        age = time.time() - int(fields["auth_date"])
        user = json.loads(fields["user"])
        user["id"] = int(user["id"])
    except (KeyError, TypeError, ValueError) as error:
        raise InvalidInitData("no user or auth_date") from error

    if not -CLOCK_SKEW_SECONDS <= age <= max_age:
        raise ExpiredInitData("too old")
    return InitData(user=user, start_param=fields.get("start_param", ""))
