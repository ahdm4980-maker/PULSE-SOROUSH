from app.groups.manager import GroupManager
from app.groups.models import Group


def test_groups_are_isolated() -> None:
    manager = GroupManager()
    first = Group(group_id="g1", owner_id="u1", settings={"mode": "strict"})
    second = Group(group_id="g2", owner_id="u2", settings={"mode": "open"})
    manager.add(first)
    manager.add(second)

    assert manager.get("g1").settings["mode"] == "strict"
    assert manager.get("g2").settings["mode"] == "open"
