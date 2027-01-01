from typing import Any
from app.bot.client import SoroushBotClient
from app.bot.command_service import CommandService
from app.moderation.anti_spam import assess_text


async def handle_update(bot: SoroushBotClient, update: dict[str, Any],
                        commands: CommandService) -> None:
    message = update.get("message")
    if not isinstance(message, dict):
        return
    text = message.get("text")
    chat = message.get("chat")
    sender = message.get("from") or message.get("sender")
    message_id = message.get("message_id")
    if not isinstance(text, str) or not isinstance(chat, dict):
        return
    chat_id = chat.get("id")
    if chat_id is None or not isinstance(message_id, int):
        return
    sender_id = str(sender.get("id", "")) if isinstance(sender, dict) else ""
    response = commands.execute(text, str(chat_id), sender_id)
    if response:
        await bot.send_message(chat_id, response, reply_to_message_id=message_id)
        return
    settings = commands.store.get_settings(str(chat_id))
    if settings.get("anti_spam"):
        assessment = assess_text(text)
        if assessment.flagged:
            commands.store.record_event(str(chat_id), sender_id, "spam_flagged",
                                        {"reasons": list(assessment.reasons),
                                         "message_id": message_id})
