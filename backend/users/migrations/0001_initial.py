# Generated for the Telegram Mini App Base Template.

import decimal

import django.core.validators
from django.db import migrations, models
import django.db.models.deletion

import users.utils


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.CreateModel(
            name="CustomUser",
            fields=[
                ("password", models.CharField(max_length=128, verbose_name="password")),
                (
                    "last_login",
                    models.DateTimeField(
                        blank=True,
                        null=True,
                        verbose_name="last login",
                    ),
                ),
                (
                    "is_superuser",
                    models.BooleanField(
                        default=False,
                        help_text="Designates that this user has all permissions without explicitly assigning them.",
                        verbose_name="superuser status",
                    ),
                ),
                (
                    "telegram_id",
                    models.PositiveBigIntegerField(
                        primary_key=True,
                        serialize=False,
                        unique=True,
                        verbose_name="Telegram ID",
                    ),
                ),
                (
                    "username",
                    models.CharField(
                        max_length=50,
                        unique=True,
                        verbose_name="Username",
                    ),
                ),
                (
                    "avatar",
                    models.URLField(
                        blank=True,
                        default="https://i.pravatar.cc/300",
                        verbose_name="Avatar URL",
                    ),
                ),
                (
                    "telegram_access_hash",
                    models.BigIntegerField(blank=True, null=True),
                ),
                (
                    "wallet",
                    models.CharField(
                        blank=True,
                        max_length=48,
                        null=True,
                        unique=True,
                        verbose_name="Wallet",
                    ),
                ),
                (
                    "balance",
                    models.DecimalField(
                        decimal_places=2,
                        default=decimal.Decimal("0.00"),
                        max_digits=10,
                        validators=[
                            django.core.validators.MinValueValidator(
                                decimal.Decimal("0.00")
                            )
                        ],
                        verbose_name="Balance",
                    ),
                ),
                (
                    "referral_balance",
                    models.DecimalField(
                        decimal_places=2,
                        default=decimal.Decimal("0.00"),
                        max_digits=10,
                        validators=[
                            django.core.validators.MinValueValidator(
                                decimal.Decimal("0.00")
                            )
                        ],
                        verbose_name="Referral balance",
                    ),
                ),
                (
                    "referral_code",
                    models.CharField(
                        default=users.utils.generate_referral_code,
                        max_length=20,
                        verbose_name="Referral code",
                    ),
                ),
                (
                    "created_at",
                    models.DateTimeField(
                        auto_now_add=True,
                        null=True,
                        verbose_name="Created at",
                    ),
                ),
                ("is_active", models.BooleanField(default=True)),
                ("is_staff", models.BooleanField(default=False)),
                (
                    "groups",
                    models.ManyToManyField(
                        blank=True,
                        related_name="customuser_set",
                        to="auth.group",
                    ),
                ),
                (
                    "referred_by",
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="referrals",
                        to="users.customuser",
                        verbose_name="Referrer",
                    ),
                ),
                (
                    "user_permissions",
                    models.ManyToManyField(
                        blank=True,
                        related_name="customuser_set",
                        to="auth.permission",
                    ),
                ),
            ],
            options={
                "verbose_name": "User",
                "verbose_name_plural": "Users",
                "db_table": "user",
                "indexes": [
                    models.Index(
                        fields=["-created_at", "-telegram_id"],
                        name="user_created_13735b_idx",
                    )
                ],
            },
        ),
    ]
