from dataclasses import dataclass

from app.account.capabilities import AccountCapabilities


@dataclass(frozen=True)
class AdapterStatus:
    adapter_name: str
    connected: bool
    capabilities: AccountCapabilities
    note: str

    @property
    def panel_ready(self) -> bool:
        return self.connected and self.capabilities.account_panel_ready


def unverified_spluspy_status() -> AdapterStatus:
    """Safe default until a real account integration test has been completed."""
    return AdapterStatus(
        adapter_name="spluspy (candidate; not connected)",
        connected=False,
        capabilities=AccountCapabilities(),
        note=(
            "SDK documentation describes account-side buttons and group methods, "
            "but callback delivery and server-side support have not been verified."
        ),
    )
