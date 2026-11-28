"""Selects for the Klipsch Flexus (dialog, night, LED, Dirac)."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DIALOG_MODES, DOMAIN, LED_MODES, NIGHT_MODES, P_DIALOG, P_DIRAC, P_LED, P_NIGHT
from .coordinator import FlexusCoordinator
from .entity import FlexusEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: FlexusCoordinator = hass.data[DOMAIN][entry.entry_id]
    eid = entry.entry_id
    entities: list[SelectEntity] = [
        FlexusEnumSelect(coordinator, eid, "dialog_mode", "Dialog mode", P_DIALOG, "cinemaDialogMode", DIALOG_MODES, "mdi:account-voice"),
        FlexusEnumSelect(coordinator, eid, "night_mode", "Night mode", P_NIGHT, "cinemaNightMode", NIGHT_MODES, "mdi:weather-night"),
        FlexusEnumSelect(coordinator, eid, "led_brightness", "LED brightness", P_LED, "cinemaLEDMode", LED_MODES, "mdi:led-on", EntityCategory.CONFIG),
    ]
    if coordinator.dirac_filters:
        entities.append(FlexusDiracSelect(coordinator, eid))
    async_add_entities(entities)


class FlexusEnumSelect(FlexusEntity, SelectEntity):
    """A select backed by a string enum node."""

    def __init__(
        self,
        coordinator: FlexusCoordinator,
        entry_id: str,
        key: str,
        name: str,
        path: str,
        value_type: str,
        options: dict[str, str],
        icon: str,
        category: EntityCategory | None = None,
    ) -> None:
        super().__init__(coordinator, entry_id, key)
        self._attr_name = name
        self._attr_icon = icon
        self._attr_entity_category = category
        self._path = path
        self._type = value_type
        self._map = dict(options)

    @property
    def options(self) -> list[str]:
        current = self.value(self._path)
        if isinstance(current, str) and current not in self._map:
            # Unknown value reported by the bar: show it instead of hiding it
            self._map[current] = current
        return list(self._map.values())

    @property
    def current_option(self) -> str | None:
        current = self.value(self._path)
        return self._map.get(current, current) if current is not None else None

    async def async_select_option(self, option: str) -> None:
        value = next(v for v, label in self._map.items() if label == option)
        await self.write(self._path, {"type": self._type, self._type: value})


class FlexusDiracSelect(FlexusEntity, SelectEntity):
    """Active Dirac Live filter."""

    _attr_name = "Dirac profile"
    _attr_icon = "mdi:tune-vertical"

    def __init__(self, coordinator: FlexusCoordinator, entry_id: str) -> None:
        super().__init__(coordinator, entry_id, "dirac_profile")

    @property
    def options(self) -> list[str]:
        return list(self.coordinator.dirac_filters.values())

    @property
    def current_option(self) -> str | None:
        current = self.value(P_DIRAC)
        return self.coordinator.dirac_filters.get(current) if isinstance(current, int) else None

    async def async_select_option(self, option: str) -> None:
        value = next(v for v, label in self.coordinator.dirac_filters.items() if label == option)
        await self.write(P_DIRAC, {"type": "i32_", "i32_": value})
