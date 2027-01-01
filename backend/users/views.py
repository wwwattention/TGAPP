from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from telegram.bot_view import BotView

from .models import CustomUser
from .serializers import BotUserSerializer, UserSerializer
from .services import sync_user


class MeView(APIView):
    @extend_schema(responses=UserSerializer)
    def get(self, request):
        return Response(UserSerializer(request.user).data)


class BotUserView(BotView):
    """The bot reports everyone who pressed /start."""

    serializer_class = BotUserSerializer

    def post(self, request):
        sync_user(**self.validated(request))
        return Response({"status": "ok"})


class BotUserIdsView(BotView):
    """Recipients for a broadcast."""

    @extend_schema(responses={200: {"type": "object"}})
    def get(self, request):
        users = CustomUser.objects.filter(is_active=True).order_by("telegram_id")
        return Response({"user_ids": list(users.values_list("telegram_id", flat=True))})
