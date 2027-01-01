from dataclasses import dataclass


@dataclass(frozen=True)
class AccountCapabilities:
    """Capabilities confirmed by a live integration test, not by SDK declarations alone."""

    group_message_updates: bool = False
    inline_buttons: bool = False
    callback_updates: bool = False
    edit_messages: bool = False
    moderation_actions: bool = False

    @property
    def account_panel_ready(self) -> bool:
        return self.group_message_updates and self.inline_buttons and self.callback_updates
