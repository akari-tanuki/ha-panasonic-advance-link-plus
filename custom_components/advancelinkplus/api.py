"""Panasonic Advance Link Plus API client."""

import asyncio
import json as json_mod
import logging
import os
import ssl
import tempfile
from dataclasses import dataclass, field

import aiohttp

from .const import DEFAULT_APP_VERSION, PANASONIC_API_BASE

_LOGGER = logging.getLogger(__name__)

# Client certificate (chain) and private key for mTLS with the Panasonic API.
# Extracted from the official Advance Link Plus app:
#   1. Dumped blob to cert.pfx
#   2. openssl pkcs12 -in cert.pfx -nodes -out cert.pem
#   3. Separated certificate chain and private key
_CERTIFICATE = """\
-----BEGIN CERTIFICATE-----
MIID+zCCAuOgAwIBAgIBHzANBgkqhkiG9w0BAQsFADB+MQswCQYDVQQGEwJKUDEO
MAwGA1UECAwFT3Nha2ExDzANBgNVBAcMBkthZG9tYTEWMBQGA1UECgwNRWNvIFNv
bHV0aW9uczEVMBMGA1UECwwMSEVNUyBTZXJ2aWNlMR8wHQYDVQQDDBZIRU1TIFNl
cnZpY2UgQ2xpZW50IENBMB4XDTIwMDMxNjAwMDAwMFoXDTM4MDEwMTAwMDAwMFow
gYYxCzAJBgNVBAYTAkpQMQ4wDAYDVQQIDAVPc2FrYTEPMA0GA1UEBwwGS2Fkb21h
MRcwFQYDVQQKDA5MaWZlIFNvbHV0aW9uczEZMBcGA1UECwwQQWR2YW5jZSBMaW5r
cGx1czEiMCAGA1UEAwwZbGlua3BsdXNfaG9uYmFuXzAwXzIwMjAxMjCCASIwDQYJ
KoZIhvcNAQEBBQADggEPADCCAQoCggEBALfs4ddElUZag+Ap42RChQVg86Vy4kT2
iiROx2eVrddQIk0v+Ab0WyEv79H8VN6rMU1egu6pnz8lnglW40710VVZL6XGlDkM
ZqtxKuJ27Ngl0wTyn0PgZl13cIpYEOPtqbcb96ngVxNXwbUCkPk/JeFz/Rpzj9bH
Fqzz8ZZhcsTJT92qjCtuMyLAPBaA3EfLFqQiMo4Fdu9ld6s56/+XFAeLwKyme78M
k+uXSXWltwLAHFLi4f+5hqxj3kuvEvJl+eETNmB57n5j/8rs/0doXd8Ey+13kstd
wqR92btMApGdYo0zhRX53Jtzmog4iQNN1CD8otmsoElN8loH8DiQcncCAwEAAaN7
MHkwCQYDVR0TBAIwADAsBglghkgBhvhCAQ0EHxYdT3BlblNTTCBHZW5lcmF0ZWQg
Q2VydGlmaWNhdGUwHQYDVR0OBBYEFOoFyMkkq4NtQh7g48RZqzwo8QCUMB8GA1Ud
IwQYMBaAFFnEBiUmMcBLz8jn/R3wjLA4F1UhMA0GCSqGSIb3DQEBCwUAA4IBAQDW
pJkI2OecnM217siALOsFWXQoSdpkrtsKZd0eSTZky3HDINnbaXfrohd2y/NskwZg
JTDgER6AORjsbjCaMJ6oRGmUVN7sZPL+1g0+K+ahkLXvpnnaug3+rHsyKe+wtNdZ
iDU0y4aupNlD/M0VfyRBkbDFaeXPpwx6YZRxYQ8cdhPCoOXTplR2TVR2bYsgmyai
a5YQHTjaczYS6ZtxYDRBa74EKRXFIifPHblEyngkXAXBB201wVV97wpqjmAVrT3Q
7fkpa+iMYVjyUaEW03eHn4kFdhdl06+DX1nGaYdoPmS7QWUWUH5az4e8bvmCQ8xB
kbpUtRVXuKyuKvKWdIwI
-----END CERTIFICATE-----
-----BEGIN CERTIFICATE-----
MIIDzzCCAregAwIBAgIJAOShvwBLT0XgMA0GCSqGSIb3DQEBCwUAMH4xCzAJBgNV
BAYTAkpQMQ4wDAYDVQQIDAVPc2FrYTEPMA0GA1UEBwwGS2Fkb21hMRYwFAYDVQQK
DA1FY28gU29sdXRpb25zMRUwEwYDVQQLDAxIRU1TIFNlcnZpY2UxHzAdBgNVBAMM
FkhFTVMgU2VydmljZSBDbGllbnQgQ0EwHhcNMTcwNDA3MDQ0NTUxWhcNNDQwNDA5
MDQ0NTUxWjB+MQswCQYDVQQGEwJKUDEOMAwGA1UECAwFT3Nha2ExDzANBgNVBAcM
BkthZG9tYTEWMBQGA1UECgwNRWNvIFNvbHV0aW9uczEVMBMGA1UECwwMSEVNUyBT
ZXJ2aWNlMR8wHQYDVQQDDBZIRU1TIFNlcnZpY2UgQ2xpZW50IENBMIIBIjANBgkq
hkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA9F/k7TMZheD/n4w2z9lbY5yWmAxRq0KB
GFb+ucR2QnSotYcDIDtcPdLNFfeV8/71MIc17Jr9A0iLM4ut4kYG4u2w+kY1bnRg
p41/yFKun7EW4MOl2mBiV8/6kQDs92wM6mSvkPS8TIcoXE14Jp+SHYSZTn8T35Yn
dmvnZ1w3UyKkIG3ZH19LzgUvD+JFXbbEoHEvoA/g62gQAWEBahRiu6RnZ3v1ub+s
I444RlMsLNMVU2z4CkWSCC1hwQJYyTecRBsDh3yjw5EmwaQfnUd+QuRwwHf401qq
wQPvyxHaSEWqP63SZkuwwNiO/PkZwstjTJFmcq+o+9CooEaQ41TCbwIDAQABo1Aw
TjAdBgNVHQ4EFgQUWcQGJSYxwEvPyOf9HfCMsDgXVSEwHwYDVR0jBBgwFoAUWcQG
JSYxwEvPyOf9HfCMsDgXVSEwDAYDVR0TBAUwAwEB/zANBgkqhkiG9w0BAQsFAAOC
AQEAJh8OueUbYh/oCHOf4fUWSL6bCJhsFbweZg7be6aDY7eLt9kWMEE7x6+2bzdi
WxCtCbvEi4HpYqeii5C66euLyFbCWl6CawdEP3H+qk5DaIy7JXfrf0J+3JZpkI33
qSvg25/Fn4AR3NqrAC3I2Y96NDSIByoej/+ANrVMjsSxpTJi/QnCXXPWnK/Bi55M
iu3pPk+CCZyYPK/Lnwwia3U5rCvjMPxq5do4ZiDHSgGvWUHHJi3mtKOcgr11xVhU
lwcr/sa2ZbnjKnlzxK6I78OZrsE+MnIN7b0KUUYaWTj+ss3psK3wQuj8Md+nuaiX
x0y5dM3SGa8frznJgIIgSFYWYA==
-----END CERTIFICATE-----"""

_PRIVATE_KEY = """\
-----BEGIN PRIVATE KEY-----
MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQC37OHXRJVGWoPg
KeNkQoUFYPOlcuJE9ookTsdnla3XUCJNL/gG9FshL+/R/FTeqzFNXoLuqZ8/JZ4J
VuNO9dFVWS+lxpQ5DGarcSriduzYJdME8p9D4GZdd3CKWBDj7am3G/ep4FcTV8G1
ApD5PyXhc/0ac4/Wxxas8/GWYXLEyU/dqowrbjMiwDwWgNxHyxakIjKOBXbvZXer
Oev/lxQHi8Cspnu/DJPrl0l1pbcCwBxS4uH/uYasY95LrxLyZfnhEzZgee5+Y//K
7P9HaF3fBMvtd5LLXcKkfdm7TAKRnWKNM4UV+dybc5qIOIkDTdQg/KLZrKBJTfJa
B/A4kHJ3AgMBAAECggEBAJovfvQTjoA4CS22b+XwzcrAiAA+2uitNQlS8V8o318M
0nSarfZGis67fPQv8IXqRZ5yiJjCobkyM9XofQ4IjMBbz9HNMxzQBJHcgPLwd4SL
0Obo7hLc33OjWTjgsuggqJHUZD6IzvZsLvsrd5U7Fup1bczq675FkADVT8WdU7Ub
EO1bc4p559+HKL+AnEYLaNIYV8pcvDrPxBq+NPe5FMlfwcdQKBT7/0Pjc//Kp9Cp
28RcUB9hQLsn60v1ZV9z9eQUikpuuYsEiW4zRWeY1PItdad+ffJv17ob/xdukjZy
DslEKQ1JF/O/b7oLqy1Q3bnpEvtnjzTAq7ALwxFgZyECgYEA7kAziCqg8ucckQKK
To4DOvJRnd28BH6kJyxXLcrkXcAnorFu+idMaP/+vw0LWQP8PBoD/JEdEInmieJe
e5LClIxGFgJsUDTvHhCpTTyvxj/TPGQHEepb4LJHdjd0gs3iRzldf7WY+bsBPcfc
Dumo6AU1HTuhR0vVk1pgQP0AawMCgYEAxaCc8No2mn4b2R8QuR9X66kpPEYGuktF
6fQXskSpaLZrDfmkZS6vWsQRzajuR5OC5mZZKaG/tNUxT3kGGwg3qLDO7F7n5OGq
6aekK5bCrFV3kVciKLblBSUr48AquyRjkxVFfLZPhyvcavv9GRUFjH+mbzYtvf2j
dhajjQaTZn0CgYB9QpPVS1RDYO7L7qH4mwFnxG7UqPdpBYwYbF+JW9qkz5oHF3JZ
Yr/xlGXC3IDS1B2RG7xs1X6Ka3YhmDpEjexvXTCb8bowkSQGkovwZ6+ic3wDjDOL
X8PeZtzbclx3SPdmqupVcoxy/7avXJx92qtLETHTpL4uVdh8GE/y2xGVMQKBgHRt
xUgYJucpuJpXtPB7SL7rsAF0d+40/oFwbq11yiCIp9VZ58I8mM5uiNaS2Z6NhybZ
0Vm3k0uj9iMN98zhMHlPgPi8iP3M/XYeb5fGf/Yre//CR7uY1KANYCgTRJlwPMGg
XIm2lm/aJUdaIagvPE+jvJf0YUp3LWAawkwJPbm5AoGAETME4lSlxY2Z9eTZdRb+
WrcBlZXbwMZeKVFlZanjZKrmEVD6FynmerYEkGvp8yzziZQNKwe3dmklYnImt2E7
Oc6iJVp9vhQl7fsmYxH0zZ1YTZnxXNxpU20N6fYpy0IK27t8JqEIb8Iq4rqzSrP1
Kd7SkyLsLcGk7weHgK/2X24=
-----END PRIVATE KEY-----"""


@dataclass
class AdvanceLinkScene:
    id: int
    name: str
    operationType: int


@dataclass
class AdvanceLinkGroup:
    id: int
    name: str
    scenes: list[AdvanceLinkScene] = field(default_factory=list)


def _build_ssl_context() -> ssl.SSLContext:
    """Build an SSL context with the mTLS client certificate."""
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    # Write cert chain and key to temporary files so load_cert_chain can read them
    cert_path = key_path = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".pem", delete=False) as f:
            f.write(_CERTIFICATE)
            cert_path = f.name
        with tempfile.NamedTemporaryFile(mode="w", suffix=".pem", delete=False) as f:
            f.write(_PRIVATE_KEY)
            key_path = f.name
        ctx.load_cert_chain(cert_path, key_path)
    finally:
        if cert_path:
            os.unlink(cert_path)
        if key_path:
            os.unlink(key_path)

    return ctx


class AdvanceLinkPlusAPI:
    """Panasonic Advance Link Plus API client (direct cloud connection)."""

    def __init__(self) -> None:
        self.groups: list[AdvanceLinkGroup] = []
        self.houseId: str = ""
        self._house_id: str = ""
        self._mobile_id: str = ""
        self._token: str = ""
        self._app_version: str = DEFAULT_APP_VERSION
        self._ssl_context: ssl.SSLContext | None = None
        self._session: aiohttp.ClientSession | None = None

    def _headers(self) -> dict[str, str]:
        return {
            "X-LINKPLUS-Os": "Android",
            "X-LINKPLUS-OsVersion": "11",
            "X-LINKPLUS-AplSeqVersion": self._app_version,
            "X-LINKPLUS-MobileId": self._mobile_id,
            "X-LINKPLUS-Token": self._token,
            "HOST": "linkplus.advance-link.panasonic.com",
            "User-Agent": "nsstest",
        }

    async def connect(
        self,
        house_id: str,
        mobile_id: str,
        token: str,
        app_version: str = DEFAULT_APP_VERSION,
    ) -> None:
        """Connect to the Panasonic API and load groups/scenes."""
        self._house_id = house_id
        self._mobile_id = mobile_id
        self._token = token
        self._app_version = app_version
        self.houseId = house_id
        self.groups = []

        loop = asyncio.get_running_loop()
        self._ssl_context = await loop.run_in_executor(None, _build_ssl_context)
        connector = aiohttp.TCPConnector(ssl=self._ssl_context)
        self._session = aiohttp.ClientSession(
            connector=connector, timeout=aiohttp.ClientTimeout(total=30)
        )

        # Load scenes that have no group (global scenes)
        scenes_json = await self._request("GET", "scenes")
        _LOGGER.debug("Scenes response: %s", scenes_json)
        global_scenes: list[AdvanceLinkScene] = [
            AdvanceLinkScene(s["sceneId"], s["sceneName"], s["operationType"])
            for s in scenes_json.get("sceneList", [])
            if "groupId" not in s
        ]
        self.groups.append(AdvanceLinkGroup(0, "Global", global_scenes))

        # Load groups with their scenes
        groups_json = await self._request("GET", "groups")
        _LOGGER.debug("Groups response: %s", groups_json)
        for g in groups_json.get("groupList", []):
            scenes = [
                AdvanceLinkScene(s["sceneId"], s["sceneName"], s["operationType"])
                for s in g.get("sceneList", [])
            ]
            self.groups.append(AdvanceLinkGroup(g["groupId"], g["groupName"], scenes))

    async def _request(
        self,
        method: str,
        path: str,
        json: dict | None = None,
        params: dict | None = None,
    ) -> dict:
        """Make an authenticated mTLS request to the Panasonic API."""
        url = f"{PANASONIC_API_BASE}/{self._house_id}/{path}"
        headers = self._headers()
        data: bytes | None = None
        if json is not None:
            headers["Content-Type"] = "application/json"
            data = json_mod.dumps(json, separators=(",", ":")).encode("utf-8")
        _LOGGER.debug(
            "API request: %s %s headers=%s body=%s",
            method, url, headers, data,
        )
        assert self._session is not None, "Call connect() before making requests"
        async with self._session.request(
            method, url, headers=headers, data=data, params=params
        ) as resp:
            body = await resp.read()
            _LOGGER.debug(
                "API response: %s %s headers=%s body=%s",
                resp.status, resp.reason, dict(resp.headers), body[:500] if body else b"",
            )
            resp.raise_for_status()
            if not body:
                return {}
            return json_mod.loads(body)

    async def close(self) -> None:
        """Close the underlying HTTP session."""
        if self._session and not self._session.closed:
            await self._session.close()
            self._session = None

    # --- Groups ---

    async def get_groups(self) -> dict:
        return await self._request("GET", "groups")

    async def get_group(self, group_id: int) -> dict:
        return await self._request("GET", f"groups/{group_id}")

    async def create_group(self, data: dict) -> dict:
        return await self._request("POST", "groups", json=data)

    async def update_group(self, group_id: int, data: dict) -> dict:
        return await self._request("PUT", f"groups/{group_id}", json=data)

    async def delete_group(self, group_id: int) -> dict:
        return await self._request("DELETE", f"groups/{group_id}")

    # --- Scenes ---

    async def get_scene(self, scene_id: int) -> dict:
        return await self._request("GET", f"scenes/{scene_id}")

    async def create_scene(self, data: dict) -> dict:
        return await self._request("POST", "scenes", json=data)

    async def update_scene(self, scene_id: int, data: dict) -> dict:
        return await self._request("PUT", f"scenes/{scene_id}", json=data)

    async def delete_scene(self, scene_id: int) -> dict:
        return await self._request("DELETE", f"scenes/{scene_id}")

    # --- Switches / Properties ---

    async def get_switches(self) -> dict:
        return await self._request("GET", "switches")

    async def get_properties(self, force: bool = False) -> dict:
        return await self._request(
            "GET", "properties",
            params={"forceGetStatusFlag": "true" if force else "false"},
        )
