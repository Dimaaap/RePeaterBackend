import asyncio

import httpx

from core.config import settings
from core.models import db_helper
from entities import reminders
from entities.users import telegram

API_URL = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}"


async def handle(client: httpx.AsyncClient, message: dict) -> None:
    chat = message.get("chat", {})
    parts = message.get("text", "").split()

    if chat.get("type") != "private" or not parts or parts[0] != "/start":
        return
    connected = False

    if len(parts) == 2:
        async with db_helper.session_factory() as session:
            connected = await telegram.connect(session, parts[1], chat["id"])
    text = ("Telegram підключено до RePeater ✅" if connected
            else "Посилання недійсне. Створи нове в налаштуваннях RePeater")

    await client.post(f"{API_URL}/sendMessage", json={"chat_id": chat["id"], "text": text})


async def main() -> None:
    async with httpx.AsyncClient(timeout=40) as client:
        await asyncio.gather(poll(client), reminders.run(client, API_URL))


async def poll(client: httpx.AsyncClient) -> None:
    offset = 0

    while True:
        try:
            response = await client.get(f"{API_URL}/getUpdates",
                                        params={"offset": offset, "timeout": 30})
            response.raise_for_status()

            for item in response.json()["result"]:
                offset = item["update_id"] + 1

                if "message" in item:
                    await handle(client, item["message"])
        except Exception as error:
            print("Bot error:", type(error).__name__)
            await asyncio.sleep(5)

if __name__ == "__main__":
    asyncio.run(main())