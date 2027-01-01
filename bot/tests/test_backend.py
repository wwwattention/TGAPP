import unittest

from aiohttp import web
from aiohttp.test_utils import TestServer

from services.backend import Backend, BackendRefused, BackendUnavailable


class BackendTest(unittest.IsolatedAsyncioTestCase):
    """Talks to a real local server."""

    async def asyncSetUp(self):
        self.status = 200

        async def answer(request):
            self.secret = request.headers.get("X-Bot-Secret")
            return web.json_response({"user_ids": [1]}, status=self.status)

        app = web.Application()
        app.router.add_route("*", "/api/bot/{path:.*}", answer)
        self.server = TestServer(app)
        await self.server.start_server()
        self.addAsyncCleanup(self.server.close)
        self.backend = Backend(str(self.server.make_url("")).rstrip("/"), "s3cret")
        self.addAsyncCleanup(self.backend.close)

    async def test_sends_the_secret(self):
        self.assertEqual(await self.backend.user_ids(), [1])
        self.assertEqual(self.secret, "s3cret")

    async def test_tells_a_refusal_from_a_failure_that_can_be_repeated(self):
        for status, error in (
            (400, BackendRefused),
            (409, BackendRefused),
            (403, BackendUnavailable),
            (429, BackendUnavailable),
            (500, BackendUnavailable),
        ):
            self.status = status
            with self.subTest(status), self.assertRaises(error):
                await self.backend.user_ids()

    async def test_a_dead_server_can_be_tried_again(self):
        await self.server.close()
        with self.assertRaises(BackendUnavailable):
            await self.backend.user_ids()
