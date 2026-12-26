import httpx


class TelegramError(Exception):
    def __init__(self, method: str, status_code: int):
        super().__init__(f"{method} failed with status {status_code}")
        self.status_code = status_code


class TelegramClient:
    def __init__(self, http: httpx.AsyncClient, token: str):
        self._http = http
        self._base_url = f"https://api.telegram.org/bot{token}"

    async def _call(self, method: str, **payload):
        response = await self._http.post(f"{self._base_url}/{method}", json=payload)

        if response.status_code != 200:
            raise TelegramError(method, response.status_code)

        return response.json()["result"]

    async def get_updates(self, offset: int, timeout: int = 30) -> list[dict]:
        return await self._call("getUpdates", offset=offset, timeout=timeout,
                                allowed_updates=["message", "callback_query"])

    async def send_message(self, chat_id: int, text: str, keyboard: dict | None = None) -> None:
        extra = {"reply_markup": keyboard} if keyboard else {}
        await self._call("sendMessage", chat_id=chat_id, text=text, **extra)

    async def edit_message(self, chat_id: int, message_id: int, text: str, keyboard: dict | None = None) -> None:
        extra = {"reply_markup": keyboard} if keyboard else {}
        await self._call("editMessageText", chat_id=chat_id, message_id=message_id, text=text, **extra)

    async def answer_callback(self, callback_id: str, text: str = "") -> None:
        await self._call("answerCallbackQuery", callback_query_id=callback_id, text=text)

    async def set_commands(self, commands: dict[str, str], language_code: str = "") -> None:
        await self._call("setMyCommands", language_code=language_code,
                         commands=[{"command": c, "description": d} for c, d in commands.items()])