from io import StringIO

from django.core.management import call_command
from django.test import TestCase, override_settings

from shop.tests.base import CART, ShopTestCase
from users.models import CustomUser


class EmulatorTest(ShopTestCase):
    def test_signs_in_through_the_real_check(self):
        raw = self.client.get("/api/dev/init-data/?id=7&username=bob").json()["init_data"]
        profile = self.client.get("/api/me/", headers={"Authorization": f"tma {raw}"}).json()
        self.assertEqual((profile["telegram_id"], profile["username"]), (7, "bob"))

    def test_a_wrong_id_is_a_form_error(self):
        response = self.client.get("/api/dev/init-data/?id=bob")
        self.assertEqual((response.status_code, response.json()["code"]), (400, "invalid"))

    def pay(self, code):
        with self.captureOnCommitCallbacks(execute=True):
            return self.client.post(f"/api/dev/invoices/{code}/").status_code

    def test_a_test_card_pays_an_order_once(self):
        answer = self.buy(CART, "card", language="ru").json()
        code, number = answer["order"]["code"], answer["order"]["number"]
        self.assertEqual(answer["invoice_link"], f"https://t.me/$dev-{code}")
        self.assertEqual(
            self.client.get(f"/api/dev/invoices/{code}/").json(),
            {
                "title": f"Заказ {number}",
                "lines": [
                    {"label": "2 × Латте", "amount": 900},
                    {"label": "1 × Круассан", "amount": 340},
                ],
                "amount": 1240,
                "currency": "USD",
            },
        )
        self.assertEqual([self.pay(code), self.pay(code)], [200, 409])
        [message] = self.client.get("/api/dev/messages/").json()
        self.assertEqual(message["chat_id"], 1)
        self.assertIn(f"Заказ {number} оплачен", message["text"])

    def test_test_stars_open_the_guide(self):
        code = self.code({"guide": 1}, "stars")
        invoice = self.client.get(f"/api/dev/invoices/{code}/").json()
        self.assertEqual((invoice["amount"], invoice["currency"]), (150, "XTR"))
        self.pay(code)
        self.assertEqual(self.look(code)["status"], "paid")

    def test_a_test_transfer_pays_the_order(self):
        code = self.code(CART, "ton")
        self.client.post(f"/api/dev/transfers/{code}/")
        self.assertEqual(self.look(code)["status"], "paid")


class DemoAdminTest(TestCase):
    def demo(self):
        call_command("demo", stdout=StringIO())

    def test_the_first_emulated_user_can_open_the_admin(self):
        CustomUser.objects.create_user(1, username="alex", balance=50)
        for _ in range(2):
            self.demo()
        self.assertTrue(self.client.login(username=1, password="admin"))
        self.assertEqual(CustomUser.objects.get(is_superuser=True).balance, 50)

    @override_settings(EMULATOR=False)
    def test_a_server_gets_no_known_password(self):
        self.demo()
        self.assertFalse(CustomUser.objects.exists())
