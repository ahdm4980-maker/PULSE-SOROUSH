from app.groups.models import Group


def is_owner(group: Group, user_id: str) -> bool:
    return group.owner_id == user_id
