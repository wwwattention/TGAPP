from django.conf import settings
from django.utils.crypto import constant_time_compare
from rest_framework.permissions import BasePermission
from rest_framework.views import APIView


class IsBot(BasePermission):
    """Lets in only our own bot, which sends the shared secret in a header."""

    def has_permission(self, request, view):
        secret = request.headers.get("X-Bot-Secret", "")
        return bool(settings.BOT_SECRET) and constant_time_compare(secret, settings.BOT_SECRET)


class BotView(APIView):
    """The base of every /api/bot/ endpoint."""

    authentication_classes = []
    permission_classes = [IsBot]
    serializer_class = None

    def validated(self, request) -> dict:
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        return serializer.validated_data
