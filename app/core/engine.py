import asyncio
import logging
from dataclasses import dataclass
from app.bot.registration import run_bot
from app.config.settings import Settings

logger = logging.getLogger(__name__)


@dataclass
class Application:
    settings: Settings

    def start(self) -> None:
        if not self.settings.splus_bot_token:
            logger.warning("SPLUS_BOT_TOKEN is not configured; add it to the host environment.")
            return
        logger.info("Starting PULSE-SOROUSH token bot")
        try:
            asyncio.run(run_bot(
                self.settings.splus_bot_token,
                self.settings.splus_api_base_url,
                self.settings.owner_id,
                self.settings.database_url,
            ))
        except KeyboardInterrupt:
            logger.info("PULSE-SOROUSH stopped")
