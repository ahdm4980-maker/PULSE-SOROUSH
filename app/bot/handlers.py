from typing import Any
from app.bot.client import SoroushBotClient

async def handle_update(bot: SoroushBotClient, update: dict[str, Any]) -> None:
    message = update.get("message")
    if not isinstance(message, dict):
        return
    text = message.get("text")
    chat = message.get("chat")
    if not isinstance(text, str) or not isinstance(chat, dict):
        return
    chat_id = chat.get("id")
    if chat_id is None:
        return
    command = text.strip().split(maxsplit=1)[0].split("@", 1)[0].lower()
    if command == "/start":
        await bot.send_message(chat_id, "سلام! ربات PULSE-SOROUSH متصل شد. برای دیدن فرمان‌ها /help را بفرست.")
    elif command == "/ping":
        await bot.send_message(chat_id, "🏓 ربات فعاله.")
    elif command == "/help":
        await bot.send_message(chat_id, "فرمان‌های آزمایشی:\n/start — شروع\n/ping — بررسی اتصال\n/help — راهنما")
