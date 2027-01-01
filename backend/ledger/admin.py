import uuid

from django import forms
from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import Entry
from .services import post_entry


class AdjustmentForm(forms.ModelForm):
    def clean(self):
        data = super().clean()
        user, amount = data.get("user"), data.get("amount")
        if amount == 0:
            self.add_error("amount", "Zero changes nothing.")
        elif user and amount and user.balance + amount < 0:
            self.add_error("amount", f"The balance is only {user.balance}.")
        return data


@admin.register(Entry)
class EntryAdmin(ModelAdmin):
    """History is never edited. A superuser corrects a balance by adding an entry."""

    form = AdjustmentForm
    list_display = ("created_at", "user", "kind", "amount", "balance_after", "key")
    list_filter = ("kind", "created_at")
    search_fields = ("user__telegram_id", "user__username", "key")
    autocomplete_fields = ("user",)

    def get_fields(self, request, obj=None):
        return self.list_display if obj else ("user", "amount")

    def save_model(self, request, obj, form, change):
        key = f"adjustment:{uuid.uuid4()}"
        entry, _ = post_entry(obj.user_id, obj.amount, Entry.Kind.ADJUSTMENT, key)
        obj.pk = entry.pk

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
