from app.account.client import PanelButton


PANEL_ACTIONS = {
    "anti_spam": "ضداسپم",
    "link_filter": "فیلتر لینک",
    "media_lock": "قفل رسانه",
}


def build_group_panel(settings: dict[str, object]) -> tuple[str, list[list[PanelButton]]]:
    rows: list[list[PanelButton]] = []
    for key, title in PANEL_ACTIONS.items():
        enabled = bool(settings.get(key, False))
        state = "روشن" if enabled else "خاموش"
        rows.append([PanelButton(f"{title}: {state}", f"pulse|toggle|{key}")])
    rows.append([PanelButton("بستن پنل", "pulse|close")])
    return "پنل مدیریت گروه PULSE", rows
