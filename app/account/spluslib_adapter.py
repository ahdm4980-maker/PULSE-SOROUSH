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
        # SplusClient.start() validates that a phone number or bot token is
        # supplied, even when a valid local session already exists. Use the
        # underlying engine's connect/auth flow so this worker never starts
        # a new login or requests a verification code.
        engine = self.client._client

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

        logger.info("PULSE personal-account worker connecting with its existing session")
        try:
            await engine.connect()
            if not await engine.is_user_authorized():
                raise RuntimeError(
                    "The saved account session is not authorized. "
                    "No verification code was requested; run the secure login step again."
                )

            me = await engine.get_me()
            account_id = me.get("id", "unknown") if isinstance(me, dict) else getattr(me, "id", "unknown")
            logger.info("PULSE personal account authorized (account id=%s)", account_id)
            await engine.run_until_disconnected()
        finally:
            # Disconnect the underlying engine directly. SplusClient.stop()
            # only disconnects after its own start() method has set _started.
            await engine.disconnect()
