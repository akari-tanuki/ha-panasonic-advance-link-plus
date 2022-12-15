"""The Panasonic Advance Link Plus integration."""

from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

# from .const import DOMAIN

import logging
import asyncio
import aiohttp
import async_timeout
from dataclasses import dataclass

_LOGGER = logging.getLogger(__name__)

@dataclass
class AdvanceLinkScene:
    id: int
    name: str
    operationType: int

@dataclass
class AdvanceLinkGroup:
    id: int
    name: str
    scenes: list[AdvanceLinkScene]


class AdvanceLinkPlusAPI:
    """My custom coordinator."""

    host: str
    port: int

    groups: list[AdvanceLinkGroup]
    houseId: str

    def __init__(self) -> None:
        self.groups = []

    async def connect(self, host: str, port: int) -> None:
        self.host = host
        self.port = port

        async with aiohttp.ClientSession() as session:
            main_url = f'http://{host}:{port}/api/advancelinkplus'
            async with session.get(main_url) as resp:
                result = await resp.json()
                self.houseId = result["houseId"]
            groups_url = f'http://{host}:{port}/api/advancelinkplus/groups'
            async with session.get(groups_url) as resp:
                groupsJSON = await resp.json()
                for groupJSON in groupsJSON["groupList"]:
                    scenes: list[AdvanceLinkScene] = []
                    for sceneJSON in groupJSON["sceneList"]:
                        scenes.append(AdvanceLinkScene(sceneJSON["sceneId"], sceneJSON["sceneName"], sceneJSON["operationType"]))
                    self.groups.append(AdvanceLinkGroup(groupJSON["groupId"], groupJSON["groupName"], scenes))
