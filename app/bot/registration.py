import asyncio
import logging
from app.bot.client import SoroushBotClient, SoroushBotAPIError
from app.bot.handlers import handle_update
from app.bot.command_service import CommandService
from app.database.sqlite_store import SQLiteStore

logger = logging.getLogger(__name__)


async def run_bot(token: str, base_url: str, owner_id: str,
                  database_url: str) -> None:
    offset = 0
    store = SQLiteStore(database_url)
    commands = CommandService(store, owner_id)
    async with SoroushBotClient(token, base_url) as bot:
        me = await bot.get_me()
        logger.info("Soroush Plus bot authenticated (username=%s)",
                    me.get("username", "unknown"))
        while True:
            try:
                updates = await bot.get_updates(offset)
                for update in updates:
                    if not isinstance(update, dict):
                        continue
                    update_id = update.get("update_id")
                    if isinstance(update_id, int):
                        offset = max(offset, update_id + 1)
                    try:
                        await handle_update(bot, update, commands)
                    except SoroushBotAPIError:
                        logger.exception("Could not process an update")
                    except Exception:
                        logger.exception("Unexpected update handler error")
            except SoroushBotAPIError:
                logger.exception("Bot API polling failed; retrying shortly")
                await asyncio.sleep(5)
