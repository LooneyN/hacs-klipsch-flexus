"""Channel level numbers for the Klipsch Flexus."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, LEVELS, P_VOLUME, VOLUME_MAX
from .coordinator import FlexusCoordinator
from .entity import FlexusEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: FlexusCoordinator = hass.data[DOMAIN][entry.entry_id]
    entities: list[NumberEntity] = [FlexusVolume(coordinator, entry.entry_id)]
    for key, (minimum, maximum) in coordinator.levels.items():
        path, name, _min, _max = LEVELS[key]
        entities.append(
            FlexusLevel(coordinator, entry.entry_id, key, path, name, minimum, maximum)
        )
    async_add_entities(entities)


class FlexusVolume(FlexusEntity, NumberEntity):
    """Volume on the soundbar's own 0-50 scale (same number as the app/display)."""

    _attr_name = "Volume"
    _attr_icon = "mdi:volume-high"
    _attr_native_min_value = 0
    _attr_native_max_value = VOLUME_MAX
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator: FlexusCoordinator, entry_id: str) -> None:
        super().__init__(coordinator, entry_id, "volume")

    @property
    def native_value(self) -> float | None:
        value = self._node(P_VOLUME)
        return value if isinstance(value, int) else None

    async def async_set_native_value(self, value: float) -> None:
        level = max(0, min(VOLUME_MAX, int(round(value))))
        await self.write(P_VOLUME, {"type": "i32_", "i32_": level})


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
        value = self._node(self._path)
        return value if isinstance(value, int) else None

    async def async_set_native_value(self, value: float) -> None:
        await self.write(self._path, {"type": "i32_", "i32_": int(round(value))})
