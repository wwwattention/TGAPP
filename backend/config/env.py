import os

from dotenv import find_dotenv, load_dotenv

# Looks in this folder and above, so one .env in the repository root is enough.
load_dotenv(find_dotenv())


def env(name: str, default: str = "") -> str:
    """Read a variable. An empty value counts as not set."""
    return os.getenv(name) or default


def env_bool(name: str, default: bool = False) -> bool:
    return env(name, str(default)).lower() in ("1", "true", "yes", "on")


def env_int(name: str, default: int) -> int:
    return int(env(name, str(default)))


def env_list(name: str, default: str = "") -> list[str]:
    return [item.strip() for item in env(name, default).split(",") if item.strip()]
