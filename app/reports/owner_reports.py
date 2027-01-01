"""Owner-only private audit reports for successful group actions."""
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo
from typing import Any


@dataclass(frozen=True)
class ReportContext:
    group: dict[str, Any]
    actor: dict[str, Any]
    target: dict[str, Any] | None = None
    detail: str = ""


def _name(person: dict[str, Any]) -> str:
    return str(person.get("name") or person.get("first_name") or "نامشخص")


def _username(person: dict[str, Any]) -> str:
    username = person.get("username")
    return f"@{username.lstrip('@')}" if username else "-----"


def _jalali_date(dt: datetime) -> str:
    # Gregorian-to-Jalali conversion, using the standard 33-year cycle.
    gy, gm, gd = dt.year, dt.month, dt.day
    g_days = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy + 1 if gm > 2 else gy
    days = (355666 + 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100
            + (gy2 + 399) // 400 + gd + g_days[gm - 1])
    jy = -1595 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm, jd = 1 + days // 31, 1 + days % 31
    else:
        jm, jd = 7 + (days - 186) // 30, 1 + (days - 186) % 30
    return f"{jy:04d}/{jm:02d}/{jd:02d}"


def format_owner_report(action_text: str, context: ReportContext,
                        now: datetime | None = None) -> str:
    dt = (now or datetime.now(ZoneInfo("Asia/Tehran"))).astimezone(ZoneInfo("Asia/Tehran"))
    group = context.group
    actor = context.actor
    lines = [action_text]
    if context.target is not None:
        target = context.target
        lines += [
            "━━━ • اطلاعات کاربر • ━━━",
            f"• نام : {_name(target)}",
            f"• ایدی عددی : {target.get('id', 'نامشخص')}",
            f"• یوزرنیم : {_username(target)}",
        ]
    lines += [
        "━━━ • اطلاعات گزارش • ━━━",
        f"• نام گروه : {group.get('title') or 'نامشخص'}",
        f"• آیدی گروه : {group.get('id', 'نامشخص')}",
        f"• لینک گروه : {group.get('link') or 'در دسترس نیست'}",
        f"• دستور دهنده : {_name(actor)}",
        f"• نام کاربری : {_username(actor)}",
        f"• ایدی عددی : {actor.get('id', 'نامشخص')}",
        f"• ساعت : {dt:%H:%M:%S}",
        f"• تاریخ : {_jalali_date(dt)}",
    ]
    if context.detail:
        lines.insert(1, context.detail)
    return "\n".join(lines)


async def send_owner_report(bot, owner_id: str, action_text: str,
                            context: ReportContext) -> bool:
    """Call only after the corresponding moderation/config action succeeded."""
    if not owner_id:
        return False
    await bot.send_message(owner_id, format_owner_report(action_text, context))
    return True
