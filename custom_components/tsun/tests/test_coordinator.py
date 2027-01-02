"""Tests für Verarbeitung, Verfügbarkeit und Grenzen des Koordinators."""

from __future__ import annotations

import asyncio
import logging
import time
from datetime import timedelta
from typing import Any, cast
from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady

from custom_components.tsun.cloud import TsunAuthError, TsunCloudApi
from custom_components.tsun.const import (
    CONF_DATA_SOURCE,
    CONF_SCAN_INTERVAL,
    CONF_STATION_ID,
    CONF_STATION_NAME,
    DATA_SOURCE_CLOUD,
)
from custom_components.tsun.coordinator import (
    TsunCoordinator,
    _cloud_number,
    _flatten_device_detail,
)
from custom_components.tsun.tests.helpers import make_coordinator, make_entry


class _Message:
    """Minimaler MQTT-Message-Ersatz."""

    def __init__(self, topic: str, payload: str) -> None:
        self.topic = topic
        self.payload = payload


def _message(topic: str, payload: str) -> Any:
    return _Message(topic, payload)


def test_pv_eingaenge_ueberschreiben_wechselrichter_summen_nicht() -> None:
    """Verschachtelte PV-Werte dürfen nicht als Gesamterzeugung landen."""
    coordinator = make_coordinator(nodes=())
    coordinator._handle_message(
        _message(
            "tsun/inv1/input",
            '{"pv1":{"Daily_Generation":1.2},"pv2":{"Daily_Generation":0.4}}',
        )
    )
    assert coordinator.data == {}

    coordinator._handle_message(
        _message(
            "tsun/inv1/total",
            '{"Daily_Generation":7.5,"Total_Generation":123.4}',
        )
    )
    values = coordinator.data["inv1"]
    assert values["total_generation_today"] == 7.5
    assert values["total_generation_total"] == 123.4
    assert isinstance(values["total_generation_today"], float)


def test_gruppen_sind_fuer_ihre_schluessel_zustaendig() -> None:
    """Nennleistung und Proxy-Zähler kommen aus ihren eigenen Gruppen."""
    coordinator = make_coordinator(nodes=())
    coordinator._handle_message(_message("tsun/inv1/input", '{"Rated_Power":800}'))
    assert coordinator.data == {}

    coordinator._handle_message(_message("tsun/inv1/inverter", '{"Rated_Power":800}'))
    coordinator._handle_message(
        _message("tsun/proxy/proxy", '{"SW_Exception":2,"AT_Command_Blocked":1}')
    )

    inverter = coordinator.data["inv1"]
    proxy = coordinator.data["proxy"]
    assert inverter["rated_power"] == 800
    assert proxy["sw_exception"] == 2
    assert proxy["at_command_blocked"] == 1


def test_alte_topic_formats_funktionieren_weiter() -> None:
    """Das Legacy-Format tsun//node//gruppe bleibt akzeptiert."""
    coordinator = make_coordinator(nodes=())
    coordinator._handle_message(
        _message("tsun//inv 1//total", '{"Daily_Generation":3.5}')
    )
    assert coordinator.data["inv 1"]["total_generation_today"] == 3.5


def test_setup_wartet_auf_mqtt_client() -> None:
    """Ohne MQTT-Client wird der Setup-Versuch später wiederholt."""
    coordinator = make_coordinator()
    with patch(
        "custom_components.tsun.coordinator.mqtt.async_wait_for_mqtt_client",
        new=AsyncMock(return_value=False),
    ):
        try:
            asyncio.run(coordinator.async_setup())
        except ConfigEntryNotReady:
            pass
        else:
            raise AssertionError("ConfigEntryNotReady erwartet")
    assert coordinator._unsubscribe is None


def test_setup_abonniert_erst_nach_mqtt_client() -> None:
    """Das Abonnement startet erst, wenn der Client verfügbar ist."""
    coordinator = make_coordinator()

    def unsubscribe() -> None:
        return None

    with (
        patch(
            "custom_components.tsun.coordinator.mqtt.async_wait_for_mqtt_client",
            new=AsyncMock(return_value=True),
        ),
        patch(
            "custom_components.tsun.coordinator.mqtt.async_subscribe",
            new=AsyncMock(return_value=unsubscribe),
        ) as subscribe,
    ):
        asyncio.run(coordinator.async_setup())
    subscribe.assert_awaited_once()
    assert coordinator._unsubscribe is unsubscribe


def test_heartbeat_hält_knoten_frisch() -> None:
    """Auch Nachrichten ohne Messwerte gelten als Lebenszeichen."""
    coordinator = make_coordinator(nodes=())
    coordinator._handle_message(_message("tsun/inv1/proxy", "{}"))
    assert coordinator.last_seen("inv1") is not None
    assert coordinator.is_stale("inv1") is False


def test_heartbeat_benachrichtigt_verfuegbarkeitslistener() -> None:
    """A heartbeat refreshes entity availability after a stale transition."""
    coordinator = make_coordinator(nodes=("inv1",))
    with patch.object(coordinator, "async_set_updated_data") as updated:
        coordinator._handle_message(_message("tsun/inv1/proxy", "{}"))
    updated.assert_called_once()


def test_heartbeat_unbekannter_knoten_bleibt_obergrenzte() -> None:
    """Heartbeats without values cannot grow last-seen memory beyond MAX_NODES."""
    coordinator = make_coordinator(nodes=())
    for index in range(20):
        coordinator._handle_message(_message(f"tsun/unknown{index:02d}/proxy", "{}"))
    assert len(coordinator._last_seen) <= 16
    assert len(coordinator._last_seen_wall) <= 16


def test_veralteter_knoten_wird_erkannt() -> None:
    """Ohne Nachrichten wird ein Knoten nach dem Timeout als veraltet markiert."""
    coordinator = make_coordinator(nodes=("inv1",))
    coordinator._last_seen["inv1"] = time.monotonic() - 500
    assert coordinator.is_stale("inv1") is True


def test_knoten_obergrenze_greift() -> None:
    """Ein fremder Publisher kann nicht unbegrenzt Entitäten erzeugen."""
    coordinator = make_coordinator(nodes=())
    for index in range(20):
        coordinator._handle_message(
            _message(f"tsun/node{index:02d}/inverter", '{"Rated_Power":800}')
        )
    assert len(coordinator.data) <= 16


def test_ignorierte_knoten_fuegen_keine_last_seen_eintraege_hinzu() -> None:
    """Rejected MQTT nodes must not grow the last-seen dictionaries."""
    coordinator = make_coordinator(nodes=())
    for index in range(20):
        coordinator._handle_message(
            _message(f"tsun/node{index:02d}/inverter", '{"Rated_Power":800}')
        )
    assert len(coordinator._last_seen) <= 16
    assert len(coordinator._last_seen_wall) <= 16


def test_stale_log_does_not_expose_node_id(caplog) -> None:
    """Stale warnings use a pseudonym instead of a Y serial or MQTT node ID."""
    coordinator = make_coordinator(nodes=("YSECRETDEVICE",))
    coordinator._last_seen["YSECRETDEVICE"] = time.monotonic() - 500
    caplog.set_level(logging.WARNING)
    coordinator.log_when_stale("YSECRETDEVICE")
    assert "YSECRETDEVICE" not in caplog.text
    assert "node-" in caplog.text


def test_stale_transition_logs_once() -> None:
    """A stale node creates one warning and recovers without repeated logs."""
    coordinator = make_coordinator(nodes=("inv1",))
    coordinator._last_seen["inv1"] = time.monotonic() - 500
    coordinator.log_when_stale("inv1")
    coordinator.log_when_stale("inv1")
    assert "inv1" in coordinator._stale_logged


def test_konfigurierter_knoten_hat_vorrang() -> None:
    """Der explizit konfigurierte Knoten wird bei der Obergrenze bevorzugt."""
    coordinator = make_coordinator(nodes=(), configured="mein_wechselrichter")
    for index in range(20):
        coordinator._handle_message(
            _message(f"tsun/node{index:02d}/inverter", '{"Rated_Power":800}')
        )
    assert "mein_wechselrichter" in coordinator.new_nodes(set(), exclude_proxy=True)


def test_cloud_update_normalisiert_pv_und_geraet() -> None:
    """Ein Cloud-Poll liefert den Y-Knoten und PV-Leistung als normalisierte Werte."""

    class _Cloud:
        async def current_flow(self, station_id: int) -> dict[str, Any]:
            return {
                "generationPower": 10.9,
                "generationValue": 0.4,
                "generationUploadTotal": 123.4,
                "batterySoc": 80,
                "networkStatus": "NORMAL",
            }

        async def devices(self, station_id: int) -> list[dict[str, Any]]:
            return [
                {
                    "deviceId": 4711,
                    "deviceSn": "YTESTSERIAL001",
                    "deviceType": 15,
                }
            ]

        async def device_data(self, station_id: int, device_id: int) -> dict[str, Any]:
            return {
                "paramCategoryList": [
                    {
                        "fieldList": [
                            {"storageName": "P_r1", "value": "800"},
                            {"storageName": "DV1", "value": "48.90"},
                            {"storageName": "DC1", "value": "0.00"},
                            {"storageName": "DP1", "value": "0.20"},
                            {"storageName": "D_P_G_Pv1", "value": "0.00"},
                            {"storageName": "C_P_G_Pv1", "value": "0.00"},
                            {"storageName": "DV2", "value": "48.90"},
                            {"storageName": "DC2", "value": "0.00"},
                            {"storageName": "DP2", "value": "0.00"},
                            {"storageName": "D_P_G_Pv2", "value": "0.02"},
                            {"storageName": "C_P_G_Pv2", "value": "0.04"},
                            {"storageName": "TEMP_3", "value": "14.00"},
                        ]
                    }
                ]
            }

        async def logger_info(self, device_id: int) -> list[dict[str, Any]]:
            return []

    coordinator = make_coordinator(nodes=())
    coordinator.source = DATA_SOURCE_CLOUD
    coordinator.entry = make_entry(
        data={
            CONF_DATA_SOURCE: DATA_SOURCE_CLOUD,
            CONF_STATION_ID: 123456,
            CONF_STATION_NAME: "Test Plant",
        }
    )
    coordinator._cloud = cast(TsunCloudApi, _Cloud())

    data = asyncio.run(coordinator._async_update_data())

    assert data["YTESTSERIAL001"] == {
        "station_name": "Test Plant",
        "pv_power": 10.9,
        "pv_today": 0.4,
        "pv_total": 123.4,
        "battery_soc": 80,
        "rated_power": 800,
        "pv1_power": 0.2,
        "pv1_voltage": 48.9,
        "pv1_current": 0,
        "pv1_today": 0,
        "pv1_total": 0,
        "pv2_power": 0,
        "pv2_voltage": 48.9,
        "pv2_current": 0,
        "pv2_today": 0.02,
        "pv2_total": 0.04,
        "temperature": 14,
        "online": True,
    }
    assert coordinator.last_seen("YTESTSERIAL001") is not None


def test_cloud_unknown_network_status_is_not_assumed_online() -> None:
    """Only known positive/negative status values set online."""

    class _Cloud:
        async def current_flow(self, station_id: int) -> dict[str, Any]:
            return {"networkStatus": "UNVERIFIED_STATUS", "generationPower": 10}

        async def devices(self, station_id: int) -> list[dict[str, Any]]:
            return [{"deviceId": 4711, "deviceSn": "YTESTSERIAL001", "deviceType": 15}]

        async def device_data(self, station_id: int, device_id: int) -> dict[str, Any]:
            return {}

        async def logger_info(self, device_id: int) -> list[dict[str, Any]]:
            return []

    coordinator = make_coordinator(nodes=())
    coordinator.source = DATA_SOURCE_CLOUD
    coordinator.entry = make_entry(
        data={CONF_DATA_SOURCE: DATA_SOURCE_CLOUD, CONF_STATION_ID: 123456}
    )
    coordinator._cloud = cast(TsunCloudApi, _Cloud())
    data = asyncio.run(coordinator._async_update_data())
    assert data["YTESTSERIAL001"].get("online") is None


def test_cloud_multiple_inverters_create_separate_nodes() -> None:
    """Multiple Y devices from one plant must remain separate cloud nodes."""

    class _Cloud:
        async def current_flow(self, station_id: int) -> dict[str, Any]:
            return {"networkStatus": "NORMAL", "generationPower": 10}

        async def devices(self, station_id: int) -> list[dict[str, Any]]:
            return [
                {"deviceId": 4711, "deviceSn": "YTESTSERIAL001", "deviceType": 15},
                {"deviceId": 4712, "deviceSn": "YTESTSERIAL002", "deviceType": 15},
            ]

        async def device_data(self, station_id: int, device_id: int) -> dict[str, Any]:
            rated = 800 if device_id == 4711 else 600
            return {
                "paramCategoryList": [
                    {"fieldList": [{"storageName": "P_r1", "value": str(rated)}]}
                ]
            }

        async def logger_info(self, device_id: int) -> list[dict[str, Any]]:
            return []

    coordinator = make_coordinator(nodes=())
    coordinator.source = DATA_SOURCE_CLOUD
    coordinator.entry = make_entry(
        data={CONF_DATA_SOURCE: DATA_SOURCE_CLOUD, CONF_STATION_ID: 123456}
    )
    coordinator._cloud = cast(TsunCloudApi, _Cloud())

    data = asyncio.run(coordinator._async_update_data())

    assert set(data) == {"YTESTSERIAL001", "YTESTSERIAL002"}
    assert data["YTESTSERIAL001"]["rated_power"] == 800
    assert data["YTESTSERIAL002"]["rated_power"] == 600


def test_cloud_inverter_count_is_capped() -> None:
    """A malformed cloud device list cannot create unbounded coordinator nodes."""

    class _Cloud:
        async def current_flow(self, station_id: int) -> dict[str, Any]:
            return {"networkStatus": "NORMAL", "generationPower": 10}

        async def devices(self, station_id: int) -> list[dict[str, Any]]:
            return [
                {
                    "deviceId": 4700 + index,
                    "deviceSn": f"YTESTSERIAL{index:03d}",
                    "deviceType": 15,
                }
                for index in range(40)
            ]

        async def device_data(self, station_id: int, device_id: int) -> dict[str, Any]:
            return {}

        async def logger_info(self, device_id: int) -> list[dict[str, Any]]:
            return []

    coordinator = make_coordinator(nodes=())
    coordinator.source = DATA_SOURCE_CLOUD
    coordinator.entry = make_entry(
        data={CONF_DATA_SOURCE: DATA_SOURCE_CLOUD, CONF_STATION_ID: 123456}
    )
    coordinator._cloud = cast(TsunCloudApi, _Cloud())

    data = asyncio.run(coordinator._async_update_data())

    assert len(data) == 16


def test_cloud_detail_auth_error_starts_reauth() -> None:
    """A rejected token from a detail endpoint must trigger reauthentication."""

    class _Cloud:
        async def current_flow(self, station_id: int) -> dict[str, Any]:
            return {"networkStatus": "NORMAL", "generationPower": 10}

        async def devices(self, station_id: int) -> list[dict[str, Any]]:
            return [{"deviceId": 4711, "deviceSn": "YTESTSERIAL001", "deviceType": 15}]

        async def device_data(self, station_id: int, device_id: int) -> dict[str, Any]:
            raise TsunAuthError("expired")

        async def logger_info(self, device_id: int) -> list[dict[str, Any]]:
            return []

    coordinator = make_coordinator(nodes=())
    coordinator.source = DATA_SOURCE_CLOUD
    coordinator.entry = make_entry(
        data={CONF_DATA_SOURCE: DATA_SOURCE_CLOUD, CONF_STATION_ID: 123456}
    )
    coordinator._cloud = cast(TsunCloudApi, _Cloud())

    try:
        asyncio.run(coordinator._async_update_data())
    except ConfigEntryAuthFailed:
        return
    raise AssertionError("ConfigEntryAuthFailed expected")


def test_cloud_number_accepts_only_scalar_numbers() -> None:
    """Unbekannte Listen/Objekte und nicht-numerische Strings werden verworfen."""
    assert _cloud_number("10.5") == 10.5
    assert _cloud_number("12") == 12
    assert _cloud_number({"value": 1}) is None
    assert _cloud_number([1, 2]) is None
    assert _cloud_number("n/a") is None
    assert _cloud_number(True) is None
    assert _cloud_number(10**400) is None


def test_flatten_device_detail_maps_verified_mppt_fields() -> None:
    """Live-verifizierte MPPT-Felder werden ohne Seriennummern geflattet."""
    raw = {
        "paramCategoryList": [
            {
                "fieldList": [
                    {"storageName": "DV1", "value": "48.90"},
                    {"storageName": "DC1", "value": "0.00"},
                    {"storageName": "DP1", "value": "0.20"},
                    {"storageName": "D_P_G_Pv1", "value": "0.00"},
                    {"storageName": "C_P_G_Pv1", "value": "0.00"},
                    {"storageName": "DV2", "value": "48.90"},
                    {"storageName": "DC2", "value": "0.00"},
                    {"storageName": "DP2", "value": "0.00"},
                    {"storageName": "D_P_G_Pv2", "value": "0.02"},
                    {"storageName": "C_P_G_Pv2", "value": "0.04"},
                    {"storageName": "SN1", "value": "TESTSERIAL"},
                ]
            }
        ]
    }
    detail = _flatten_device_detail(raw)
    assert detail["DV1"] == 48.9
    assert detail["DP1"] == 0.2
    assert detail["C_P_G_Pv2"] == 0.04
    assert "SN1" not in detail


def test_cloud_scan_interval_fallback_uses_entry_data() -> None:
    """Die initial gewählte Abfragezeit hat Vorrang vor dem 60-Sekunden-Default."""
    entry = make_entry(
        data={
            CONF_DATA_SOURCE: DATA_SOURCE_CLOUD,
            CONF_SCAN_INTERVAL: 10,
        },
        options={},
    )
    with patch(
        "custom_components.tsun.coordinator.async_get_clientsession",
        return_value=MagicMock(),
    ):
        coordinator = TsunCoordinator(MagicMock(), entry)
    assert coordinator.update_interval == timedelta(seconds=10)


def test_cloud_scan_interval_is_clamped() -> None:
    """Unerlaubte alte oder manuell gesetzte Intervallwerte werden begrenzt."""
    for stored, expected in ((5, 10), (181, 180), ("invalid", 60)):
        entry = make_entry(
            data={
                CONF_DATA_SOURCE: DATA_SOURCE_CLOUD,
                CONF_SCAN_INTERVAL: stored,
            },
            options={},
        )
        with patch(
            "custom_components.tsun.coordinator.async_get_clientsession",
            return_value=MagicMock(),
        ):
            coordinator = TsunCoordinator(MagicMock(), entry)
        assert coordinator.update_interval == timedelta(seconds=expected)
