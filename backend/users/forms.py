from django import forms
from django.core.cache import cache
from unfold.forms import AuthenticationForm

MAX_FAILURES = 5
LOCK_SECONDS = 900


def client_address(request) -> str:
    """The proxy adds the last address, the ones before it can be made up."""
    forwarded = request.headers.get("X-Forwarded-For", "")
    return forwarded.rpartition(",")[2].strip() or request.META["REMOTE_ADDR"]


class AdminLoginForm(AuthenticationForm):
    """Wrong passwords in a row close one account for one address for a while."""

    # Our username is a number, and a word in its place would end in an error 500.
    username = forms.IntegerField(label="Telegram ID", min_value=1)

    def clean(self):
        # Without the address any stranger could lock the administrator out.
        key = f"admin-login:{client_address(self.request)}:{self.cleaned_data.get('username')}"
        if cache.get(key, 0) >= MAX_FAILURES:
            raise forms.ValidationError("Too many tries. Wait 15 minutes.")
        try:
            data = super().clean()
        except forms.ValidationError:
            # Not incr(): in the database cache it would forget LOCK_SECONDS.
            cache.set(key, cache.get(key, 0) + 1, LOCK_SECONDS)
            raise
        cache.delete(key)
        return data
