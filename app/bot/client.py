"""Minimal async Soroush Plus token Bot API client."""
from typing import Any
import asyncio
import aiohttp


class SoroushBotAPIError(RuntimeError):
    pass


class SoroushBotClient:
    def __init__(self, token: str, base_url: str = "https://api.splus.ir/bot"):
        if not token:
            raise ValueError("SPLUS_BOT_TOKEN is empty")
        self._token = token
        self._base_url = base_url.rstrip("/")
        self._session: aiohttp.ClientSession | None = None

    async def __aenter__(self):
        self._session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=40))
        return self

    async def __aexit__(self, exc_type, exc, tb):
        if self._session and not self._session.closed:
            await self._session.close()

    async def _request(self, method: str, payload: dict[str, Any] | None = None):
        if self._session is None:
            raise RuntimeError("Client must be used inside async with")
        try:
            async with self._session.post(
                f"{self._base_url}{self._token}/{method}", json=payload or {}
            ) as response:
                try:
                    data = await response.json(content_type=None)
                except (ValueError, aiohttp.ContentTypeError) as exc:
                    raise SoroushBotAPIError(
                        f"{method}: non-JSON response (HTTP {response.status})"
                    ) from exc
                if not isinstance(data, dict) or not data.get("ok"):
                    code = data.get("error_code", response.status) if isinstance(data, dict) else response.status
                    description = data.get("description", "Unknown API error") if isinstance(data, dict) else "Invalid API response"
                    raise SoroushBotAPIError(f"{method}: API error {code}: {description}")
                return data.get("result")
        except asyncio.TimeoutError as exc:
            raise SoroushBotAPIError(f"{method}: request timed out") from exc
        except aiohttp.ClientError as exc:
            raise SoroushBotAPIError(f"{method}: network error ({type(exc).__name__})") from exc

    async def get_me(self) -> dict[str, Any]:
        result = await self._request("getMe")
        if not isinstance(result, dict):
            raise SoroushBotAPIError("getMe: unexpected result format")
        return result

    async def get_updates(self, offset: int, timeout: int = 25) -> list[dict[str, Any]]:
        result = await self._request("getUpdates", {"offset": offset, "limit": 100, "timeout": timeout})
        if result is None:
            return []
        if not isinstance(result, list):
            raise SoroushBotAPIError("getUpdates: unexpected result format")
        return result

    async def send_message(
        self,
        chat_id: str | int,
        text: str,
        reply_to_message_id: int | None = None,
    ):
        payload: dict[str, Any] = {"chat_id": chat_id, "text": text}
        if reply_to_message_id is not None:
            payload["reply_to_message_id"] = reply_to_message_id
        return await self._request("sendMessage", payload)
