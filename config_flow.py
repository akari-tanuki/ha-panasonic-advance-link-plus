"""Config flow for Panasonic Advance Link Plus integration."""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

import aiohttp

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResult
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import selector
from homeassistant.const import Platform

from .const import (
    CONF_APP_VERSION,
    CONF_HOUSE_ID,
    CONF_MOBILE_ID,
    CONF_TOKEN,
    DEFAULT_APP_VERSION,
    DOMAIN,
)
from .api import AdvanceLinkPlusAPI

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOUSE_ID): str,
        vol.Required(CONF_MOBILE_ID): str,
        vol.Required(CONF_TOKEN): str,
        vol.Optional(CONF_APP_VERSION, default=DEFAULT_APP_VERSION): str,
        vol.Required("echonet_lightsystem_entity_id"): selector.EntitySelector(
            selector.EntitySelectorConfig(
                integration="echonetlite",
                domain=Platform.NUMBER,
                device_class="echonetlite_light_scene",
            ),
        ),
    }
)


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Panasonic Advance Link Plus."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        if user_input is None:
            return self.async_show_form(
                step_id="user", data_schema=STEP_USER_DATA_SCHEMA
            )

        errors = {}

        try:
            api = AdvanceLinkPlusAPI()
            await api.connect(
                user_input[CONF_HOUSE_ID],
                user_input[CONF_MOBILE_ID],
                user_input[CONF_TOKEN],
                user_input.get(CONF_APP_VERSION, DEFAULT_APP_VERSION),
            )
            return self.async_create_entry(
                title=f"Advance Link Plus {user_input[CONF_HOUSE_ID]}",
                data=user_input,
            )
        except aiohttp.ClientResponseError as err:
            _LOGGER.error("API error %s: %s", err.status, err.message)
            if err.status in (401, 403):
                errors["base"] = "invalid_auth"
            else:
                errors["base"] = "cannot_connect"
        except (aiohttp.ClientError, OSError):
            errors["base"] = "cannot_connect"
        except CannotConnect:
            errors["base"] = "cannot_connect"
        except InvalidAuth:
            errors["base"] = "invalid_auth"
        except Exception:  # pylint: disable=broad-except
            _LOGGER.exception("Unexpected exception")
            errors["base"] = "unknown"

        return self.async_show_form(
            step_id="user", data_schema=STEP_USER_DATA_SCHEMA, errors=errors
        )


class CannotConnect(HomeAssistantError):
    """Error to indicate we cannot connect."""


class InvalidAuth(HomeAssistantError):
    """Error to indicate there is invalid auth."""
