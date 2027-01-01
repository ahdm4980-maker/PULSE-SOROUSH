from typing import Any
from app.bot.client import SoroushBotClient


async def handle_update(bot: SoroushBotClient, update: dict[str, Any]) -> None:
    message = update.get("message")
    if not isinstance(message, dict):
        return

    text = message.get("text")
    chat = message.get("chat")
    message_id = message.get("message_id")
    if not isinstance(text, str) or not isinstance(chat, dict):
        return

    chat_id = chat.get("id")
    if chat_id is None or not isinstance(message_id, int):
        return

    command = text.strip().split(maxsplit=1)[0].split("@", 1)[0].lower()
    command = command.removeprefix("/")

    if command == "شروع":
        answer = "سلام! ربات PULSE-SOROUSH متصل شد. برای دیدن فرمان‌ها «راهنما» را بفرست."
    elif command == "پینگ":
        answer = "🏓 ربات فعاله."
    elif command == "راهنما":
        answer = (
            "فرمان‌های ربات:\n"
            "/شروع — آغاز کار ربات\n"
            "/پینگ — بررسی اتصال\n"
            "/راهنما — نمایش این راهنما"
        )
    else:
        return

    await bot.send_message(chat_id, answer, reply_to_message_id=message_id)
