from dataclasses import dataclass, field


@dataclass
class Group:
    group_id: str
    owner_id: str
    settings: dict[str, object] = field(default_factory=dict)
    enabled_modules: set[str] = field(default_factory=set)
