"""The Panasonic Advance Link Plus integration."""
from __future__ import annotations

import logging
from pathlib import Path

import aiohttp

from homeassistant.components import frontend
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry, ConfigEntryNotReady
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.typing import ConfigType

from .api import AdvanceLinkPlusAPI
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
from .panel_api import (
    AdvanceLinkGroupsView,
    AdvanceLinkGroupView,
    AdvanceLinkPropertiesView,
    AdvanceLinkSceneView,
    AdvanceLinkScenesView,
    AdvanceLinkSwitchesView,
)

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SCENE]

_WWW = Path(__file__).parent / "www"
_PANEL_JS = _WWW / "panel.js"
_LIT_JS = _WWW / "lit.js"

_PANEL_URL_PATH = "advancelinkplus"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register static files and REST API views (runs once on HA startup)."""
    # Serve the panel JS and the Lit dependency
    await hass.http.async_register_static_paths([
        StaticPathConfig("/advancelinkplus/panel.js", str(_PANEL_JS), cache_headers=False),
        StaticPathConfig("/advancelinkplus/lit.js", str(_LIT_JS), cache_headers=True),
    ])

    # Tell HA's frontend to load our module so it registers the custom element
    hass.data.setdefault(frontend.DATA_EXTRA_MODULE_URL, set()).add(
        "/advancelinkplus/panel.js"
    )

    # Register REST API views (proxy to Panasonic)
    hass.http.register_view(AdvanceLinkGroupsView())
    hass.http.register_view(AdvanceLinkGroupView())
    hass.http.register_view(AdvanceLinkScenesView())
    hass.http.register_view(AdvanceLinkSceneView())
    hass.http.register_view(AdvanceLinkSwitchesView())
    hass.http.register_view(AdvanceLinkPropertiesView())

    return True


def _register_panel(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Register (or re-register) the sidebar panel from entry options."""
    opts = entry.options
    visible = opts.get(CONF_SIDEBAR_VISIBLE, False)

    # Remove existing panel first (safe even if not yet registered)
    frontend.async_remove_panel(hass, _PANEL_URL_PATH)

    title = opts.get(CONF_SIDEBAR_TITLE, DEFAULT_SIDEBAR_TITLE)
    icon = opts.get(CONF_SIDEBAR_ICON, DEFAULT_SIDEBAR_ICON)

    frontend.async_register_built_in_panel(
        hass,
        component_name="advancelinkplus",
        sidebar_title=title,
        sidebar_icon=icon,
        frontend_url_path=_PANEL_URL_PATH,
        require_admin=False,
        config={
            "echonet_entity_id": entry.data.get("echonet_scene_control_entity_id", ""),
        },
        show_in_sidebar=visible,
        config_panel_domain=DOMAIN,
    )


async def _async_options_updated(
    hass: HomeAssistant, entry: ConfigEntry
) -> None:
    """Handle options update — re-register the panel with new settings."""
    _register_panel(hass, entry)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Advance Link Plus from a config entry."""
    api = AdvanceLinkPlusAPI()
    try:
        await api.connect(
            entry.data[CONF_HOUSE_ID],
            entry.data[CONF_MOBILE_ID],
            entry.data[CONF_TOKEN],
            entry.data.get(CONF_APP_VERSION, DEFAULT_APP_VERSION),
        )
    except aiohttp.ClientResponseError as err:
        if err.status in (401, 403):
            raise ConfigEntryNotReady(
                f"Authentication failed ({err.status}): check mobile_id and token"
            ) from err
        raise ConfigEntryNotReady(f"API error {err.status}") from err
    except aiohttp.ClientError as err:
        raise ConfigEntryNotReady(f"Cannot connect to Panasonic API: {err}") from err
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = api

    # Register the sidebar panel using entry options
    _register_panel(hass, entry)

    # Re-register panel when options change
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        api = hass.data[DOMAIN].pop(entry.entry_id)
        await api.close()
        if not hass.data[DOMAIN]:
            hass.data.pop(DOMAIN)
        # Remove the sidebar panel
        frontend.async_remove_panel(hass, _PANEL_URL_PATH)

    return unload_ok
