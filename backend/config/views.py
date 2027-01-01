from django.conf import settings
from django.db import connection
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from shop.services.checkout import goods_methods
from shop.services.ton_rate import ton_rate
from telegram.bot_api import bot_username


class OpenView(APIView):
    """The API is closed by default. This is the way to open an endpoint."""

    authentication_classes = []
    permission_classes = [AllowAny]


class HealthView(OpenView):
    """Fails with 500 when the database is down, so Docker can see it."""

    @extend_schema(responses=inline_serializer("Health", {"status": serializers.CharField()}))
    def get(self, request):
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        return Response({"status": "ok"})


class ConfigSerializer(serializers.Serializer):
    emulator = serializers.BooleanField()
    demo = serializers.BooleanField()
    bot_username = serializers.CharField()
    currency = serializers.CharField()
    methods = serializers.ListField(child=serializers.CharField(), help_text="For goods.")
    ton_rate = serializers.CharField(allow_null=True, help_text="The price of 1 TON.")
    invite_bonus = serializers.IntegerField()


class ConfigView(OpenView):
    """What the app must know before it can draw anything."""

    @extend_schema(responses=ConfigSerializer)
    def get(self, request):
        config = {
            "emulator": settings.EMULATOR,
            "demo": settings.DEMO,
            "bot_username": bot_username(),
            "currency": settings.CURRENCY,
            "methods": goods_methods(),
            "ton_rate": ton_rate(),
            "invite_bonus": settings.INVITE_BONUS,
        }
        return Response(ConfigSerializer(config).data)
