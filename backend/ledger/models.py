from django.conf import settings
from django.db import models


class Entry(models.Model):
    """One change of a balance. Entries are only added, never edited."""

    class Kind(models.TextChoices):
        SPEND = "spend"
        REFUND = "refund"
        REFERRAL = "referral"
        ADJUSTMENT = "adjustment"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="entries"
    )
    kind = models.CharField(max_length=16, choices=Kind)
    amount = models.BigIntegerField(help_text="Bonuses. Negative when they leave the balance.")
    balance_after = models.PositiveBigIntegerField()
    # Names the event behind the entry, for example "order:42".
    # Being unique, it stops the same event from paying twice.
    key = models.CharField(max_length=128, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]
        verbose_name_plural = "entries"
        indexes = [models.Index(fields=["user", "-id"])]

    def __str__(self):
        return f"{self.amount:+} {self.kind}"
