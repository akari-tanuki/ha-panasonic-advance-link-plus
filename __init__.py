"""The Panasonic Advance Link Plus integration."""
from __future__ import annotations

from .api import AdvanceLinkPlusAPI
from .const import (
    CONF_APP_VERSION,
    CONF_HOUSE_ID,
    CONF_MOBILE_ID,
    CONF_TOKEN,
    DEFAULT_APP_VERSION,
    DOMAIN,
)

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

PLATFORMS: list[Platform] = [Platform.SCENE]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Advance Link Plus from a config entry."""
    api = AdvanceLinkPlusAPI()
    await api.connect(
        entry.data[CONF_HOUSE_ID],
        entry.data[CONF_MOBILE_ID],
        entry.data[CONF_TOKEN],
        entry.data.get(CONF_APP_VERSION, DEFAULT_APP_VERSION),
    )
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = api

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)

    return True
