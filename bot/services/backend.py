import aiohttp


class BackendUnavailable(Exception):
    """No answer or a server error. The same request can be sent again."""


class BackendRefused(Exception):
    """The backend understood the request and said no. Repeating will not help."""


class Backend:
    """The only way the bot talks to the API."""

    def __init__(self, url: str, secret: str):
        self._url = f"{url}/api/bot/"
        self._headers = {"X-Bot-Secret": secret}
        self._session: aiohttp.ClientSession | None = None

    async def close(self) -> None:
        if self._session:
            await self._session.close()

    async def request(
        self, method: str, path: str, data: dict | None = None, timeout: float = 15
    ) -> dict:
        if self._session is None:
            self._session = aiohttp.ClientSession(headers=self._headers)
        try:
            async with self._session.request(
                method,
                self._url + path,
                json=data,
                timeout=aiohttp.ClientTimeout(total=timeout),
            ) as response:
                # A wrong secret is a setup mistake: keep retrying until it is fixed.
                if response.status >= 500 or response.status in (403, 404, 429):
                    raise BackendUnavailable(f"{path}: HTTP {response.status}")
                if response.status >= 400:
                    raise BackendRefused(f"{path}: HTTP {response.status}")
                return await response.json()
        except (aiohttp.ClientError, TimeoutError) as error:
            raise BackendUnavailable(f"{path}: {type(error).__name__}") from error

    async def save_user(
        self, telegram_id: int, username: str, first_name: str, start_param: str
    ) -> None:
        await self.request(
            "POST",
            "users/",
            {
                "telegram_id": telegram_id,
                "username": username,
                "first_name": first_name,
                "start_param": start_param,
            },
        )

    async def user_ids(self) -> list[int]:
        return (await self.request("GET", "users/ids/", timeout=60))["user_ids"]

    async def pre_checkout_error(self, code: str, user_id: int, currency: str, amount: int) -> str:
        data = {"code": code, "user_id": user_id, "currency": currency, "amount": amount}
        # Telegram waits for an answer for 10 seconds.
        return (await self.request("POST", "pre-checkout/", data, timeout=7))["error"]
