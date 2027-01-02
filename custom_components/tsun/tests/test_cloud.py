"""Unit tests for the read-only TSUN Smart cloud client."""

from __future__ import annotations

import asyncio
import hashlib
from typing import cast

import aiohttp

from custom_components.tsun.cloud import (
    TsunAuthError,
    TsunCloudApi,
    TsunCloudError,
    hash_password,
)


class FakeResponse:
    def __init__(self, status: int, body: dict) -> None:
        self.status = status
        self._body = body

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        return None

    async def json(self, content_type=None):
        return self._body


class FakeSession:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, dict | None]] = []
        self._login = True

    def post(self, url: str, **kwargs):
        self.calls.append(("POST", url, kwargs.get("data")))
        if "/oauth2-s/oauth/token" in url:
            if not self._login:
                return FakeResponse(401, {"error": "invalid_grant"})
            return FakeResponse(
                200,
                {
                    "access_token": "TEST_TOKEN",
                    "refresh_token": "TEST_REFRESH",
                    "expires_in": 3600,
                },
            )
        return FakeResponse(200, {"data": []})

    def request(self, method: str, url: str, **kwargs):
        self.calls.append((method, url, kwargs.get("json")))
        if "/station-s/station/query/list" in url:
            return FakeResponse(
                200,
                {
                    "data": [
                        {
                            "station": {
                                "id": 123456,
                                "name": "Test Station",
                                "networkStatus": "NORMAL",
                            }
                        }
                    ]
                },
            )
        if "/statistic/current/flow/" in url:
            return FakeResponse(
                200,
                {
                    "stationCurrentDto": {
                        "generationPower": 10.8,
                        "generationValue": 0.0,
                        "batterySoc": None,
                    }
                },
            )
        if "/device/common" in url:
            return FakeResponse(
                200,
                {
                    "data": [
                        {
                            "deviceSn": "YTESTSERIAL001",
                            "deviceType": 15,
                            "productId": "TEST_PRODUCT",
                            "deviceStatus": 1,
                        },
                        {
                            "deviceSn": "TESTLOGGER001",
                            "deviceType": 18,
                            "productId": "TEST_LOGGER",
                            "deviceStatus": 1,
                        },
                    ]
                },
            )
        return FakeResponse(200, {})


def test_password_hash_is_lowercase_sha256() -> None:
    assert hash_password("pw") == hashlib.sha256(b"pw").hexdigest()


def test_malformed_stations_are_filtered() -> None:
    session = FakeSession()

    def malformed_request(method: str, url: str, **kwargs):
        if "/station-s/station/query/list" in url:
            return FakeResponse(
                200,
                {
                    "data": [
                        {"station": {"id": "bad", "name": "Bad"}},
                        {"station": "not-a-dict"},
                        {"station": {"id": 0, "name": "Zero"}},
                        {"station": {"id": 123456, "name": "Valid"}},
                        {},
                    ]
                },
            )
        return FakeResponse(200, {})

    session.request = malformed_request  # type: ignore[method-assign]
    api = TsunCloudApi(
        cast(aiohttp.ClientSession, session),
        "test@example.invalid",
        "hash",
    )
    asyncio.run(api.login())
    stations = asyncio.run(api.stations())
    assert stations == [{"id": 123456, "name": "Valid"}]


def test_login_and_station_discovery() -> None:
    session = FakeSession()
    api = TsunCloudApi(
        cast(aiohttp.ClientSession, session),
        "test@example.invalid",
        "hash",
    )

    asyncio.run(api.login())
    stations = asyncio.run(api.stations())

    assert stations == [
        {"id": 123456, "name": "Test Station", "networkStatus": "NORMAL"}
    ]


def test_current_flow_and_devices_are_read() -> None:
    session = FakeSession()
    api = TsunCloudApi(
        cast(aiohttp.ClientSession, session),
        "test@example.invalid",
        "hash",
    )
    asyncio.run(api.login())

    flow = asyncio.run(api.current_flow(123456))
    devices = asyncio.run(api.devices(123456))

    assert flow["generationPower"] == 10.8
    assert devices[0]["deviceSn"] == "YTESTSERIAL001"


def test_login_rejects_non_string_access_token() -> None:
    session = FakeSession()

    def malformed_post(url: str, **kwargs):
        return FakeResponse(
            200,
            {"access_token": 123456, "refresh_token": "TEST", "expires_in": 3600},
        )

    session.post = malformed_post  # type: ignore[method-assign]
    api = TsunCloudApi(
        cast(aiohttp.ClientSession, session),
        "test@example.invalid",
        "hash",
    )
    try:
        asyncio.run(api.login())
    except TsunCloudError:
        return
    raise AssertionError("TsunCloudError expected")


def test_login_retries_transient_server_errors() -> None:
    session = FakeSession()
    attempts = 0

    def retrying_post(url: str, **kwargs):
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            return FakeResponse(503, {"error": "unavailable"})
        return FakeResponse(
            200,
            {
                "access_token": "TEST_TOKEN",
                "refresh_token": "TEST_REFRESH",
                "expires_in": 3600,
            },
        )

    session.post = retrying_post  # type: ignore[method-assign]
    api = TsunCloudApi(
        cast(aiohttp.ClientSession, session),
        "test@example.invalid",
        "hash",
    )
    asyncio.run(api.login())
    assert attempts == 3


def test_request_retries_transient_server_errors() -> None:
    session = FakeSession()
    attempts = 0

    def retrying_request(method: str, url: str, **kwargs):
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            return FakeResponse(503, {"error": "unavailable"})
        return FakeResponse(200, {"data": []})

    session.request = retrying_request  # type: ignore[method-assign]
    api = TsunCloudApi(
        cast(aiohttp.ClientSession, session),
        "test@example.invalid",
        "hash",
    )
    asyncio.run(api.login())
    assert asyncio.run(api.devices(123456)) == []
    assert attempts == 3


def test_auth_rejection_is_typed() -> None:
    session = FakeSession()
    session._login = False
    api = TsunCloudApi(
        cast(aiohttp.ClientSession, session),
        "test@example.invalid",
        "hash",
    )
    try:
        asyncio.run(api.login())
    except TsunAuthError:
        return
    raise AssertionError("TsunAuthError expected")
