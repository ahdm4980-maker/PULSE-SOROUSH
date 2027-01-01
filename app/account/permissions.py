from dataclasses import dataclass


@dataclass(frozen=True)
class AccountPermissions:
    can_read_groups: bool = False
    can_manage_groups: bool = False
    owner_approved: bool = False

    @property
    def ready_for_management(self) -> bool:
        return self.owner_approved and self.can_read_groups and self.can_manage_groups
