import asyncio
from app.bot.handlers import handle_update


class FakeBot:
    def __init__(self):
        self.sent = []

    async def send_message(self, chat_id, text, reply_to_message_id=None):
        self.sent.append((chat_id, text, reply_to_message_id))


def test_persian_start_replies_to_original_message():
    async def run():
        bot = FakeBot()
        await handle_update(bot, {"message": {
            "text": "/شروع", "message_id": 17, "chat": {"id": "chat-1"}
        }})
        assert len(bot.sent) == 1
        assert bot.sent[0][0] == "chat-1"
        assert bot.sent[0][2] == 17
        assert "PULSE-SOROUSH" in bot.sent[0][1]
    asyncio.run(run())


def test_persian_ping_with_bot_suffix():
    async def run():
        bot = FakeBot()
        await handle_update(bot, {"message": {
            "text": "/پینگ@pulse_bot", "message_id": 8, "chat": {"id": 42}
        }})
        assert bot.sent == [(42, "🏓 ربات فعاله.", 8)]
    asyncio.run(run())


def test_help_is_persian_and_replies():
    async def run():
        bot = FakeBot()
        await handle_update(bot, {"message": {
            "text": "/راهنما", "message_id": 9, "chat": {"id": 42}
        }})
        assert bot.sent[0][2] == 9
        assert "/شروع" in bot.sent[0][1]
        assert "/ping" not in bot.sent[0][1]
    asyncio.run(run())


def test_ignores_non_text_and_unknown_commands():
    async def run():
        bot = FakeBot()
        await handle_update(bot, {"message": {"photo": [], "chat": {"id": 1}}})
        await handle_update(bot, {"message": {
            "text": "/start", "message_id": 1, "chat": {"id": 1}
        }})
        await handle_update(bot, {"callback_query": {"id": "cb"}})
        assert bot.sent == []
    asyncio.run(run())
