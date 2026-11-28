"""Channel level numbers for the Klipsch Flexus."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, LEVELS
from .coordinator import FlexusCoordinator
from .entity import FlexusEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: FlexusCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        FlexusLevel(coordinator, entry.entry_id, key, *spec) for key, spec in LEVELS.items()
    )


class FlexusLevel(FlexusEntity, NumberEntity):
    """A channel level in dB steps."""

    _attr_native_step = 1
    _attr_native_unit_of_measurement = "dB"
    _attr_mode = NumberMode.SLIDER
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:speaker"

    def __init__(
        self,
        coordinator: FlexusCoordinator,
        entry_id: str,
        key: str,
        path: str,
        name: str,
        minimum: int,
        maximum: int,
    ) -> None:
        super().__init__(coordinator, entry_id, key)
        self._path = path
        self._attr_name = name
        self._attr_native_min_value = minimum
        self._attr_native_max_value = maximum

    @property
    def native_value(self) -> float | None:
        value = self.value(self._path)
        return value if isinstance(value, int) else None

    async def async_set_native_value(self, value: float) -> None:
        await self.write(self._path, {"type": "i32_", "i32_": int(round(value))})
