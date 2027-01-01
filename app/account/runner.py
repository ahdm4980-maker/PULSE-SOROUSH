"""Standalone entry point for the PULSE personal-account worker."""
from __future__ import annotations

import asyncio
import logging
import os
from pathlib import Path

from app.account.spluslib_adapter import SplusLibAccountAdapter
from app.config.settings import Settings
from app.database.sqlite_store import SQLiteStore
from app.bot.command_service import CommandService


def main() -> None:
    logging.basicConfig(
        level=getattr(logging, os.getenv("LOG_LEVEL", "INFO").upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    settings = Settings.from_env()
    session_dir = Path(os.getenv("ACCOUNT_SESSION_DIR", "./private_sessions")).expanduser()
    session_dir.mkdir(parents=True, exist_ok=True)
    # Restrict directory permissions where the host OS supports POSIX modes.
    try:
        session_dir.chmod(0o700)
    except OSError:
        logging.getLogger(__name__).warning("Could not restrict session directory permissions")

    session_name = session_dir / os.getenv("ACCOUNT_SESSION_NAME", "pulse_personal")
    store = SQLiteStore(settings.database_url)
    commands = CommandService(store, settings.owner_id)
    adapter = SplusLibAccountAdapter(
        str(session_name),
        commands,
        owner_id=settings.owner_id,
    )
    asyncio.run(adapter.run())


if __name__ == "__main__":
    main()
