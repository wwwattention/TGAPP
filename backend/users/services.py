from django.db import transaction

from .models import CustomUser

REFERRAL_PREFIX = "ref_"


def sync_user(
    telegram_id: int,
    username: str = "",
    first_name: str = "",
    avatar: str = "",
    start_param: str = "",
) -> CustomUser:
    """Create the user, or save what has changed in their Telegram profile.

    Runs on every request, so a user we know costs one query.
    """
    profile = {"username": username[:64], "first_name": first_name[:128]}
    if avatar and len(avatar) <= 500:
        profile["avatar"] = avatar

    user = CustomUser.objects.filter(pk=telegram_id).first()
    if user is None:
        return create_user(telegram_id, profile, start_param)

    changed = [name for name, value in profile.items() if getattr(user, name) != value]
    if changed:
        for name in changed:
            setattr(user, name, profile[name])
        user.save(update_fields=changed)
    return user


@transaction.atomic
def create_user(telegram_id: int, profile: dict[str, str], start_param: str) -> CustomUser:
    inviter = find_inviter(telegram_id, start_param)
    # The app sends its first requests in parallel, only one of them creates the user.
    user, _ = CustomUser.objects.get_or_create(
        telegram_id=telegram_id, defaults=profile | {"referred_by": inviter}
    )
    return user


def find_inviter(telegram_id: int, start_param: str) -> CustomUser | None:
    if not start_param.startswith(REFERRAL_PREFIX):
        return None
    code = start_param.removeprefix(REFERRAL_PREFIX)
    return CustomUser.objects.filter(referral_code=code).exclude(pk=telegram_id).first()
