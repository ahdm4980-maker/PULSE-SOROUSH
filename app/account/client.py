from typing import Protocol


class AccountClient(Protocol):
    """رابط انتزاعی؛ هیچ endpoint یا روش ورود فرضی در این فایل وجود ندارد."""

    def is_connected(self) -> bool: ...
