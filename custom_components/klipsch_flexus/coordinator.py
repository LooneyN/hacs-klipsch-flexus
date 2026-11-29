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
    P_MANUAL_LIP_SYNC,
    SWITCHES,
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
    *(path for path, *_ in SWITCHES.values()),
    P_MANUAL_LIP_SYNC,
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
        self._polls = 0

    async def async_load_lists(self) -> None:
        """Read the input list and Dirac filter list (static, read once)."""
        try:
            for row in await self.api.rows(P_INPUTS):
                value = unwrap(row.get("value"))
                if isinstance(value, str) and value not in HIDDEN_INPUTS:
                    self.inputs[value] = row.get("title", value)
        except FlexusError as err:
            _LOGGER.warning("Could not read input list: %s", err)
        await self.async_load_dirac_filters()
        await self.async_load_levels()

    async def async_load_dirac_filters(self) -> None:
        """(Re)read the Dirac filter list; profiles can be added at any time."""
        try:
            rows = await self.api.rows(P_DIRAC_FILTERS)
        except FlexusError as err:
            _LOGGER.warning("Could not read Dirac filters: %s", err)
            return
        filters: dict[int, str] = {}
        for row in rows:
            value = unwrap(row.get("value"))
            if isinstance(value, int):
                title = str(row.get("title", value)).removeprefix("Filter: ")
                filters[value] = "Off" if title.lower() == "off" else title
        if filters:
            self.dirac_filters = filters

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
        # Re-read the Dirac list every minute, and right away when the active
        # filter is one we don't know yet (new profile created in the app).
        self._polls += 1
        active = data.get(P_DIRAC)
        if self._polls % 12 == 0 or (
            isinstance(active, int) and active not in self.dirac_filters
        ):
            await self.async_load_dirac_filters()
        return data

    def set_local(self, path: str, value: Any) -> None:
        """Optimistically store a value after a successful write."""
        if self.data is not None:
            self.data[path] = value
            self.async_update_listeners()
