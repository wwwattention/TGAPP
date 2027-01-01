from unittest import mock

from django.conf import settings
from django.test import TestCase

from telegram.init_data import sign_init_data
from users.models import CustomUser

ANN = {"id": 1001, "username": "ann", "first_name": "Ann"}


class AppTestCase(TestCase):
    def open_app(self, user=ANN, start_param=""):
        return self.send(sign_init_data(user, settings.TELEGRAM_BOT_TOKEN, start_param))

    def send(self, init_data):
        return self.client.get("/api/me/", headers={"Authorization": f"tma {init_data}"})


class SignInTest(AppTestCase):
    def refused(self, response):
        return response.status_code, response.json()["code"]

    def test_the_first_request_creates_the_user(self):
        profile = self.open_app(ANN | {"photo_url": "https://t.me/ann.jpg"}).json()
        self.assertEqual((profile["telegram_id"], profile["username"]), (1001, "ann"))
        self.assertEqual((profile["avatar"], profile["bonuses"]), ("https://t.me/ann.jpg", 0))

    def test_a_known_user_costs_one_query(self):
        self.open_app()
        with self.assertNumQueries(1):
            self.open_app(start_param="ref_ABCDEFGH")

    def test_refuses_a_bad_signature(self):
        for raw in ("", "hash=1", sign_init_data(ANN, "1:another-bot")):
            with self.subTest(raw):
                self.assertEqual(self.refused(self.send(raw)), (401, "init_data_invalid"))
        self.assertFalse(CustomUser.objects.exists())

    def test_asks_to_reopen_the_app_when_the_data_is_old(self):
        with mock.patch("telegram.init_data.time.time", return_value=1_000):
            raw = sign_init_data(ANN, settings.TELEGRAM_BOT_TOKEN)
        self.assertEqual(self.refused(self.send(raw)), (401, "init_data_expired"))

    def test_refuses_a_blocked_user(self):
        CustomUser.objects.create_user(1001, is_active=False)
        self.assertEqual(self.refused(self.open_app()), (403, "blocked"))

    def test_updates_the_profile_on_the_next_visit(self):
        self.open_app()
        self.open_app(ANN | {"username": "ann_new"})
        self.assertEqual(CustomUser.objects.get().username, "ann_new")

    def test_two_users_can_share_a_username(self):
        self.open_app()
        self.assertEqual(self.open_app(ANN | {"id": 1002}).status_code, 200)


class InviteTest(AppTestCase):
    def setUp(self):
        self.inviter = CustomUser.objects.create_user(5)
        self.link = f"ref_{self.inviter.referral_code}"

    def inviter_of(self, pk):
        return CustomUser.objects.get(pk=pk).referred_by

    def test_an_invite_link_names_the_inviter(self):
        self.open_app(start_param=self.link)
        self.assertEqual(self.inviter_of(1001), self.inviter)

    def test_an_existing_user_cannot_be_invited(self):
        self.open_app()
        self.open_app(start_param=self.link)
        self.assertIsNone(self.inviter_of(1001))

    def test_nobody_invites_themselves(self):
        self.open_app({"id": 5}, start_param=self.link)
        self.assertIsNone(self.inviter_of(5))
