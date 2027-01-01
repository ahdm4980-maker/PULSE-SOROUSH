import asyncio
from app.bot.handlers import handle_update

class FakeBot:
    def __init__(self):
        self.sent = []
    async def send_message(self, chat_id, text):
        self.sent.append((chat_id, text))

def test_start_command_replies_in_same_chat():
    async def run():
        bot = FakeBot()
        await handle_update(bot, {"message": {"text": "/start", "chat": {"id": "chat-1"}}})
        assert len(bot.sent) == 1
        assert bot.sent[0][0] == "chat-1"
        assert "PULSE-SOROUSH" in bot.sent[0][1]
    asyncio.run(run())

def test_ping_command_with_bot_suffix():
    async def run():
        bot = FakeBot()
        await handle_update(bot, {"message": {"text": "/ping@pulse_bot", "chat": {"id": 42}}})
        assert bot.sent == [(42, "🏓 ربات فعاله.")]
    asyncio.run(run())

def test_ignores_non_text_updates():
    async def run():
        bot = FakeBot()
        await handle_update(bot, {"message": {"photo": [], "chat": {"id": 1}}})
        await handle_update(bot, {"callback_query": {"id": "cb"}})
        assert bot.sent == []
    asyncio.run(run())
