"""Process entry point for the PULSE token bot."""
import asyncio
import logging

from app.bot.registration import run_bot
from app.config.settings import Settings


def main() -> None:
    settings = Settings.from_env()
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    if not settings.splus_bot_token:
        raise RuntimeError("SPLUS_BOT_TOKEN must be configured")
    asyncio.run(
        run_bot(
            settings.splus_bot_token,
            settings.splus_api_base_url,
            settings.owner_id,
            settings.database_url,
        )
    )


if __name__ == "__main__":
    main()
