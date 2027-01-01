from rest_framework import serializers

from .models import CustomUser


class UserSerializer(serializers.ModelSerializer):
    bonuses = serializers.IntegerField(source="balance")

    class Meta:
        model = CustomUser
        fields = ("telegram_id", "username", "first_name", "avatar", "bonuses", "referral_code")


class BotUserSerializer(serializers.Serializer):
    telegram_id = serializers.IntegerField(min_value=1)
    username = serializers.CharField(max_length=64, allow_blank=True, default="")
    first_name = serializers.CharField(max_length=128, allow_blank=True, default="")
    start_param = serializers.CharField(max_length=512, allow_blank=True, default="")
