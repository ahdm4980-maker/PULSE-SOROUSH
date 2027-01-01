from app.account.permissions import AccountPermissions


def test_management_requires_owner_approval_and_permissions() -> None:
    assert not AccountPermissions(True, True, False).ready_for_management
    assert AccountPermissions(True, True, True).ready_for_management
