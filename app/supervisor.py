"""Run PULSE BOT and PULSE ACCOUNT as separate supervised processes."""
from __future__ import annotations

import logging
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

from app.config.settings import Settings

logger = logging.getLogger(__name__)
STOP = False
RESTART_DELAY_SECONDS = 10


def _request_stop(_signum: int, _frame: object) -> None:
    global STOP
    STOP = True


def _session_file() -> Path:
    session_dir = Path(
        os.getenv("ACCOUNT_SESSION_DIR", "./private_sessions")
    ).expanduser()
    session_name = os.getenv("ACCOUNT_SESSION_NAME", "pulse_personal")
    return Path(str(session_dir / session_name) + ".session")


def _start(name: str, module: str) -> subprocess.Popen:
    logger.info("Starting %s process", name)
    return subprocess.Popen([sys.executable, "-m", module], env=os.environ.copy())


def _stop_processes(processes: dict[str, subprocess.Popen]) -> None:
    for name, process in processes.items():
        if process.poll() is None:
            logger.info("Stopping %s process", name)
            process.terminate()
    deadline = time.monotonic() + 10
    for process in processes.values():
        if process.poll() is None:
            remaining = max(0.1, deadline - time.monotonic())
            try:
                process.wait(timeout=remaining)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def main() -> None:
    global STOP
    settings = Settings.from_env()
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    if not settings.splus_bot_token and not settings.owner_id:
        raise RuntimeError("Configure SPLUS_BOT_TOKEN and OWNER_ID before startup")

    signal.signal(signal.SIGTERM, _request_stop)
    signal.signal(signal.SIGINT, _request_stop)

    processes: dict[str, subprocess.Popen] = {}
    retry_at: dict[str, float] = {"bot": 0.0, "account": 0.0}
    warned_missing_session = False

    try:
        while not STOP:
            now = time.monotonic()

            if settings.splus_bot_token:
                bot = processes.get("bot")
                if bot is not None and bot.poll() is not None:
                    logger.error("PULSE BOT exited with code %s", bot.returncode)
                    processes.pop("bot", None)
                    retry_at["bot"] = now + RESTART_DELAY_SECONDS
                if "bot" not in processes and now >= retry_at["bot"] and not STOP:
                    processes["bot"] = _start("PULSE BOT", "app.bot.worker")

            session_file = _session_file()
            if settings.owner_id and session_file.is_file():
                warned_missing_session = False
                account = processes.get("account")
                if account is not None and account.poll() is not None:
                    logger.error("PULSE ACCOUNT exited with code %s", account.returncode)
                    processes.pop("account", None)
                    retry_at["account"] = now + RESTART_DELAY_SECONDS
                if "account" not in processes and now >= retry_at["account"] and not STOP:
                    processes["account"] = _start("PULSE ACCOUNT", "app.account.runner")
            elif not session_file.is_file() and not warned_missing_session:
                logger.warning(
                    "PULSE ACCOUNT is waiting for its private session file: %s",
                    session_file,
                )
                warned_missing_session = True

            time.sleep(1)
    finally:
        _stop_processes(processes)
        logger.info("PULSE supervisor stopped")


if __name__ == "__main__":
    main()
