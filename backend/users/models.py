from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models

from .managers import CustomUserManager
from .utils import generate_referral_code


class CustomUser(AbstractBaseUser, PermissionsMixin):
    telegram_id = models.PositiveBigIntegerField("Telegram ID", primary_key=True)
    # Not unique: people swap usernames in Telegram, and many have none.
    username = models.CharField(max_length=64, blank=True)
    first_name = models.CharField(max_length=128, blank=True)
    avatar = models.URLField(max_length=500, blank=True)
    # Change it only through ledger.services.post_entry.
    balance = models.PositiveBigIntegerField("bonuses", default=0)
    referral_code = models.CharField(max_length=20, unique=True, default=generate_referral_code)
    referred_by = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, blank=True, related_name="referrals"
    )
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, null=True)

    objects = CustomUserManager()

    USERNAME_FIELD = "telegram_id"

    class Meta:
        db_table = "user"
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return self.username or self.first_name or str(self.telegram_id)

    def get_username(self) -> str:
        # Django expects text here, and the admin theme takes its first letter.
        return str(self.telegram_id)
