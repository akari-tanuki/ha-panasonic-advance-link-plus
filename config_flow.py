"""Config flow for Panasonic Advance Link Plus integration."""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

import aiohttp

from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntry, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.const import Platform

from .const import (
    CONF_APP_VERSION,
    CONF_HOUSE_ID,
    CONF_MOBILE_ID,
    CONF_SIDEBAR_ICON,
    CONF_SIDEBAR_TITLE,
    CONF_SIDEBAR_VISIBLE,
    CONF_TOKEN,
    DEFAULT_APP_VERSION,
    DEFAULT_SIDEBAR_ICON,
    DEFAULT_SIDEBAR_TITLE,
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
        vol.Required("echonet_scene_control_entity_id"): selector.EntitySelector(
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

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options flow handler."""
        return AdvanceLinkPlusOptionsFlow(config_entry)

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        if user_input is None:
            return self.async_show_form(
                step_id="user", data_schema=STEP_USER_DATA_SCHEMA
            )

        errors = {}

        api = AdvanceLinkPlusAPI()
        try:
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
        except Exception:  # pylint: disable=broad-except
            _LOGGER.exception("Unexpected exception")
            errors["base"] = "unknown"
        finally:
            await api.close()

        return self.async_show_form(
            step_id="user", data_schema=STEP_USER_DATA_SCHEMA, errors=errors
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle reconfiguration of connection credentials."""
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        assert entry is not None

        if user_input is None:
            return self.async_show_form(
                step_id="reconfigure",
                data_schema=vol.Schema(
                    {
                        vol.Required(
                            CONF_HOUSE_ID,
                            default=entry.data.get(CONF_HOUSE_ID, ""),
                        ): str,
                        vol.Required(
                            CONF_MOBILE_ID,
                            default=entry.data.get(CONF_MOBILE_ID, ""),
                        ): str,
                        vol.Required(
                            CONF_TOKEN,
                            default=entry.data.get(CONF_TOKEN, ""),
                        ): str,
                        vol.Optional(
                            CONF_APP_VERSION,
                            default=entry.data.get(
                                CONF_APP_VERSION, DEFAULT_APP_VERSION
                            ),
                        ): str,
                        vol.Required(
                            "echonet_scene_control_entity_id",
                            default=entry.data.get(
                                "echonet_scene_control_entity_id", ""
                            ),
                        ): selector.EntitySelector(
                            selector.EntitySelectorConfig(
                                integration="echonetlite",
                                domain=Platform.NUMBER,
                                device_class="echonetlite_light_scene",
                            ),
                        ),
                    }
                ),
            )

        errors = {}

        api = AdvanceLinkPlusAPI()
        try:
            await api.connect(
                user_input[CONF_HOUSE_ID],
                user_input[CONF_MOBILE_ID],
                user_input[CONF_TOKEN],
                user_input.get(CONF_APP_VERSION, DEFAULT_APP_VERSION),
            )
            return self.async_update_reload_and_abort(
                entry,
                data=user_input,
                title=f"Advance Link Plus {user_input[CONF_HOUSE_ID]}",
            )
        except aiohttp.ClientResponseError as err:
            _LOGGER.error("API error %s: %s", err.status, err.message)
            if err.status in (401, 403):
                errors["base"] = "invalid_auth"
            else:
                errors["base"] = "cannot_connect"
        except (aiohttp.ClientError, OSError):
            errors["base"] = "cannot_connect"
        except Exception:  # pylint: disable=broad-except
            _LOGGER.exception("Unexpected exception")
            errors["base"] = "unknown"
        finally:
            await api.close()

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_HOUSE_ID,
                        default=user_input.get(CONF_HOUSE_ID, ""),
                    ): str,
                    vol.Required(
                        CONF_MOBILE_ID,
                        default=user_input.get(CONF_MOBILE_ID, ""),
                    ): str,
                    vol.Required(
                        CONF_TOKEN,
                        default=user_input.get(CONF_TOKEN, ""),
                    ): str,
                    vol.Optional(
                        CONF_APP_VERSION,
                        default=user_input.get(
                            CONF_APP_VERSION, DEFAULT_APP_VERSION
                        ),
                    ): str,
                    vol.Required(
                        "echonet_scene_control_entity_id",
                        default=user_input.get(
                            "echonet_scene_control_entity_id", ""
                        ),
                    ): selector.EntitySelector(
                        selector.EntitySelectorConfig(
                            integration="echonetlite",
                            domain=Platform.NUMBER,
                            device_class="echonetlite_light_scene",
                        ),
                    ),
                }
            ),
            errors=errors,
        )


class AdvanceLinkPlusOptionsFlow(OptionsFlow):
    """Handle options for Advance Link Plus."""

    def __init__(self, config_entry: ConfigEntry) -> None:
        """Initialize options flow."""
        self._config_entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage panel display options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        opts = self._config_entry.options
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_SIDEBAR_TITLE,
                        default=opts.get(
                            CONF_SIDEBAR_TITLE, DEFAULT_SIDEBAR_TITLE
                        ),
                    ): str,
                    vol.Optional(
                        CONF_SIDEBAR_ICON,
                        default=opts.get(
                            CONF_SIDEBAR_ICON, DEFAULT_SIDEBAR_ICON
                        ),
                    ): selector.IconSelector(),
                    vol.Optional(
                        CONF_SIDEBAR_VISIBLE,
                        default=opts.get(CONF_SIDEBAR_VISIBLE, False),
                    ): bool,
                }
            ),
        )
