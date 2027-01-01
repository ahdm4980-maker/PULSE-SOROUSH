from typing import Protocol
from app.groups.models import Group


class GroupRepository(Protocol):
    def get(self, group_id: str) -> Group | None: ...
    def save(self, group: Group) -> None: ...
