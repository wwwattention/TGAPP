from datetime import timedelta
from unittest import mock

from django.contrib.auth.models import Permission
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from users.models import CustomUser


class UserPageTest(TestCase):
    def setUp(self):
        self.user = CustomUser.objects.create_user(2, username="ann")
        self.client.force_login(CustomUser.objects.create_superuser(1))

    def save(self, pk, **fields):
        page = reverse("admin:users_customuser_change", args=[pk])
        return self.client.post(page, {"first_name": "New", "is_active": "on"} | fields)

    def test_staff_cannot_make_themselves_a_superuser(self):
        staff = CustomUser.objects.create_user(3, is_staff=True)
        staff.user_permissions.add(Permission.objects.get(codename="change_customuser"))
        self.client.force_login(staff)

        self.save(3, telegram_id=3, is_superuser="on", is_staff="on")
        staff.refresh_from_db()
        self.assertEqual((staff.first_name, staff.is_superuser), ("New", False))

    def test_a_superuser_can_appoint_staff(self):
        self.save(2, telegram_id=2, is_staff="on")
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_staff)

    def test_the_telegram_id_never_changes(self):
        self.assertEqual(self.save(2, telegram_id=99).status_code, 302)
        self.assertEqual(set(CustomUser.objects.values_list("pk", flat=True)), {1, 2})

    def test_users_are_not_added_by_hand(self):
        self.assertEqual(self.client.get(reverse("admin:users_customuser_add")).status_code, 403)


class LoginTest(TestCase):
    def setUp(self):
        cache.clear()
        CustomUser.objects.create_superuser(1, "correct horse")

    def sign_in(self, username, password, **headers):
        data = {"username": username, "password": password}
        return self.client.post(reverse("admin:login"), data, headers=headers)

    def test_the_right_password_opens_the_admin(self):
        self.sign_in(1, "correct horse")
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 200)

    def test_a_word_instead_of_the_id_is_a_form_error(self):
        self.assertContains(self.sign_in("admin", "admin"), "Enter a whole number")

    def test_guessing_closes_the_login_of_one_account(self):
        CustomUser.objects.create_superuser(2, "another horse")
        for _ in range(5):
            self.sign_in(1, "guess")
        self.assertContains(self.sign_in(1, "correct horse"), "Too many tries")
        self.assertEqual(self.sign_in(2, "another horse").status_code, 302)

    @override_settings(
        CACHES={
            "default": {
                "BACKEND": "django.core.cache.backends.db.DatabaseCache",
                "LOCATION": "cache",
            }
        }
    )
    def test_the_login_stays_closed_for_fifteen_minutes_on_a_server(self):
        call_command("createcachetable")
        for _ in range(5):
            self.sign_in(1, "guess")
        for minutes, status in ((14, 200), (16, 302)):
            later = timezone.now() + timedelta(minutes=minutes)
            with (
                self.subTest(minutes=minutes),
                mock.patch("django.core.cache.backends.db.tz_now", return_value=later),
            ):
                self.assertEqual(self.sign_in(1, "correct horse").status_code, status)

    def test_a_stranger_cannot_lock_the_administrator_out(self):
        for _ in range(5):
            self.sign_in(1, "guess", x_forwarded_for="6.6.6.6")
        answer = self.sign_in(1, "correct horse", x_forwarded_for="1.1.1.1")
        self.assertEqual(answer.status_code, 302)

    def test_a_made_up_address_does_not_give_more_tries(self):
        for number in range(5):
            self.sign_in(1, "guess", x_forwarded_for=f"1.1.1.{number}, 6.6.6.6")
        answer = self.sign_in(1, "correct horse", x_forwarded_for="6.6.6.6")
        self.assertContains(answer, "Too many tries")
