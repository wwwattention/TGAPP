from django.db import transaction

from config.errors import Refusal
from users.models import CustomUser

from .models import Entry


class NotEnoughBonuses(Refusal):
    default_code = "not_enough_bonuses"


@transaction.atomic
def post_entry(user_id: int, amount: int, kind: str, key: str) -> tuple[Entry, bool]:
    """Change a balance. The only place in the project that does it.

    Calling it again with the same key changes nothing and returns the
    first entry with False, so a repeated webhook is harmless.
    """
    # The lock makes parallel changes of one balance wait for each other.
    user = CustomUser.objects.select_for_update().get(pk=user_id)

    existing = Entry.objects.filter(key=key).first()
    if existing:
        return existing, False

    balance = user.balance + amount
    if balance < 0:
        raise NotEnoughBonuses
    user.balance = balance
    user.save(update_fields=["balance"])
    entry = Entry.objects.create(
        user=user, amount=amount, kind=kind, key=key, balance_after=balance
    )
    return entry, True
