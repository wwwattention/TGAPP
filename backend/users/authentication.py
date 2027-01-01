from django.conf import settings
from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed, PermissionDenied

from telegram.init_data import ExpiredInitData, InitData, InvalidInitData, check_init_data

from .models import CustomUser
from .services import sync_user


class InitDataAuthentication(BaseAuthentication):
    """`Authorization: tma <init data>`: Telegram signs users in, on every request.

    Init data works like a password until it expires, so never log it.
    """

    def authenticate(self, request) -> tuple[CustomUser, InitData] | None:
        scheme, _, raw = request.headers.get("Authorization", "").partition(" ")
        if scheme.lower() != "tma":
            return None
        try:
            data = check_init_data(
                raw, settings.TELEGRAM_BOT_TOKEN, settings.TELEGRAM_AUTH_MAX_AGE_SECONDS
            )
        except ExpiredInitData as error:
            raise AuthenticationFailed(code="init_data_expired") from error
        except InvalidInitData as error:
            raise AuthenticationFailed(code="init_data_invalid") from error

        user = sync_user(
            telegram_id=data.user["id"],
            username=data.user.get("username", ""),
            first_name=data.user.get("first_name", ""),
            avatar=data.user.get("photo_url", ""),
            start_param=data.start_param,
        )
        if not user.is_active:
            raise PermissionDenied(code="blocked")
        return user, data

    def authenticate_header(self, request) -> str:
        # Without it REST framework answers 403 instead of 401.
        return "tma"


class InitDataScheme(OpenApiAuthenticationExtension):
    target_class = InitDataAuthentication
    name = "initData"

    def get_security_definition(self, auto_schema):
        return {"type": "apiKey", "in": "header", "name": "Authorization"}
