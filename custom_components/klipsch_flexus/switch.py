"""Switches for the Klipsch Flexus (settings from the Klipsch app)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, SWITCHES
from .coordinator import FlexusCoordinator
from .entity import FlexusEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: FlexusCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        FlexusSwitch(coordinator, entry.entry_id, key, path, name, icon)
        for key, (path, name, icon) in SWITCHES.items()
    )


class FlexusSwitch(FlexusEntity, SwitchEntity):
    """A boolean soundbar setting."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self, coordinator: FlexusCoordinator, entry_id: str, key: str, path: str, name: str, icon: str
    ) -> None:
        super().__init__(coordinator, entry_id, key)
        self._path = path
        self._attr_name = name
        self._attr_icon = icon

    @property
    def is_on(self) -> bool | None:
        value = self._node(self._path)
        return value if isinstance(value, bool) else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.write(self._path, {"type": "bool_", "bool_": True})

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.write(self._path, {"type": "bool_", "bool_": False})
