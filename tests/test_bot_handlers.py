import asyncio
from app.bot.handlers import handle_update
from app.bot.command_service import CommandService
from app.database.sqlite_store import SQLiteStore


class FakeBot:
    def __init__(self):
        self.sent = []

    async def send_message(self, chat_id, text, reply_to_message_id=None):
        self.sent.append((chat_id, text, reply_to_message_id))


def make_service(tmp_path):
    return CommandService(SQLiteStore(f"sqlite:///{tmp_path / 'test.db'}"), "owner-1")


def test_persian_start_replies_to_original_message(tmp_path):
    async def run():
        bot = FakeBot()
        await handle_update(bot, {"message": {
            "text": "/شروع", "message_id": 17, "chat": {"id": "chat-1"},
            "from": {"id": "owner-1"}
        }}, make_service(tmp_path))
        assert len(bot.sent) == 1
        assert bot.sent[0][0] == "chat-1"
        assert bot.sent[0][2] == 17
        assert "PULSE" in bot.sent[0][1]
    asyncio.run(run())


def test_persian_ping_with_bot_suffix(tmp_path):
    async def run():
        bot = FakeBot()
        await handle_update(bot, {"message": {
            "text": "/پینگ@pulse_bot", "message_id": 8, "chat": {"id": 42},
            "from": {"id": "member"}
        }}, make_service(tmp_path))
        assert bot.sent[0][0] == 42
        assert bot.sent[0][2] == 8
        assert "آنلاین" in bot.sent[0][1]
    asyncio.run(run())


def test_help_is_persian_and_replies(tmp_path):
    async def run():
        bot = FakeBot()
        await handle_update(bot, {"message": {
            "text": "/راهنما", "message_id": 9, "chat": {"id": 42},
            "from": {"id": "member"}
        }}, make_service(tmp_path))
        assert bot.sent[0][2] == 9
        assert "/شروع" in bot.sent[0][1]
        assert "ضداسپم" in bot.sent[0][1]
    asyncio.run(run())


def test_owner_can_change_group_setting_and_setting_persists(tmp_path):
    service = make_service(tmp_path)
    response = service.execute("/ضداسپم روشن", "group-a", "owner-1")
    assert "فعال" in response
    assert service.store.get_settings("group-a")["anti_spam"] is True
    assert service.store.get_settings("group-b") == {}


def test_non_owner_cannot_change_group_setting(tmp_path):
    service = make_service(tmp_path)
    response = service.execute("/ضداسپم روشن", "group-a", "member-2")
    assert "فقط مالک" in response
    assert service.store.get_settings("group-a") == {}


def test_unknown_and_non_text_updates_are_ignored(tmp_path):
    async def run():
        bot = FakeBot()
        service = make_service(tmp_path)
        await handle_update(bot, {"message": {"photo": [], "chat": {"id": 1}}}, service)
        await handle_update(bot, {"message": {
            "text": "/unknown", "message_id": 1, "chat": {"id": 1}
        }}, service)
        await handle_update(bot, {"callback_query": {"id": "cb"}}, service)
        assert bot.sent == []
    asyncio.run(run())
