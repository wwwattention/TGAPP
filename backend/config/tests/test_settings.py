import os
import subprocess
import sys

from django.conf import settings
from django.test import SimpleTestCase

READY = {"TELEGRAM_BOT_TOKEN": "1:x", "BOT_SECRET": "x", "SECRET_KEY": "0123456789abcdef" * 4}


class SettingsTest(SimpleTestCase):
    """Loads the settings afresh, the way a server would."""

    def manage(self, *command, **env):
        clean = {"PATH": os.environ["PATH"], "PYTHON_DOTENV_DISABLED": "1"}
        return subprocess.run(
            [sys.executable, "manage.py", *command],
            cwd=settings.BASE_DIR,
            env=clean | env,
            capture_output=True,
            text=True,
        )

    def setting(self, name, **env):
        code = f"from django.conf import settings; print(settings.{name})"
        return self.manage("shell", "--no-imports", "-c", code, **env).stdout.strip()

    def emulator(self, **env):
        return self.setting("EMULATOR", **env)

    def test_only_debug_without_a_token_turns_the_emulator_on(self):
        self.assertEqual(self.emulator(DJANGO_DEBUG="1"), "True")
        self.assertEqual(self.emulator(DJANGO_DEBUG="1", TELEGRAM_BOT_TOKEN="1:x"), "False")
        self.assertEqual(self.emulator(**READY), "False")

    def test_the_processes_of_a_server_share_the_cache(self):
        name = "CACHES['default']['BACKEND']"
        self.assertTrue(self.setting(name, **READY).endswith("DatabaseCache"))
        self.assertTrue(self.setting(name, DJANGO_DEBUG="1").endswith("LocMemCache"))

    def test_a_real_bot_never_opens_the_database_of_the_emulator(self):
        name = "DATABASES['default']['NAME']"
        emulator = self.setting(name, DJANGO_DEBUG="1")
        real = self.setting(name, DJANGO_DEBUG="1", TELEGRAM_BOT_TOKEN="1:x")
        self.assertTrue(emulator.endswith("emulator.sqlite3"), emulator)
        self.assertTrue(real.endswith("db.sqlite3"), real)

    def test_production_does_not_start_without_secrets(self):
        for name in READY:
            with self.subTest(name):
                result = self.manage("check", **READY | {name: ""})
                self.assertIn(f"Set {name} in .env", result.stderr)

    def test_an_unknown_ton_network_stops_the_start(self):
        self.assertIn("TON_NETWORK", self.manage("check", **READY, TON_NETWORK="main").stderr)
        self.assertEqual(self.manage("check", **READY, TON_NETWORK="testnet").returncode, 0)

    def test_goods_cannot_be_priced_in_stars(self):
        self.assertIn("CURRENCY", self.manage("check", **READY, CURRENCY="xtr").stderr)

    def test_production_passes_the_check_of_django(self):
        result = self.manage("check", "--deploy", "--fail-level", "WARNING", **READY)
        self.assertEqual(result.returncode, 0, result.stderr)
