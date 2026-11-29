"""Polling coordinator for the Klipsch Flexus."""

from __future__ import annotations

import asyncio
from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import FlexusApi, FlexusError, unwrap
from .const import (
    DOMAIN,
    HIDDEN_INPUTS,
    LEVELS,
    P_DIALOG,
    P_DIRAC,
    P_DIRAC_FILTERS,
    P_INPUT,
    P_INPUTS,
    P_LED,
    P_MUTE,
    P_NIGHT,
    P_PLAYER_DATA,
    P_POWER,
    P_SOUND_MODE,
    P_VOLUME,
    SCAN_INTERVAL_SECONDS,
)

_LOGGER = logging.getLogger(__name__)

POLLED_PATHS = [
    P_POWER,
    P_VOLUME,
    P_MUTE,
    P_INPUT,
    P_SOUND_MODE,
    P_DIALOG,
    P_NIGHT,
    P_LED,
    P_DIRAC,
    P_PLAYER_DATA,
    *(path for path, *_ in LEVELS.values()),
]


class FlexusCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Fetches all relevant nodes every few seconds."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, api: FlexusApi) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=SCAN_INTERVAL_SECONDS),
        )
        self.api = api
        # value -> label
        self.inputs: dict[str, str] = {}
        # int id -> label
        self.dirac_filters: dict[int, str] = {}
        # level key -> (min, max) for nodes this soundbar can actually change
        self.levels: dict[str, tuple[int, int]] = {}

    async def async_load_lists(self) -> None:
        """Read the input list and Dirac filter list (static, read once)."""
        try:
            for row in await self.api.rows(P_INPUTS):
                value = unwrap(row.get("value"))
                if isinstance(value, str) and value not in HIDDEN_INPUTS:
                    self.inputs[value] = row.get("title", value)
        except FlexusError as err:
            _LOGGER.warning("Could not read input list: %s", err)
        try:
            for row in await self.api.rows(P_DIRAC_FILTERS):
                value = unwrap(row.get("value"))
                if isinstance(value, int):
                    title = str(row.get("title", value)).removeprefix("Filter: ")
                    self.dirac_filters[value] = "Off" if title.lower() == "off" else title
        except FlexusError as err:
            _LOGGER.warning("Could not read Dirac filters: %s", err)
        await self.async_load_levels()

    async def async_load_levels(self) -> None:
        """Find out which channel levels exist and are writable on this soundbar."""
        for key, (path, _name, default_min, default_max) in LEVELS.items():
            try:
                node = await self.api.node(path)
            except FlexusError:
                continue
            if not node or node.get("modifiable") is False or node.get("disabled") is True:
                _LOGGER.debug("Skipping %s (not available on this soundbar)", path)
                continue
            edit = node.get("edit") or {}
            self.levels[key] = (
                int(edit.get("min", default_min)),
                int(edit.get("max", default_max)),
            )

    async def _async_update_data(self) -> dict[str, Any]:
        results = await asyncio.gather(
            *(self.api.get(path) for path in POLLED_PATHS), return_exceptions=True
        )
        data: dict[str, Any] = {}
        errors = 0
        for path, result in zip(POLLED_PATHS, results):
            if isinstance(result, Exception):
                errors += 1
                data[path] = None
            else:
                data[path] = result
        if errors == len(POLLED_PATHS):
            raise UpdateFailed(f"Soundbar at {self.api.host} not reachable")
        return data

    def set_local(self, path: str, value: Any) -> None:
        """Optimistically store a value after a successful write."""
        if self.data is not None:
            self.data[path] = value
            self.async_update_listeners()
