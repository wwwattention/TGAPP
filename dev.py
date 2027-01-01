#!/usr/bin/env python3
"""Starts the whole project on your machine: python dev.py

Installs what is missing, prepares the database and opens the app in a Telegram
emulator. No bot token needed. With a token in .env it starts the real bot.
"""

import argparse
import os
import secrets
import shutil
import signal
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"
BOT = ROOT / "bot"
FRONTEND = ROOT / "frontend"
WINDOWS = os.name == "nt"

API_PORT = 8000
APP_PORT = 5173
MANAGERS = ("uv", "poetry", "pip")


def run(*command: str | Path, cwd: Path = ROOT) -> None:
    subprocess.run([str(part) for part in command], cwd=cwd, check=True)


def need(name: str, hint: str) -> str:
    """The full path of a program. On Windows yarn and npx are .cmd files."""
    path = shutil.which(name)
    if path is None:
        sys.exit(f"{name} is not installed. {hint}")
    return path


def venv_python(folder: Path) -> Path:
    return folder / ("Scripts/python.exe" if WINDOWS else "bin/python")


def install_python(manager: str) -> Path:
    """Install the packages and return the Python that has them."""
    python = venv_python(ROOT / ".venv")
    if manager == "uv":
        run(need("uv", "See https://docs.astral.sh/uv"), "sync", "--quiet")
        return python
    if manager == "poetry":
        poetry = need("poetry", "See https://python-poetry.org")
        run(poetry, "install", "--quiet")
        info = [poetry, "env", "info", "--executable"]
        return Path(subprocess.check_output(info, cwd=ROOT, text=True).strip())
    if sys.version_info < (3, 13):
        sys.exit("Python 3.13 or newer is needed. Or install uv, it brings its own Python.")
    if not python.exists():
        run(sys.executable, "-m", "venv", ROOT / ".venv")
    # A .venv made by uv comes without pip.
    run(python, "-m", "ensurepip", "--default-pip")
    run(python, "-m", "pip", "install", "--quiet", "-r", "requirements.txt")
    return python


def install_frontend() -> None:
    hint = "Get Node.js 22 or newer at https://nodejs.org"
    version = subprocess.check_output([need("node", hint), "--version"], text=True)
    if int(version.lstrip("v").split(".")[0]) < 22:
        sys.exit(f"Node.js {version.strip()} is too old. {hint}")
    yarn = shutil.which("yarn")
    command = [yarn] if yarn else [need("npx", hint), "--yes", "yarn@1.22.22"]
    run(*command, "install", "--frozen-lockfile", "--silent", cwd=FRONTEND)


def is_open(port: int) -> bool:
    with socket.socket() as probe:
        probe.settimeout(0.5)
        return probe.connect_ex(("127.0.0.1", port)) == 0


def wait_for(port: int, process: subprocess.Popen) -> None:
    while not is_open(port):
        if process.poll() is not None:
            sys.exit("A server did not start, the reason is above.")
        time.sleep(0.2)


def read_env(python: Path, name: str) -> str:
    code = f"from config.env import env; print(env({name!r}))"
    return subprocess.check_output([python, "-c", code], cwd=BACKEND, text=True).strip()


def stop(process: subprocess.Popen) -> None:
    if WINDOWS:
        # terminate() would leave the child of runserver alive.
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)], capture_output=True)
    else:
        process.terminate()


def prepare(manager: str) -> Path:
    for port in (API_PORT, APP_PORT):
        if is_open(port):
            sys.exit(f"Port {port} is busy. Stop the program that uses it and try again.")

    print(f"Installing packages with {manager} and yarn")
    python = install_python(manager)
    install_frontend()

    os.environ["DJANGO_DEBUG"] = "true"
    if not read_env(python, "BOT_SECRET"):
        # The bot and the API must agree on a secret, locally any value will do.
        os.environ["BOT_SECRET"] = secrets.token_hex(16)
    run(python, "manage.py", "migrate", "--verbosity", "0", cwd=BACKEND)
    run(python, "manage.py", "demo", cwd=BACKEND)
    return python


def serve(python: Path, open_browser: bool) -> None:
    # A plain kill must stop the servers too, not only Ctrl+C.
    signal.signal(signal.SIGTERM, lambda *_: sys.exit())
    # Vite is started without yarn in between, so it can be stopped.
    vite = ["node", "node_modules/vite/bin/vite.js", "--host", "127.0.0.1", "--strictPort"]
    processes = {
        "The API": subprocess.Popen([python, "manage.py", "runserver", str(API_PORT)], cwd=BACKEND),
        "Vite": subprocess.Popen([*vite, "--port", str(APP_PORT)], cwd=FRONTEND),
    }
    try:
        wait_for(API_PORT, processes["The API"])
        wait_for(APP_PORT, processes["Vite"])
        address = f"http://localhost:{APP_PORT}"
        if read_env(python, "TELEGRAM_BOT_TOKEN"):
            processes["The bot"] = subprocess.Popen([python, "bot.py"], cwd=BOT)
            print(f"\nThe app is at {address}, Telegram opens it only through https.")
            if not read_env(python, "WEB_APP_URL"):
                print("Set WEB_APP_URL in .env, without it the bot has no button to open the app.")
        else:
            print(f"\nReady: {address}\nAdmin: {address}/admin/ login 1, password admin\n")
            if open_browser:
                webbrowser.open(address)
        while True:
            for name, process in processes.items():
                if process.poll() is not None:
                    sys.exit(f"{name} has stopped, the reason is above.")
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        for process in processes.values():
            stop(process)


def main() -> None:
    parser = argparse.ArgumentParser(description="Start the project locally.")
    parser.add_argument("--with", dest="manager", choices=MANAGERS, help="Python package manager")
    parser.add_argument("--no-browser", action="store_true")
    options = parser.parse_args()
    manager = options.manager or ("uv" if shutil.which("uv") else "pip")
    serve(prepare(manager), open_browser=not options.no_browser)


if __name__ == "__main__":
    main()
