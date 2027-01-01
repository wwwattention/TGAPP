from django.contrib.auth.models import Permission
from django.db import IntegrityError
from django.test import TestCase
from django.urls import reverse_lazy

from ledger.models import Entry
from ledger.services import NotEnoughBonuses, post_entry
from users.models import CustomUser


class PostEntryTest(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(1)

    def balance(self):
        self.user.refresh_from_db()
        return self.user.balance

    def test_adds_bonuses_and_writes_history(self):
        entry, created = post_entry(1, 100, Entry.Kind.REFERRAL, "order:1")
        self.assertTrue(created)
        self.assertEqual((entry.balance_after, self.balance()), (100, 100))

    def test_the_same_key_pays_once(self):
        first, _ = post_entry(1, 100, Entry.Kind.REFERRAL, "order:1")
        second, created = post_entry(1, 100, Entry.Kind.REFERRAL, "order:1")
        self.assertFalse(created)
        self.assertEqual(first, second)
        self.assertEqual(self.balance(), 100)

    def test_never_goes_below_zero(self):
        post_entry(1, 10, Entry.Kind.ADJUSTMENT, "test")
        with self.assertRaises(NotEnoughBonuses):
            post_entry(1, -11, Entry.Kind.SPEND, "order:2")
        self.assertEqual(self.balance(), 10)
        self.assertEqual(Entry.objects.count(), 1)

    def test_balance_equals_the_sum_of_entries(self):
        for index, amount in enumerate((50, -20, 5, -35)):
            post_entry(1, amount, Entry.Kind.ADJUSTMENT, f"test:{index}")
        self.assertEqual(self.balance(), sum(Entry.objects.values_list("amount", flat=True)))

    def test_the_database_refuses_a_negative_balance(self):
        with self.assertRaises(IntegrityError):
            CustomUser.objects.update(balance=-1)


class AdjustmentTest(TestCase):
    page = reverse_lazy("admin:ledger_entry_add")

    def setUp(self):
        CustomUser.objects.create_user(1, balance=10)
        self.client.force_login(CustomUser.objects.create_superuser(9))

    def add(self, amount):
        return self.client.post(self.page, {"user": 1, "amount": amount})

    def balance(self):
        return CustomUser.objects.get(pk=1).balance

    def test_a_superuser_corrects_a_balance_through_the_ledger(self):
        self.assertRedirects(self.add(-4), reverse_lazy("admin:ledger_entry_changelist"))
        entry = Entry.objects.get()
        self.assertEqual((entry.kind, entry.amount, self.balance()), ("adjustment", -4, 6))

    def test_impossible_amounts_are_form_errors(self):
        self.assertContains(self.add(-11), "The balance is only 10.")
        self.assertContains(self.add(0), "Zero changes nothing.")
        self.assertEqual(self.balance(), 10)

    def test_other_staff_cannot_do_it(self):
        staff = CustomUser.objects.create_user(3, is_staff=True)
        staff.user_permissions.add(Permission.objects.get(codename="add_entry"))
        self.client.force_login(staff)
        self.assertEqual(self.add(1000).status_code, 403)
