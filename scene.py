"""Support for scene platform for Hue scenes (V2 only)."""
from __future__ import annotations

import logging
from typing import Any

from .const import DOMAIN
from .api import AdvanceLinkGroup, AdvanceLinkPlusAPI, AdvanceLinkScene

from homeassistant.components.scene import Scene as SceneEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_platform
from homeassistant.helpers.device_registry import DeviceEntryType
from homeassistant.helpers.entity import DeviceInfo

SERVICE_ACTIVATE_SCENE = "activate_scene"
_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: entity_platform.AddEntitiesCallback,
) -> None:
    """Set up scene platform from Hue group scenes."""
    api: AdvanceLinkPlusAPI = hass.data[DOMAIN][config_entry.entry_id]
    echonet_scene_control_entity_id: str = config_entry.data['echonet_scene_control_entity_id']

    # add all current items in controller
    for group in api.groups:
        for scene in group.scenes:
            async_add_entities([AdvanceLinkPlusSceneEntity(echonet_scene_control_entity_id, api.houseId, scene, group)])

class AdvanceLinkPlusSceneEntity(SceneEntity):
    """Representation of a Scene entity from Hue Scenes."""

    def __init__(
        self,
        echonet_scene_control_entity_id: str,
        houseId: str,
        scene: AdvanceLinkScene,
        group: AdvanceLinkGroup,
    ) -> None:
        """Initialize the entity."""
        super().__init__()
        self.echonet_scene_control_entity_id = echonet_scene_control_entity_id
        self.houseId = houseId
        self.scene = scene
        self.group = group

    @property
    def name(self) -> str:
        """Return default entity name."""
        return f"{self.group.name} Lights {self.scene.name}"

    async def async_activate(self, **kwargs: Any) -> None:
        """Activate Advance Link Plus scene."""
        #self.hass.states.set(self.echonet_scene_control_entity_id, str(self.scene.id), force_update=True)
        await self.hass.services.async_call("number", "set_value", {"entity_id": self.echonet_scene_control_entity_id, "value": self.scene.id})

    @property
    def unique_id(self):
        """Return a unique ID."""
        return f"{DOMAIN}-{self.houseId}-{self.scene.id}"

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return the optional state attributes."""
        return {
            "group_id": self.group.id,
            "group_name": self.group.name,
            "name": self.scene.name,
            "id": self.scene.id,
        }

    @property
    def device_info(self) -> DeviceInfo:
        """Return device (service) info."""
        # we create a virtual service/device for Hue scenes
        # so we have a parent for grouped lights and scenes
        return DeviceInfo(
            identifiers={(DOMAIN, f"${self.houseId}-${self.group.id}")},
            entry_type=DeviceEntryType.SERVICE,
            name=f"{self.group.name} Lights",
        )
