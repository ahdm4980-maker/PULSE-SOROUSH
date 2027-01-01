"""SplusLib adapter for the separate PULSE personal-account worker.

This module deliberately refuses to create a login session. Provisioning and
verification-code entry are a separate, owner-controlled step.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from spluslib import SplusClient

from app.bot.command_service import CommandService

logger = logging.getLogger(__name__)


class SplusLibAccountAdapter:
    def __init__(
        self,
        session_name: str,
        commands: CommandService,
        *,
        owner_id: str,
    ) -> None:
        self.session_name = str(Path(session_name).expanduser().resolve())
        self.commands = commands
        self.owner_id = str(owner_id).strip()
        self.client: SplusClient | None = None

    @property
    def session_file(self) -> Path:
        return Path(self.session_name + ".session")

    def has_session(self) -> bool:
        return self.session_file.is_file()

    async def run(self) -> None:
        if not self.owner_id:
            raise RuntimeError("OWNER_ID must be configured before starting the account worker")
        if not self.has_session():
            raise RuntimeError(
                "Account session is not provisioned. Complete the separate secure "
                "account-login step before starting this worker."
            )

        self.client = SplusClient(self.session_name)

        @self.client.on_message(incoming=True)
        async def on_group_message(message: Any) -> None:
            # Only process ordinary group messages and commands sent by the owner.
            if not getattr(message, "is_group", False):
                return
            if str(getattr(message, "sender_id", "")) != self.owner_id:
                return
            text = getattr(message, "raw_text", None) or getattr(message, "text", "")
            if not isinstance(text, str) or not text.strip():
                return
            chat_id = getattr(message, "chat_id", None)
            if chat_id is None:
                return
            response = self.commands.execute(text, str(chat_id), self.owner_id)
            if response:
                await message.reply(response)

        logger.info("PULSE personal-account worker starting with an existing session")
        await self.client.start()
        me = await self.client.get_me()
        logger.info("PULSE personal account authorized (account id=%s)", me.get("id", "unknown"))
        await self.client.run_until_disconnected()
