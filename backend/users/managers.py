from django.contrib.auth.base_user import BaseUserManager


class CustomUserManager(BaseUserManager):
    """Users are identified by their Telegram ID."""

    def create_user(self, telegram_id, password=None, **extra_fields):
        user = self.model(telegram_id=telegram_id, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, telegram_id, password=None, **extra_fields):
        extra_fields |= {"is_staff": True, "is_superuser": True}
        return self.create_user(telegram_id, password, **extra_fields)
