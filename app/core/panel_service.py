from app.account.client import AccountClient, PanelCallback
from app.groups.manager import GroupManager
from app.groups.panel import PANEL_ACTIONS, build_group_panel


class GroupPanelService:
    """Renders panels as the account; keeps settings and callbacks group-scoped."""

    def __init__(self, account: AccountClient, groups: GroupManager) -> None:
        self.account = account
        self.groups = groups

    async def open_panel(self, group_id: str) -> str:
        group = self.groups.get(group_id)
        if group is None:
            raise KeyError(f"unknown group: {group_id}")
        capabilities = await self.account.get_capabilities()
        if not capabilities.account_panel_ready:
            raise RuntimeError(
                "Account-side panel is not verified: group updates, inline buttons "
                "and callback updates must all pass a live test."
            )
        text, buttons = build_group_panel(group.settings)
        return await self.account.send_panel(group_id, text, buttons)

    async def handle_callback(self, callback: PanelCallback) -> str:
        group = self.groups.get(callback.group_id)
        if group is None:
            await self.account.answer_callback(callback.callback_id, "این گروه ثبت نشده است.")
            return "unknown_group"

        # Initial prototype: only the registered owner may change settings.
        if callback.user_id != group.owner_id:
            await self.account.answer_callback(callback.callback_id, "فقط مالک گروه مجاز است.")
            return "forbidden"

        parts = callback.data.split("|")
        if len(parts) == 3 and parts[0] == "pulse" and parts[1] == "toggle":
            setting = parts[2]
            if setting not in PANEL_ACTIONS:
                await self.account.answer_callback(callback.callback_id, "دکمه نامعتبر است.")
                return "invalid_action"
            group.settings[setting] = not bool(group.settings.get(setting, False))
            await self.account.answer_callback(
                callback.callback_id,
                f"{PANEL_ACTIONS[setting]} {'روشن' if group.settings[setting] else 'خاموش'} شد.",
            )
            return "updated"

        if callback.data == "pulse|close":
            await self.account.answer_callback(callback.callback_id, "پنل بسته شد.")
            return "closed"

        await self.account.answer_callback(callback.callback_id, "درخواست نامعتبر است.")
        return "invalid_action"
