from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Event:
    name: str
    group_id: str
    payload: dict[str, Any]
