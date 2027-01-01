from dataclasses import dataclass
from typing import Protocol, Sequence

from app.account.capabilities import AccountCapabilities


@dataclass(frozen=True)
class PanelButton:
    text: str
    callback_data: str


@dataclass(frozen=True)
class PanelCallback:
    callback_id: str
    group_id: str
    user_id: str
    data: str


class AccountClient(Protocol):
    """Platform-neutral contract for the connected Soroush Plus user account.

    A concrete adapter must be added only after its methods are verified against
    the installed SDK and a test group. Login and session handling stay separate.
    """

    async def get_capabilities(self) -> AccountCapabilities: ...

    async def send_panel(
        self, group_id: str, text: str, buttons: Sequence[Sequence[PanelButton]]
    ) -> str: ...

    async def edit_panel(
        self, group_id: str, message_id: str, text: str,
        buttons: Sequence[Sequence[PanelButton]]
    ) -> None: ...

    async def answer_callback(self, callback_id: str, text: str) -> None: ...
