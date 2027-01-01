"""Conservative, non-destructive spam signals; never deletes messages."""
from dataclasses import dataclass


@dataclass(frozen=True)
class SpamAssessment:
    flagged: bool
    reasons: tuple[str, ...]


def assess_text(text: str, repeated_count: int = 1) -> SpamAssessment:
    reasons: list[str] = []
    normalized = " ".join(text.lower().split())
    if len(normalized) > 1800:
        reasons.append("متن بسیار طولانی")
    if repeated_count >= 4:
        reasons.append("تکرار زیاد پیام")
    links = normalized.count("http://") + normalized.count("https://") + normalized.count("www.")
    if links >= 3:
        reasons.append("تعداد زیاد لینک")
    if len(normalized) >= 30 and len(set(normalized)) <= 5:
        reasons.append("الگوی تکراری نویسه‌ها")
    return SpamAssessment(bool(reasons), tuple(reasons))
