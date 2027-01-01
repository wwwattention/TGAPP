from unittest import mock

from django.test import SimpleTestCase

from telegram.init_data import (
    ExpiredInitData,
    InvalidInitData,
    check_init_data,
    sign_init_data,
)

ANN = {"id": 1001, "username": "ann", "first_name": "Ann"}


class InitDataTest(SimpleTestCase):
    def test_accepts_what_telegram_signed(self):
        data = check_init_data(sign_init_data(ANN, "1:token", "ref_X"), "1:token", 60)
        self.assertEqual((data.user, data.start_param), (ANN, "ref_X"))

    def test_matches_a_signature_made_by_other_code(self):
        # Computed with openssl by the steps from the documentation of Telegram.
        raw = (
            "auth_date=1700000000&user=%7B%22id%22%3A1001%7D"
            "&hash=5547560989d8f30ee898e650e940b0ee667c2bfd40de1616e5bcacaaf08c64dc"
        )
        with mock.patch("telegram.init_data.time.time", return_value=1_700_000_010):
            self.assertEqual(check_init_data(raw, "1:token", 60).user, {"id": 1001})

    def test_refuses_another_bot_token(self):
        with self.assertRaises(InvalidInitData):
            check_init_data(sign_init_data(ANN, "1:token"), "2:token", 60)

    def test_refuses_a_changed_user(self):
        raw = sign_init_data(ANN, "1:token").replace("1001", "1002")
        with self.assertRaises(InvalidInitData):
            check_init_data(raw, "1:token", 60)

    def test_refuses_data_that_is_too_old_or_from_the_future(self):
        for made_at in (1_000, 9_999_999_999):
            with mock.patch("telegram.init_data.time.time", return_value=made_at):
                raw = sign_init_data(ANN, "1:token")
            with self.subTest(made_at), self.assertRaises(ExpiredInitData):
                check_init_data(raw, "1:token", 60)

    def test_refuses_garbage(self):
        for raw in ("", "hash=", "hash=абв", "user=1&hash=00"):
            with self.subTest(raw), self.assertRaises(InvalidInitData):
                check_init_data(raw, "1:token", 60)
