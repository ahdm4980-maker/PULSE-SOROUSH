"""Transparent manager-activity indicators; never label or demote automatically."""
from collections import Counter
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class ManagerRisk:
    actor_id: str
    action_count: int
    threshold: int
    flagged_for_review: bool


def review_action_volume(events: Iterable[dict], threshold: int = 10) -> list[ManagerRisk]:
    counts: Counter[str] = Counter()
    for event in events:
        if event.get("event_type") in {"ban", "kick", "mute", "restrict"}:
            counts[str(event.get("actor_id", "unknown"))] += 1
    limit = max(1, threshold)
    return [ManagerRisk(actor, count, limit, count > limit)
            for actor, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))]
