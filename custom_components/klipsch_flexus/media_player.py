"""Media player for the Klipsch Flexus."""

from __future__ import annotations

import asyncio
from typing import Any

from homeassistant.components.media_player import (
    MediaPlayerDeviceClass,
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import FlexusError
from .const import (
    DOMAIN,
    P_INPUT,
    P_MUTE,
    P_PLAYER_CONTROL,
    P_PLAYER_DATA,
    P_POWER,
    P_POWER_REQUEST,
    P_SOUND_MODE,
    P_VOLUME,
    SOUND_MODES,
    VOLUME_MAX,
)
from .coordinator import FlexusCoordinator
from .entity import FlexusEntity

STREAMING_INPUTS = {"spotify", "googlecast", "tidal", "qplay", "bluetooth", "usbdevice", "airplay"}


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator: FlexusCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([FlexusMediaPlayer(coordinator, entry.entry_id)])


class FlexusMediaPlayer(FlexusEntity, MediaPlayerEntity):
    """The soundbar itself."""

    _attr_name = None
    _attr_device_class = MediaPlayerDeviceClass.SPEAKER
    _BASE_FEATURES = (
        MediaPlayerEntityFeature.TURN_ON
        | MediaPlayerEntityFeature.TURN_OFF
        | MediaPlayerEntityFeature.VOLUME_SET
        | MediaPlayerEntityFeature.VOLUME_STEP
        | MediaPlayerEntityFeature.VOLUME_MUTE
        | MediaPlayerEntityFeature.SELECT_SOURCE
        | MediaPlayerEntityFeature.SELECT_SOUND_MODE
    )
    _attr_volume_step = 1 / VOLUME_MAX

    def __init__(self, coordinator: FlexusCoordinator, entry_id: str) -> None:
        super().__init__(coordinator, entry_id, "media_player")

    # ---- features ----

    @property
    def supported_features(self) -> MediaPlayerEntityFeature:
        """Offer playback buttons only when the soundbar reports them as allowed.

        With Spotify Connect the bar allows pause but not play/next/previous;
        resuming has to come from Spotify itself.
        """
        features = self._BASE_FEATURES
        controls = self._player.get("controls")
        if self._is_streaming and isinstance(controls, dict):
            if controls.get("pause"):
                features |= MediaPlayerEntityFeature.PAUSE
            if controls.get("play"):
                features |= MediaPlayerEntityFeature.PLAY
            if controls.get("next_"):
                features |= MediaPlayerEntityFeature.NEXT_TRACK
            if controls.get("previous"):
                features |= MediaPlayerEntityFeature.PREVIOUS_TRACK
        return features

    # ---- state ----

    @property
    def _power_target(self) -> str | None:
        power = self._node(P_POWER)
        if isinstance(power, dict):
            return power.get("target")
        return None

    @property
    def _player(self) -> dict[str, Any]:
        data = self._node(P_PLAYER_DATA)
        return data if isinstance(data, dict) else {}

    @property
    def _is_streaming(self) -> bool:
        return self._node(P_INPUT) in STREAMING_INPUTS

    @property
    def state(self) -> MediaPlayerState | None:
        target = self._power_target
        if target is None:
            return None
        if target != "online":
            return MediaPlayerState.OFF
        if self._is_streaming:
            player_state = self._player.get("state")
            if player_state == "playing":
                return MediaPlayerState.PLAYING
            if player_state == "paused":
                return MediaPlayerState.PAUSED
            return MediaPlayerState.IDLE
        return MediaPlayerState.ON

    @property
    def volume_level(self) -> float | None:
        volume = self._node(P_VOLUME)
        return volume / VOLUME_MAX if isinstance(volume, int) else None

    @property
    def is_volume_muted(self) -> bool | None:
        mute = self._node(P_MUTE)
        return mute if isinstance(mute, bool) else None

    @property
    def source_list(self) -> list[str]:
        return list(self.coordinator.inputs.values())

    @property
    def source(self) -> str | None:
        current = self._node(P_INPUT)
        return self.coordinator.inputs.get(current, current)

    @property
    def sound_mode_list(self) -> list[str]:
        return list(SOUND_MODES.values())

    @property
    def sound_mode(self) -> str | None:
        mode = self._node(P_SOUND_MODE)
        return SOUND_MODES.get(mode, mode)

    # ---- metadata (only while a streaming source is active) ----

    def _track(self) -> dict[str, Any]:
        if not self._is_streaming:
            return {}
        track = self._player.get("trackRoles")
        return track if isinstance(track, dict) else {}

    def _meta(self) -> dict[str, Any]:
        meta = self._track().get("mediaData", {}).get("metaData", {})
        return meta if isinstance(meta, dict) else {}

    @property
    def media_title(self) -> str | None:
        return self._track().get("title")

    @property
    def media_artist(self) -> str | None:
        return self._meta().get("artist")

    @property
    def media_album_name(self) -> str | None:
        return self._meta().get("album")

    @property
    def media_image_url(self) -> str | None:
        icon = self._track().get("icon")
        return icon if isinstance(icon, str) and icon.startswith("http") else None

    @property
    def media_image_remotely_accessible(self) -> bool:
        return True

    @property
    def app_name(self) -> str | None:
        return self._meta().get("serviceID") or None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attrs: dict[str, Any] = {"input_id": self._node(P_INPUT)}
        source = self._meta().get("playbackSource")
        if source:
            attrs["playback_source"] = source
        return attrs

    # ---- commands ----

    async def _activate(self, path: str, value: dict[str, Any]) -> None:
        try:
            await self.coordinator.api.activate(path, value)
        except FlexusError as err:
            raise HomeAssistantError(f"Klipsch Flexus: {err}") from err
        await asyncio.sleep(0.5)
        await self.coordinator.async_request_refresh()

    async def async_turn_on(self) -> None:
        await self._activate(P_POWER_REQUEST, {"target": "online", "reason": "userActivity"})

    async def async_turn_off(self) -> None:
        await self._activate(P_POWER_REQUEST, {"target": "networkStandby", "reason": "userActivity"})

    async def async_set_volume_level(self, volume: float) -> None:
        level = max(0, min(VOLUME_MAX, round(volume * VOLUME_MAX)))
        await self.write(P_VOLUME, {"type": "i32_", "i32_": level})

    async def async_volume_up(self) -> None:
        current = self._node(P_VOLUME) or 0
        await self.write(P_VOLUME, {"type": "i32_", "i32_": min(VOLUME_MAX, current + 1)})

    async def async_volume_down(self) -> None:
        current = self._node(P_VOLUME) or 0
        await self.write(P_VOLUME, {"type": "i32_", "i32_": max(0, current - 1)})

    async def async_mute_volume(self, mute: bool) -> None:
        await self.write(P_MUTE, {"type": "bool_", "bool_": mute})

    async def async_select_source(self, source: str) -> None:
        for value, label in self.coordinator.inputs.items():
            if source in (label, value):
                await self.write(
                    P_INPUT, {"type": "cinemaPhysicalAudioInput", "cinemaPhysicalAudioInput": value}
                )
                return
        raise HomeAssistantError(f"Unknown source: {source}")

    async def async_select_sound_mode(self, sound_mode: str) -> None:
        for value, label in SOUND_MODES.items():
            if sound_mode in (label, value):
                await self.write(
                    P_SOUND_MODE,
                    {"type": "cinemaPostProcessorMode", "cinemaPostProcessorMode": value},
                )
                return
        raise HomeAssistantError(f"Unknown sound mode: {sound_mode}")

    async def async_media_play(self) -> None:
        await self._activate(P_PLAYER_CONTROL, {"control": "play"})

    async def async_media_pause(self) -> None:
        await self._activate(P_PLAYER_CONTROL, {"control": "pause"})

    async def async_media_next_track(self) -> None:
        await self._activate(P_PLAYER_CONTROL, {"control": "next_"})

    async def async_media_previous_track(self) -> None:
        await self._activate(P_PLAYER_CONTROL, {"control": "previous"})
