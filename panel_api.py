"""REST API views for the Advance Link Plus panel."""
from __future__ import annotations

import logging
from http import HTTPStatus

import aiohttp
from aiohttp import web

from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


def _get_api(hass: HomeAssistant):
    """Return the first loaded API instance, or None if not loaded."""
    entries = hass.data.get(DOMAIN, {})
    if not entries:
        return None
    return next(iter(entries.values()))


def _unavailable():
    return web.Response(
        status=HTTPStatus.SERVICE_UNAVAILABLE,
        text="advancelinkplus integration not loaded",
    )


class AdvanceLinkGroupsView(HomeAssistantView):
    """GET all groups / POST create group."""

    url = "/api/advancelinkplus/groups"
    name = "api:advancelinkplus:groups"
    requires_auth = True

    async def get(self, request: web.Request) -> web.Response:
        """Return all groups."""
        api = _get_api(request.app["hass"])
        if api is None:
            return _unavailable()
        try:
            return self.json(await api.get_groups())
        except aiohttp.ClientResponseError as err:
            _LOGGER.error("Error fetching groups: %s", err)
            return self.json_message(str(err), status_code=HTTPStatus.BAD_GATEWAY)
        except Exception as err:  # noqa: BLE001
            _LOGGER.exception("Unexpected error fetching groups")
            return self.json_message(str(err), status_code=HTTPStatus.INTERNAL_SERVER_ERROR)

    async def post(self, request: web.Request) -> web.Response:
        """Create a new group."""
        api = _get_api(request.app["hass"])
        if api is None:
            return _unavailable()
        try:
            data = await request.json()
            return self.json(await api.create_group(data))
        except aiohttp.ClientResponseError as err:
            _LOGGER.error("Error creating group: %s", err)
            return self.json_message(str(err), status_code=HTTPStatus.BAD_GATEWAY)
        except Exception as err:  # noqa: BLE001
            _LOGGER.exception("Unexpected error creating group")
            return self.json_message(str(err), status_code=HTTPStatus.INTERNAL_SERVER_ERROR)


class AdvanceLinkGroupView(HomeAssistantView):
    """GET / PUT / DELETE a specific group."""

    url = "/api/advancelinkplus/groups/{group_id}"
    name = "api:advancelinkplus:group"
    requires_auth = True

    async def get(self, request: web.Request, group_id: str) -> web.Response:
        """Return a specific group."""
        api = _get_api(request.app["hass"])
        if api is None:
            return _unavailable()
        try:
            return self.json(await api.get_group(int(group_id)))
        except aiohttp.ClientResponseError as err:
            _LOGGER.error("Error fetching group %s: %s", group_id, err)
            return self.json_message(str(err), status_code=HTTPStatus.BAD_GATEWAY)
        except Exception as err:  # noqa: BLE001
            _LOGGER.exception("Unexpected error fetching group %s", group_id)
            return self.json_message(str(err), status_code=HTTPStatus.INTERNAL_SERVER_ERROR)

    async def put(self, request: web.Request, group_id: str) -> web.Response:
        """Update a group."""
        api = _get_api(request.app["hass"])
        if api is None:
            return _unavailable()
        try:
            data = await request.json()
            return self.json(await api.update_group(int(group_id), data))
        except aiohttp.ClientResponseError as err:
            _LOGGER.error("Error updating group %s: %s", group_id, err)
            return self.json_message(str(err), status_code=HTTPStatus.BAD_GATEWAY)
        except Exception as err:  # noqa: BLE001
            _LOGGER.exception("Unexpected error updating group %s", group_id)
            return self.json_message(str(err), status_code=HTTPStatus.INTERNAL_SERVER_ERROR)

    async def delete(self, request: web.Request, group_id: str) -> web.Response:
        """Delete a group."""
        api = _get_api(request.app["hass"])
        if api is None:
            return _unavailable()
        try:
            return self.json(await api.delete_group(int(group_id)))
        except aiohttp.ClientResponseError as err:
            _LOGGER.error("Error deleting group %s: %s", group_id, err)
            return self.json_message(str(err), status_code=HTTPStatus.BAD_GATEWAY)
        except Exception as err:  # noqa: BLE001
            _LOGGER.exception("Unexpected error deleting group %s", group_id)
            return self.json_message(str(err), status_code=HTTPStatus.INTERNAL_SERVER_ERROR)


class AdvanceLinkScenesView(HomeAssistantView):
    """POST create scene."""

    url = "/api/advancelinkplus/scenes"
    name = "api:advancelinkplus:scenes"
    requires_auth = True

    async def post(self, request: web.Request) -> web.Response:
        """Create a new scene."""
        api = _get_api(request.app["hass"])
        if api is None:
            return _unavailable()
        try:
            data = await request.json()
            return self.json(await api.create_scene(data))
        except aiohttp.ClientResponseError as err:
            _LOGGER.error("Error creating scene: %s", err)
            return self.json_message(str(err), status_code=HTTPStatus.BAD_GATEWAY)
        except Exception as err:  # noqa: BLE001
            _LOGGER.exception("Unexpected error creating scene")
            return self.json_message(str(err), status_code=HTTPStatus.INTERNAL_SERVER_ERROR)


class AdvanceLinkSceneView(HomeAssistantView):
    """GET / PUT / DELETE a specific scene."""

    url = "/api/advancelinkplus/scenes/{scene_id}"
    name = "api:advancelinkplus:scene"
    requires_auth = True

    async def get(self, request: web.Request, scene_id: str) -> web.Response:
        """Return a specific scene."""
        api = _get_api(request.app["hass"])
        if api is None:
            return _unavailable()
        try:
            return self.json(await api.get_scene(int(scene_id)))
        except aiohttp.ClientResponseError as err:
            _LOGGER.error("Error fetching scene %s: %s", scene_id, err)
            return self.json_message(str(err), status_code=HTTPStatus.BAD_GATEWAY)
        except Exception as err:  # noqa: BLE001
            _LOGGER.exception("Unexpected error fetching scene %s", scene_id)
            return self.json_message(str(err), status_code=HTTPStatus.INTERNAL_SERVER_ERROR)

    async def put(self, request: web.Request, scene_id: str) -> web.Response:
        """Update a scene."""
        api = _get_api(request.app["hass"])
        if api is None:
            return _unavailable()
        try:
            data = await request.json()
            return self.json(await api.update_scene(int(scene_id), data))
        except aiohttp.ClientResponseError as err:
            _LOGGER.error("Error updating scene %s: %s", scene_id, err)
            return self.json_message(str(err), status_code=HTTPStatus.BAD_GATEWAY)
        except Exception as err:  # noqa: BLE001
            _LOGGER.exception("Unexpected error updating scene %s", scene_id)
            return self.json_message(str(err), status_code=HTTPStatus.INTERNAL_SERVER_ERROR)

    async def delete(self, request: web.Request, scene_id: str) -> web.Response:
        """Delete a scene."""
        api = _get_api(request.app["hass"])
        if api is None:
            return _unavailable()
        try:
            return self.json(await api.delete_scene(int(scene_id)))
        except aiohttp.ClientResponseError as err:
            _LOGGER.error("Error deleting scene %s: %s", scene_id, err)
            return self.json_message(str(err), status_code=HTTPStatus.BAD_GATEWAY)
        except Exception as err:  # noqa: BLE001
            _LOGGER.exception("Unexpected error deleting scene %s", scene_id)
            return self.json_message(str(err), status_code=HTTPStatus.INTERNAL_SERVER_ERROR)


class AdvanceLinkSwitchesView(HomeAssistantView):
    """GET all switches."""

    url = "/api/advancelinkplus/switches"
    name = "api:advancelinkplus:switches"
    requires_auth = True

    async def get(self, request: web.Request) -> web.Response:
        """Return all switches."""
        api = _get_api(request.app["hass"])
        if api is None:
            return _unavailable()
        try:
            return self.json(await api.get_switches())
        except aiohttp.ClientResponseError as err:
            _LOGGER.error("Error fetching switches: %s", err)
            return self.json_message(str(err), status_code=HTTPStatus.BAD_GATEWAY)
        except Exception as err:  # noqa: BLE001
            _LOGGER.exception("Unexpected error fetching switches")
            return self.json_message(str(err), status_code=HTTPStatus.INTERNAL_SERVER_ERROR)


class AdvanceLinkPropertiesView(HomeAssistantView):
    """GET switch properties/status."""

    url = "/api/advancelinkplus/properties"
    name = "api:advancelinkplus:properties"
    requires_auth = True

    async def get(self, request: web.Request) -> web.Response:
        """Return current switch status."""
        api = _get_api(request.app["hass"])
        if api is None:
            return _unavailable()
        force = request.rel_url.query.get("forceGetStatusFlag", "false") == "true"
        try:
            return self.json(await api.get_properties(force))
        except aiohttp.ClientResponseError as err:
            _LOGGER.error("Error fetching properties: %s", err)
            return self.json_message(str(err), status_code=HTTPStatus.BAD_GATEWAY)
        except Exception as err:  # noqa: BLE001
            _LOGGER.exception("Unexpected error fetching properties")
            return self.json_message(str(err), status_code=HTTPStatus.INTERNAL_SERVER_ERROR)
