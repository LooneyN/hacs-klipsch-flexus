"""Base entity for the Klipsch Flexus."""

from __future__ import annotations

from typing import Any

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import FlexusError
from .const import DOMAIN
from .coordinator import FlexusCoordinator


class FlexusEntity(CoordinatorEntity[FlexusCoordinator]):
    """Common device info and write helper."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: FlexusCoordinator, entry_id: str, key: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            manufacturer="Klipsch",
            model="Flexus Core 300",
            name="Klipsch Flexus",
            configuration_url=f"http://{coordinator.api.host}/",
        )

    def value(self, path: str) -> Any:
        return (self.coordinator.data or {}).get(path)

    async def write(self, path: str, typed_value: dict[str, Any]) -> None:
        try:
            await self.coordinator.api.set_value(path, typed_value)
        except FlexusError as err:
            raise HomeAssistantError(f"Klipsch Flexus: {err}") from err
        self.coordinator.set_local(path, typed_value[typed_value["type"]])
