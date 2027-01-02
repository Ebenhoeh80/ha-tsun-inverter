"""Read-only client for the unofficial TSUN Smart cloud API."""

from __future__ import annotations

import asyncio
import time
from datetime import datetime
from typing import Any

import aiohttp
from cryptography.hazmat.primitives import hashes

BASE_URL = "https://pro.talent-monitoring.com"
CLIENT_ID = "sdl_client"
USER_AGENT = "ja-solar/20 CFNetwork/3860.700.2 Darwin/25.6.0"
REQUEST_TIMEOUT = 30


class TsunAuthError(Exception):
    """Login or token refresh was rejected."""


class TsunCloudError(Exception):
    """Any other cloud API or network error."""

    def __init__(self, message: str, *, http_status: int | None = None) -> None:
        super().__init__(message)
        self.http_status = http_status


def hash_password(password: str) -> str:
    """Return the SHA-256 digest expected by the TSUN Smart cloud login.

    This digest is an external API protocol requirement, not password storage
    credential strengthening. The plaintext password is never persisted.
    """
    encoded_password = password.encode()
    # Vendor-protocol SHA-256: the TSUN app login endpoint requires this exact
    # digest as an external protocol field, not for local password storage.
    digest = hashes.Hash(hashes.SHA256())
    digest.update(encoded_password)  # lgtm[py/weak-sensitive-data-hashing]
    return digest.finalize().hex()


class TsunCloudApi:
    """Talk to the cloud API used by the TSUN Smart app."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        username: str,
        password_hash: str,
    ) -> None:
        self._session = session
        self._username = username
        self._password_hash = password_hash
        self._access: str | None = None
        self._refresh: str | None = None
        self._expires = 0.0
        self._token_lock = asyncio.Lock()

    async def _token_request(self, data: dict[str, Any]) -> None:
        for attempt in (1, 2, 3):
            try:
                async with self._session.post(
                    f"{BASE_URL}/oauth2-s/oauth/token",
                    data=data,
                    headers={"User-Agent": USER_AGENT},
                    timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT),
                ) as response:
                    status = response.status
                    body = await response.json(content_type=None)
            except (TimeoutError, aiohttp.ClientError, ValueError) as err:
                if attempt < 3:
                    await asyncio.sleep(0.1 * attempt)
                    continue
                raise TsunCloudError("Cannot reach the TSUN cloud") from err

            if status in (400, 401, 403):
                raise TsunAuthError("TSUN cloud rejected the login")
            if status >= 500 and attempt < 3:
                await asyncio.sleep(0.1 * attempt)
                continue
            if not isinstance(body, dict) or "access_token" not in body:
                raise TsunCloudError(
                    f"Unexpected TSUN cloud login response (HTTP {status})",
                    http_status=status,
                )
            access = body["access_token"]
            if not isinstance(access, str) or not access.strip():
                raise TsunCloudError(
                    f"Unexpected TSUN cloud login response (HTTP {status})",
                    http_status=status,
                )
            refresh = body.get("refresh_token")
            self._access = access
            self._refresh = refresh if isinstance(refresh, str) and refresh else None
            try:
                expires_in = int(body.get("expires_in", 3600))
                if expires_in <= 0:
                    expires_in = 3600
                expires_in = min(expires_in, 31_536_000)
            except (TypeError, ValueError, OverflowError):
                expires_in = 3600
            self._expires = time.time() + expires_in - 300
            return

    async def login(self) -> None:
        await self._token_request(
            {
                "grant_type": "password",
                "username": self._username,
                "password": self._password_hash,
                "client_id": CLIENT_ID,
                "identity_type": 2,
                "system": "TSUN",
            }
        )

    async def _ensure_token(self) -> None:
        async with self._token_lock:
            if self._access and time.time() < self._expires:
                return
            if self._refresh:
                try:
                    await self._token_request(
                        {
                            "grant_type": "refresh_token",
                            "refresh_token": self._refresh,
                            "client_id": CLIENT_ID,
                        }
                    )
                    return
                except (TsunAuthError, TsunCloudError):
                    self._refresh = None
            await self.login()

    async def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        for attempt in (1, 2, 3):
            await self._ensure_token()
            access = self._access
            try:
                async with self._session.request(
                    method,
                    f"{BASE_URL}{path}",
                    headers={
                        "Authorization": f"bearer {access}",
                        "User-Agent": USER_AGENT,
                    },
                    timeout=aiohttp.ClientTimeout(total=REQUEST_TIMEOUT),
                    **kwargs,
                ) as response:
                    if response.status == 401:
                        if self._access == access:
                            self._access = None
                        if attempt < 3:
                            continue
                        raise TsunAuthError("TSUN cloud token was rejected")
                    if response.status == 429 or response.status >= 500:
                        if attempt < 3:
                            await asyncio.sleep(0.1 * attempt)
                            continue
                        raise TsunCloudError(
                            f"TSUN cloud request failed (HTTP {response.status})",
                            http_status=response.status,
                        )
                    if response.status != 200:
                        raise TsunCloudError(
                            f"TSUN cloud request failed (HTTP {response.status})",
                            http_status=response.status,
                        )
                    return await response.json(content_type=None)
            except (TimeoutError, aiohttp.ClientError) as err:
                if attempt < 3:
                    await asyncio.sleep(0.1 * attempt)
                    continue
                raise TsunCloudError(f"Cannot reach the TSUN cloud: {err}") from err
            except ValueError as err:
                raise TsunCloudError("TSUN cloud returned invalid JSON") from err
        raise TsunCloudError("TSUN cloud request failed after retry")

    async def stations(self) -> list[dict[str, Any]]:
        body = {
            "region": {
                "nationId": None,
                "level1": None,
                "level2": None,
                "level3": None,
                "level4": None,
                "level5": None,
            },
            "returnTag": True,
            "powerTypeList": None,
        }
        result = await self._request(
            "POST",
            "/station-s/station/query/list?order.direction=ASC&order.property=name&page=1&size=9999",
            json=body,
        )
        if not isinstance(result, dict):
            return []
        data = result.get("data")
        if not isinstance(data, list):
            return []
        stations: list[dict[str, Any]] = []
        for item in data:
            if not isinstance(item, dict):
                continue
            station = item.get("station")
            if not isinstance(station, dict):
                continue
            try:
                station_id = int(station["id"])
            except (KeyError, TypeError, ValueError):
                continue
            if station_id <= 0:
                continue
            normalized = dict(station)
            normalized["id"] = station_id
            normalized["name"] = str(
                station.get("name") or station.get("stationName") or ""
            )
            stations.append(normalized)
        return stations

    async def current_flow(self, station_id: int) -> dict[str, Any]:
        now = datetime.now()
        result = await self._request(
            "GET",
            f"/station-s/station/statistic/current/flow/{station_id}"
            f"?year={now.year}&month={now.month}&day={now.day}",
        )
        if not isinstance(result, dict):
            return {}
        flow = result.get("stationCurrentDto")
        return flow if isinstance(flow, dict) else {}

    async def devices(self, station_id: int) -> list[dict[str, Any]]:
        result = await self._request(
            "GET",
            f"/station-s/{station_id}/device/common?page=1&size=200",
        )
        if not isinstance(result, dict):
            return []
        data = result.get("data")
        if not isinstance(data, list):
            return []
        return [item for item in data if isinstance(item, dict)]

    async def device_data(self, station_id: int, device_id: int) -> dict[str, Any]:
        """Read real-time values of one cloud device screen."""
        result = await self._request(
            "POST",
            "/device-s/device-monitor/current-data",
            json={
                "language": "en",
                "siteId": str(station_id),
                "deviceId": str(device_id),
                "needRealTimeDataFlag": True,
                "tag": "version",
            },
        )
        return result if isinstance(result, dict) else {}

    async def logger_info(self, device_id: int) -> list[dict[str, Any]]:
        """Read data logger communication details for optional signal entities."""
        result = await self._request(
            "GET",
            f"/device-s/device-monitor/get-communication/{device_id}",
        )
        return result if isinstance(result, list) else []
