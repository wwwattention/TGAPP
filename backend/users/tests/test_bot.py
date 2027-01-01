from django.test import TestCase, override_settings

from users.models import CustomUser

BOT = {"X-Bot-Secret": "s3cret"}


@override_settings(BOT_SECRET="s3cret")
class BotEndpointsTest(TestCase):
    def test_start_saves_the_user(self):
        data = {"telegram_id": 7, "username": "ann", "first_name": "Ann"}
        response = self.client.post("/api/bot/users/", data, "application/json", headers=BOT)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(CustomUser.objects.get(pk=7).username, "ann")

    def test_a_broadcast_skips_blocked_users(self):
        CustomUser.objects.create_user(7)
        CustomUser.objects.create_user(8, is_active=False)
        response = self.client.get("/api/bot/users/ids/", headers=BOT)
        self.assertEqual(response.json(), {"user_ids": [7]})

    def test_the_secret_is_required(self):
        for secret in ("", "wrong"):
            response = self.client.get("/api/bot/users/ids/", headers={"X-Bot-Secret": secret})
            self.assertEqual(response.status_code, 403)

    @override_settings(BOT_SECRET="")
    def test_an_empty_secret_never_matches(self):
        response = self.client.get("/api/bot/users/ids/", headers={"X-Bot-Secret": ""})
        self.assertEqual(response.status_code, 403)
