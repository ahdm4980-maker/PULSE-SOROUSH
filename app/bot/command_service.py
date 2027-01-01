"""Owner-authorized group settings commands and safe status reporting."""
from app.bot.command_catalog import render_help
from app.database.sqlite_store import SQLiteStore

SETTING_ALIASES = {
    "ضداسپم": "anti_spam",
    "فیلترلینک": "link_filter",
    "قفل": "media_lock",
    "قفل‌رسانه": "media_lock",
}


class CommandService:
    def __init__(self, store: SQLiteStore, owner_id: str) -> None:
        self.store = store
        self.owner_id = str(owner_id).strip()

    def execute(self, command_text: str, group_id: str, actor_id: str) -> str | None:
        parts = command_text.strip().split()
        if not parts:
            return None
        command = parts[0].lstrip("/").split("@", 1)[0]
        args = parts[1:]
        if command == "قفل" and len(args) == 2 and args[0] == "رسانه":
            command, args = "قفل‌رسانه", args[1:]
        if command in {"راهنما", "help"}:
            return render_help()
        if command in {"شروع", "start"}:
            return "╭─ ✦ 𝐏𝐔𝐋𝐒𝐄 • 𝐒𝐎𝐑𝐎𝐔𝐒𝐇 ✦\n│ ربات متصل است.\n╰─ برای فرمان‌ها /راهنما را بفرست."
        if command in {"پینگ", "ping"}:
            return "🏓 𝐏𝐔𝐋𝐒𝐄 آنلاین است."
        if command in {"پنل", "وضعیت"}:
            return self._status(group_id)
        if command == "گزارش":
            if str(actor_id) != self.owner_id or not self.owner_id:
                return "⛔ مشاهدهٔ گزارش‌ها فقط برای مالک مجاز است."
            events = self.store.recent_events(group_id, 8)
            if not events:
                return "هنوز گزارشی برای این گروه ثبت نشده است."
            return "╭─ ✦ گزارش رویدادها ✦\n" + "\n".join(
                f"│ {e['created_at']} • {e['event_type']} • {e['actor_id']}" for e in events
            ) + "\n╰────────────"
        if command == "ضدخیانت":
            return ("🛡️ پایش ضدخیانت در حالت ثبت و بررسی است؛ "
                    "تا زمان اتصال منبع معتبر اقدامات مدیران، هیچ مدیری خودکار متهم یا عزل نمی‌شود.")
        if command in SETTING_ALIASES and len(args) == 1:
            if str(actor_id) != self.owner_id or not self.owner_id:
                return "⛔ فقط مالک ثبت‌شده اجازهٔ تغییر تنظیمات را دارد."
            state = args[0]
            if state not in {"روشن", "خاموش"}:
                return "مقدار معتبر: روشن یا خاموش"
            key = SETTING_ALIASES[command]
            self.store.set_setting(group_id, key, state == "روشن")
            self.store.record_event(group_id, str(actor_id), "setting_changed",
                                    {"setting": key, "enabled": state == "روشن"})
            return f"✅ {key} با موفقیت {'فعال' if state == 'روشن' else 'غیرفعال'} شد."
        return None

    def _status(self, group_id: str) -> str:
        settings = self.store.get_settings(group_id)
        labels = {"anti_spam": "ضداسپم", "link_filter": "فیلتر لینک", "media_lock": "قفل رسانه"}
        lines = ["╭━━ ✦ 𝐏𝐔𝐋𝐒𝐄 • پنل گروه ✦ ━━╮"]
        lines.extend(f"│ {label}: {'🟢 روشن' if settings.get(key) else '⚪ خاموش'}"
                     for key, label in labels.items())
        lines.extend(["├────────────────", "│ نسخه: ماژولار", "╰━━━━━━━━━━━━━━━━"])
        return "\n".join(lines)
