"""Config flow: ask for the soundbar's IP and test it."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import FlexusApi, FlexusError
from .const import DOMAIN, P_DEVICE_NAME, P_VOLUME


class FlexusConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle setup of a Klipsch Flexus."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            api = FlexusApi(async_get_clientsession(self.hass), host)
            try:
                await api.get(P_VOLUME)
                name = await api.get(P_DEVICE_NAME)
            except FlexusError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(host)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=name if isinstance(name, str) and name else "Klipsch Flexus",
                    data={CONF_HOST: host},
                )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_HOST): str}),
            errors=errors,
        )
