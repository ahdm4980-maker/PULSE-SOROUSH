"""Owner-run, terminal-only first-time Soroush Plus session provisioning.

Run locally with: python -m app.account.login
Phone, login code and optional 2FA password are entered interactively and are
never written to logs or source files.
"""
from __future__ import annotations

import asyncio
import getpass
import logging
import os
from pathlib import Path

from spluslib import SplusClient

from app.config.settings import Settings

logger = logging.getLogger("pulse.account.login")


def _private_directory(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    try:
        path.chmod(0o700)
    except OSError:
        logger.warning("Could not set private directory permissions on this OS")


async def provision() -> None:
    settings = Settings.from_env()
    if not settings.owner_id:
        raise RuntimeError("Set OWNER_ID in your local .env before provisioning.")

    session_dir = Path(os.getenv("ACCOUNT_SESSION_DIR", "./private_sessions")).expanduser().resolve()
    _private_directory(session_dir)
    session_name = os.getenv("ACCOUNT_SESSION_NAME", "pulse_personal").strip()
    if not session_name or Path(session_name).name != session_name:
        raise ValueError("ACCOUNT_SESSION_NAME must be a simple filename, not a path.")

    session_base = session_dir / session_name
    session_file = Path(str(session_base) + ".session")
    if session_file.exists():
        raise RuntimeError(
            f"Session already exists at {session_file}. Refusing to overwrite it. "
            "Use the existing session or intentionally archive it yourself first."
        )

    print("PULSE • Secure account session setup")
    print("ورود فقط در همین ترمینال انجام می‌شود؛ کد را برای هیچ‌کس ارسال نکن.")
    phone = input("شماره حساب با پیش‌شماره کشور: ").strip()
    if not phone:
        raise ValueError("Phone number is required.")

    twofa = getpass.getpass("رمز دومرحله‌ای (اگر فعال نیست خالی بگذار): ")
    client = SplusClient(str(session_base))

    def read_code() -> str:
        return getpass.getpass("کد ورود دریافتی: ").strip()

    try:
        authorized = await client.start(
            phone=phone,
            password=twofa or None,
            code_callback=read_code,
        )
        if not authorized:
            raise RuntimeError("Soroush Plus did not confirm account authorization.")
        me = await client.get_me()
        # Tighten file permissions immediately after successful authorization.
        if session_file.exists():
            try:
                session_file.chmod(0o600)
            except OSError:
                logger.warning("Could not set session file permissions on this OS")
        print("ورود تأیید شد.")
        print(f"شناسه حساب: {me.get('id', 'نامشخص')}")
        print(f"نام حساب: {me.get('first_name', '')}")
        print(f"فایل Session: {session_file}")
        print("این فایل را ارسال یا در GitHub بارگذاری نکن؛ فقط روی فضای خصوصی نگه دار.")
    finally:
        try:
            await client.stop()
        except Exception:
            logger.exception("Could not close the account client cleanly")


def main() -> None:
    logging.basicConfig(
        level=logging.WARNING,
        format="%(levelname)s: %(message)s",
    )
    asyncio.run(provision())


if __name__ == "__main__":
    main()
