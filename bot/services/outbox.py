"""Payments must reach the backend even if it is down when they arrive.

Telegram reports a payment once. The bot writes it to a file first and sends
it after that, again and again, until the backend confirms.
"""

import asyncio
import json
import logging
import sqlite3
from collections.abc import Awaitable, Callable

from services.backend import Backend, BackendRefused, BackendUnavailable

logger = logging.getLogger(__name__)

FIRST_DELAY = 1
MAX_DELAY = 60

OnRefused = Callable[[str, dict], Awaitable[None]]


class Outbox:
    def __init__(self, path: str, backend: Backend, on_refused: OnRefused):
        self._db = sqlite3.connect(path, autocommit=True)
        self._db.execute(
            "CREATE TABLE IF NOT EXISTS job ("
            "id INTEGER PRIMARY KEY, path TEXT NOT NULL, data TEXT NOT NULL, "
            "refused INTEGER NOT NULL DEFAULT 0, UNIQUE (path, data))"
        )
        self._backend = backend
        self._on_refused = on_refused
        self._wake = asyncio.Event()

    def put(self, path: str, data: dict) -> None:
        self._db.execute(
            "INSERT OR IGNORE INTO job (path, data) VALUES (?, ?)",
            (path, json.dumps(data, sort_keys=True)),
        )
        self._wake.set()

    def close(self) -> None:
        self._db.close()

    def waiting(self) -> int:
        return self._db.execute("SELECT count(*) FROM job WHERE refused = 0").fetchone()[0]

    async def flush(self) -> bool:
        """Send everything in the order it came. False if the backend is not ready.

        The order matters: a refund must not overtake its payment.
        """
        while True:
            job = self._db.execute(
                "SELECT id, path, data FROM job WHERE refused = 0 ORDER BY id LIMIT 1"
            ).fetchone()
            if job is None:
                return True
            job_id, path, raw = job
            data = json.loads(raw)
            try:
                await self._backend.request("POST", path, data)
            except BackendUnavailable as error:
                logger.warning("Will retry: %s", error)
                return False
            except BackendRefused as error:
                # Kept in the file, so a person can look into it.
                logger.error("Refused: %s", error)
                self._db.execute("UPDATE job SET refused = 1 WHERE id = ?", (job_id,))
                await self._report(path, data)
            else:
                self._db.execute("DELETE FROM job WHERE id = ?", (job_id,))

    async def _report(self, path: str, data: dict) -> None:
        """A message that did not go out must not stop the queue."""
        try:
            await self._on_refused(path, data)
        except Exception:
            logger.warning("Could not send a message about a payment", exc_info=True)

    async def _try_to_flush(self) -> bool:
        """If this loop died, payments would wait for a restart, so it survives any error."""
        try:
            return await self.flush()
        except Exception:
            logger.exception("Payments wait because of an unexpected error")
            return False

    async def run(self) -> None:
        delay = FIRST_DELAY
        while True:
            self._wake.clear()
            if await self._try_to_flush():
                delay = FIRST_DELAY
                await self._wake.wait()
            else:
                await asyncio.sleep(delay)
                delay = min(delay * 2, MAX_DELAY)
