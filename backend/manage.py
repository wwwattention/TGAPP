#!/usr/bin/env python
import os
import sys

from django.core.management import execute_from_command_line

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    if "test" in sys.argv[1:2]:
        # Tests must not depend on the .env of whoever runs them.
        os.environ |= {
            "PYTHON_DOTENV_DISABLED": "1",
            "DJANGO_DEBUG": "1",
            "TELEGRAM_BOT_TOKEN": "",
            "LOG_LEVEL": "CRITICAL",
        }
    execute_from_command_line(sys.argv)
