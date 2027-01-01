import asyncio

from app.account.capabilities import AccountCapabilities
from app.account.client import PanelCallback
from app.core.panel_service import GroupPanelService
from app.groups.manager import GroupManager
from app.groups.models import Group


class FakeAccount:
    def __init__(self, capabilities=None):
        self.capabilities = capabilities or AccountCapabilities(
            group_message_updates=True,
            inline_buttons=True,
            callback_updates=True,
        )
        self.answered = []
        self.sent = []

    async def get_capabilities(self):
        return self.capabilities

    async def send_panel(self, group_id, text, buttons):
        self.sent.append((group_id, text, buttons))
        return "message-1"

    async def edit_panel(self, group_id, message_id, text, buttons):
        return None

    async def answer_callback(self, callback_id, text):
        self.answered.append((callback_id, text))


def test_account_sends_panel_for_target_group():
    async def run():
        groups = GroupManager()
        groups.add(Group("g1", "owner-1"))
        account = FakeAccount()
        service = GroupPanelService(account, groups)
        message_id = await service.open_panel("g1")
        assert message_id == "message-1"
        assert account.sent[0][0] == "g1"
        assert len(account.sent[0][2]) == 4
    asyncio.run(run())


def test_callback_changes_only_its_group_setting():
    async def run():
        groups = GroupManager()
        first = Group("g1", "owner-1")
        second = Group("g2", "owner-2")
        groups.add(first)
        groups.add(second)
        service = GroupPanelService(FakeAccount(), groups)
        result = await service.handle_callback(
            PanelCallback("cb-1", "g1", "owner-1", "pulse|toggle|anti_spam")
        )
        assert result == "updated"
        assert first.settings["anti_spam"] is True
        assert "anti_spam" not in second.settings
    asyncio.run(run())


def test_non_owner_cannot_change_group_settings():
    async def run():
        groups = GroupManager()
        group = Group("g1", "owner-1")
        groups.add(group)
        account = FakeAccount()
        service = GroupPanelService(account, groups)
        result = await service.handle_callback(
            PanelCallback("cb-2", "g1", "member-1", "pulse|toggle|anti_spam")
        )
        assert result == "forbidden"
        assert "anti_spam" not in group.settings
    asyncio.run(run())


def test_panel_refuses_unverified_account_capabilities():
    async def run():
        groups = GroupManager()
        groups.add(Group("g1", "owner-1"))
        account = FakeAccount(AccountCapabilities(group_message_updates=True))
        service = GroupPanelService(account, groups)
        try:
            await service.open_panel("g1")
        except RuntimeError:
            return
        raise AssertionError("expected an unverified capability check to fail")
    asyncio.run(run())
