"""Bonuses: a gift for inviting a friend that pays for coffee. One bonus is one cent."""

from django.conf import settings

from ledger.models import Entry
from ledger.services import post_entry
from shop.models import Order
from users.models import CustomUser


def pay(order: Order) -> None:
    post_entry(order.user_id, -order.total, Entry.Kind.SPEND, f"order:{order.code}")


def give_back(order: Order) -> None:
    post_entry(order.user_id, order.total, Entry.Kind.REFUND, f"refund:{order.code}")


def reward_inviter(order: Order) -> int:
    """Thank the person who invited this buyer. Returns what they got for this order.

    The key has the friend in it, not the order, so one friend pays off once.
    """
    inviter_id = order.user.referred_by_id
    if not inviter_id or not settings.INVITE_BONUS:
        return 0
    _, created = post_entry(
        inviter_id, settings.INVITE_BONUS, Entry.Kind.REFERRAL, f"referral:{order.user_id}"
    )
    return settings.INVITE_BONUS if created else 0


def take_back_invite_bonus(order: Order) -> None:
    inviter = CustomUser.objects.select_for_update().get(pk=order.user.referred_by_id)
    # Bonuses already spent cannot be taken back, the balance stops at zero.
    taken = min(order.invite_bonus, inviter.balance)
    if taken:
        key = f"referral-refund:{order.user_id}"
        post_entry(inviter.pk, -taken, Entry.Kind.REFERRAL, key)
