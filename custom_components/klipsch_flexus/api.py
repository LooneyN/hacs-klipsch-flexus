"""Minimal client for the Klipsch Flexus local HTTP API."""

from __future__ import annotations

import json
from typing import Any

import aiohttp

TIMEOUT = aiohttp.ClientTimeout(total=5)


class FlexusError(Exception):
    """Raised when the soundbar cannot be reached or rejects a request."""


def unwrap(value: Any) -> Any:
    """Turn {"type": "i32_", "i32_": 15} into 15."""
    if isinstance(value, dict) and "type" in value and value["type"] in value:
        return value[value["type"]]
    return value


class FlexusApi:
    """Talks to /api/getData, /api/getRows and /api/setData."""

    def __init__(self, session: aiohttp.ClientSession, host: str) -> None:
        self._session = session
        self.host = host

    async def _get(self, endpoint: str, params: dict[str, str]) -> Any:
        url = f"http://{self.host}/api/{endpoint}"
        try:
            async with self._session.get(url, params=params, timeout=TIMEOUT) as resp:
                if resp.status != 200:
                    raise FlexusError(f"{endpoint} {params.get('path')}: HTTP {resp.status}")
                return await resp.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError) as err:
            raise FlexusError(f"{endpoint} {params.get('path')}: {err}") from err

    async def get(self, path: str) -> Any:
        """Return the unwrapped value of a node."""
        data = await self._get("getData", {"path": path, "roles": "@all"})
        if isinstance(data, dict):
            return unwrap(data.get("value"))
        return None

    async def rows(self, path: str) -> list[dict[str, Any]]:
        """Return the rows of a container node."""
        data = await self._get(
            "getRows", {"path": path, "roles": "@all", "from": "0", "to": "200"}
        )
        return data.get("rows", []) if isinstance(data, dict) else []

    async def set_value(self, path: str, value: dict[str, Any]) -> None:
        """Write a typed value, e.g. {"type": "i32_", "i32_": 20}."""
        await self._get(
            "setData",
            {"path": path, "roles": "value", "value": json.dumps(value, separators=(",", ":"))},
        )

    async def activate(self, path: str, value: dict[str, Any]) -> None:
        """Trigger an action node."""
        await self._get(
            "setData",
            {"path": path, "roles": "activate", "value": json.dumps(value, separators=(",", ":"))},
        )
