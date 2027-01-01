"""Small SQLite persistence layer for group settings and audit events."""
import json
import sqlite3
from pathlib import Path
from typing import Any


class SQLiteStore:
    def __init__(self, database_url: str = "sqlite:///pulse_soroush.db") -> None:
        if not database_url.startswith("sqlite:///"):
            raise ValueError("Only local SQLite DATABASE_URL is supported in this build")
        self.path = Path(database_url.removeprefix("sqlite:///"))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=15)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS group_settings (
                group_id TEXT PRIMARY KEY, settings_json TEXT NOT NULL DEFAULT '{}',
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
            db.execute("""CREATE TABLE IF NOT EXISTS audit_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT, group_id TEXT NOT NULL,
                actor_id TEXT NOT NULL, event_type TEXT NOT NULL, details_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
            db.execute("CREATE INDEX IF NOT EXISTS idx_audit_group_time ON audit_events(group_id, created_at)")

    def get_settings(self, group_id: str) -> dict[str, Any]:
        with self._connect() as db:
            row = db.execute("SELECT settings_json FROM group_settings WHERE group_id=?", (group_id,)).fetchone()
        return json.loads(row["settings_json"]) if row else {}

    def set_setting(self, group_id: str, key: str, value: Any) -> dict[str, Any]:
        settings = self.get_settings(group_id)
        settings[key] = value
        with self._connect() as db:
            db.execute("""INSERT INTO group_settings(group_id, settings_json, updated_at)
                VALUES(?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(group_id) DO UPDATE SET
                settings_json=excluded.settings_json, updated_at=CURRENT_TIMESTAMP""",
                (group_id, json.dumps(settings, ensure_ascii=False)))
        return settings

    def record_event(self, group_id: str, actor_id: str, event_type: str,
                     details: dict[str, Any] | None = None) -> None:
        with self._connect() as db:
            db.execute("INSERT INTO audit_events(group_id, actor_id, event_type, details_json) VALUES(?,?,?,?)",
                       (group_id, actor_id, event_type, json.dumps(details or {}, ensure_ascii=False)))

    def recent_events(self, group_id: str, limit: int = 10) -> list[dict[str, Any]]:
        safe_limit = max(1, min(int(limit), 100))
        with self._connect() as db:
            rows = db.execute("""SELECT actor_id,event_type,details_json,created_at
                FROM audit_events WHERE group_id=? ORDER BY id DESC LIMIT ?""",
                (group_id, safe_limit)).fetchall()
        return [{"actor_id": r["actor_id"], "event_type": r["event_type"],
                 "details": json.loads(r["details_json"]), "created_at": r["created_at"]} for r in rows]
