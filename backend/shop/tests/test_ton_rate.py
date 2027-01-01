from decimal import Decimal
from unittest import mock

import httpx
from django.core.cache import cache
from django.test import SimpleTestCase, override_settings

from shop.services.ton_rate import ton_rate


@override_settings(EMULATOR=False, TON_WALLET="UQshop", CURRENCY="EUR")
class TonRateTest(SimpleTestCase):
    def setUp(self):
        cache.clear()

    def service(self, answer=None, status=200, **reply):
        request = httpx.Request("GET", "https://tonapi.io")
        reply = reply or {"return_value": httpx.Response(status, request=request, json=answer)}
        return mock.patch("shop.services.ton_rate.httpx.get", **reply)

    def price(self, value):
        return {"rates": {"GRAM": {"prices": {"EUR": value}}}}

    def test_is_asked_once_and_remembered(self):
        with self.service(self.price(1.3710752873163712)) as get:
            rates = {ton_rate() for _ in range(3)}
        self.assertEqual(rates, {Decimal("1.3710")})
        get.assert_called_once()
        self.assertEqual(get.call_args.kwargs["params"], {"tokens": "gram", "currencies": "eur"})

    def test_anything_but_a_price_means_no_ton(self):
        for answer in (
            {},
            [],
            {"rates": {}},
            {"rates": {"GRAM": {}}},
            {"rates": {"GRAM": {"prices": {"USD": 3}}}},
            *(self.price(value) for value in (0, -1, None, "NaN", "Infinity", "much")),
        ):
            cache.clear()
            with self.subTest(answer), self.service(answer):
                self.assertIsNone(ton_rate())

    def test_a_dead_service_does_not_hold_up_every_visitor(self):
        with self.service(side_effect=httpx.ConnectTimeout("slow")) as get:
            self.assertEqual({ton_rate() for _ in range(3)}, {None})
        get.assert_called_once()

    @override_settings(TON_WALLET="")
    def test_without_a_wallet_nobody_is_asked(self):
        with self.service() as get:
            self.assertIsNone(ton_rate())
        get.assert_not_called()
