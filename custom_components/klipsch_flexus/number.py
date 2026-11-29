"""Channel level numbers for the Klipsch Flexus."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import BUILTIN_LEVELS, CONF_SPEAKERS, DOMAIN, LEVELS, P_MANUAL_LIP_SYNC, P_VOLUME, SPEAKER_GROUPS, VOLUME_MAX
from .coordinator import FlexusCoordinator
from .entity import FlexusEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: FlexusCoordinator = hass.data[DOMAIN][entry.entry_id]
    entities: list[NumberEntity] = [
        FlexusVolume(coordinator, entry.entry_id),
        FlexusLipSync(coordinator, entry.entry_id),
    ]

    # Without saved options every group stays enabled (behaviour before 0.3.3).
    groups = entry.options.get(CONF_SPEAKERS, list(SPEAKER_GROUPS))
    enabled = set(BUILTIN_LEVELS) | {
        level for group in groups for level in SPEAKER_GROUPS.get(group, ("", []))[1]
    }

    # Remove sliders of speakers the user said aren't there.
    registry = er.async_get(hass)
    for key in LEVELS:
        if key in enabled:
            continue
        entity_id = registry.async_get_entity_id("number", DOMAIN, f"{entry.entry_id}_{key}")
        if entity_id:
            registry.async_remove(entity_id)

    for key, (minimum, maximum) in coordinator.levels.items():
        if key not in enabled:
            continue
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


class FlexusLipSync(FlexusEntity, NumberEntity):
    """Manual lip sync delay; used by the soundbar when Auto lip sync is off."""

    _attr_name = "Lip sync delay"
    _attr_icon = "mdi:timer-sync-outline"
    _attr_native_min_value = 0
    _attr_native_max_value = 500
    _attr_native_step = 1
    _attr_native_unit_of_measurement = "ms"
    _attr_mode = NumberMode.BOX
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: FlexusCoordinator, entry_id: str) -> None:
        super().__init__(coordinator, entry_id, "lip_sync_delay")

    @property
    def native_value(self) -> float | None:
        value = self._node(P_MANUAL_LIP_SYNC)
        return value if isinstance(value, int) else None

    async def async_set_native_value(self, value: float) -> None:
        await self.write(P_MANUAL_LIP_SYNC, {"type": "i32_", "i32_": int(round(value))})
