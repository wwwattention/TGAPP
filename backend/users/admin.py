from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import CustomUser

RIGHTS = ("is_staff", "is_superuser", "groups", "user_permissions")


@admin.register(CustomUser)
class CustomUserAdmin(ModelAdmin):
    list_display = ("telegram_id", "username", "first_name", "balance", "is_active", "created_at")
    list_filter = ("is_active", "is_staff", "created_at")
    search_fields = ("telegram_id", "username", "first_name", "referral_code")
    readonly_fields = (
        "telegram_id",
        "balance",
        "referral_code",
        "referred_by",
        "created_at",
        "last_login",
    )
    exclude = ("password",)
    ordering = ("-telegram_id",)

    def get_readonly_fields(self, request, obj=None):
        # Otherwise staff who may edit users could make themselves a superuser.
        return self.readonly_fields if request.user.is_superuser else self.readonly_fields + RIGHTS

    def has_add_permission(self, request):
        """Users come from Telegram, administrators from `manage.py createsuperuser`."""
        return False
