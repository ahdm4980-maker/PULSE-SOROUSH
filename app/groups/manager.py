from app.groups.models import Group


class GroupManager:
    def __init__(self) -> None:
        self._groups: dict[str, Group] = {}

    def add(self, group: Group) -> None:
        if group.group_id in self._groups:
            raise ValueError("group already exists")
        self._groups[group.group_id] = group

    def get(self, group_id: str) -> Group | None:
        return self._groups.get(group_id)
