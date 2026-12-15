"""Tests für Topic-Auflösung, Payload und MQTT-Verfügbarkeit im Flow."""

from __future__ import annotations

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

from custom_components.tsun.config_flow import TsunConfigFlow, TsunOptionsFlow
from custom_components.tsun.const import (
    CONF_AT_RATE_LIMIT,
    CONF_DATA_SOURCE,
    CONF_LATEST_VERSION,
    CONF_PASSWORD,
    CONF_PASSWORD_HASH,
    CONF_SCAN_INTERVAL,
    CONF_STATION_ID,
    CONF_STATION_NAME,
    CONF_USERNAME,
    DATA_SOURCE_CLOUD,
    DATA_SOURCE_MQTT,
)
from custom_components.tsun.parser import extract_values, parse_topic
from custom_components.tsun.tests.helpers import make_entry


def test_parse_topic_upstream_format():
    """Das Standardformat des Proxys wird korrekt zerlegt."""
    assert parse_topic("tsun/inv_1/total") == ("inv_1", "total")
    assert parse_topic("tsun/proxy/proxy") == ("proxy", "proxy")


def test_parse_topic_legacy_format():
    """Das ältere Format mit doppelten Schrägstrichen bleibt lesbar."""
    assert parse_topic("tsun//inv_1//total") == ("inv_1", "total")


def test_parse_topic_ignoriert_andere_prefixe():
    """Discovery- und fremde Topics dürfen nicht verarbeitet werden."""
    assert parse_topic("homeassistant/sensor/tsun/config") is None
    assert parse_topic("tsun") is None


def test_extract_values_json():
    """Proxy-Payloads sind JSON-Objekte mit Messwert-Schlüsseln."""
    assert extract_values(b'{"Daily_Generation": 1.23}') == {"Daily_Generation": 1.23}


def test_extract_values_verschachtelt():
    """Verschachtelte Payloads werden auf oberste Schlüssel abgeflacht."""
    payload = b'{"pv1": {"Daily_Generation": 4.2, "Total_Generation": 10}}'
    assert extract_values(payload) == {
        "Daily_Generation": 4.2,
        "Total_Generation": 10,
    }


def test_extract_values_zahl_und_leer():
    """Alte Zahlen-Payloads landen unter ``value``, leere ergeben nichts."""
    assert extract_values("42.5") == {"value": 42.5}
    assert extract_values("") == {}
    assert extract_values(b"n/a") == {"value": "n/a"}


def test_extract_values_begrenzt_tiefe() -> None:
    """Extrem verschachtelte Payloads werden nicht vollständig abgeflacht."""
    payload = '{"a":' * 30 + '{"Rated_Power":800}' + "}" * 30
    assert extract_values(payload) == {}


def _flow() -> MagicMock:
    """Minimaler Flow-Ersatz: nur die vom Schritt genutzten Methoden."""
    flow = MagicMock()
    flow._async_current_entries.return_value = []
    flow.async_set_unique_id = AsyncMock()
    flow.async_abort.return_value = {"type": "abort", "reason": "mqtt_unavailable"}
    flow.async_create_entry.return_value = {"type": "create_entry", "data": {}}
    return flow


def test_bestaetigung_bricht_ohne_mqtt_ab() -> None:
    """Ohne MQTT-Client gibt es eine klare Meldung statt Setup-Fehler."""
    flow = _flow()
    with patch(
        "custom_components.tsun.config_flow.async_wait_for_mqtt_client",
        new=AsyncMock(return_value=False),
    ):
        result = asyncio.run(TsunConfigFlow.async_step_user(flow, {}))
    assert result["reason"] == "mqtt_unavailable"
    flow.async_abort.assert_called_once_with(reason="mqtt_unavailable")


def test_bestaetigung_erstellt_entry_mit_mqtt() -> None:
    """Mit verfügbarem MQTT-Client bleibt die Einrichtung ein Klick."""
    flow = _flow()
    with patch(
        "custom_components.tsun.config_flow.async_wait_for_mqtt_client",
        new=AsyncMock(return_value=True),
    ):
        result = asyncio.run(TsunConfigFlow.async_step_user(flow, {}))
    assert result["type"] == "create_entry"
    flow.async_create_entry.assert_called_once_with(
        title="TSUN Inverter",
        data={CONF_DATA_SOURCE: DATA_SOURCE_MQTT},
    )


def test_optionen_schreiben_kein_latest_version() -> None:
    """Der Options-Flow darf den Release-Check nicht dauerhaft deaktivieren."""
    flow = MagicMock()
    flow.config_entry = make_entry(options={CONF_LATEST_VERSION: "0.2.4"})
    asyncio.run(TsunOptionsFlow.async_step_init(flow, None))
    schema = flow.async_show_form.call_args.kwargs["data_schema"]
    keys = {str(key) for key in schema.schema}
    assert CONF_AT_RATE_LIMIT in keys
    assert CONF_LATEST_VERSION not in keys


def test_optionen_validieren_bereich() -> None:
    """Der AT-Wert wird in eine Zahl umgewandelt und auf 0..100 begrenzt."""
    flow = MagicMock()
    flow.config_entry = make_entry(options={})
    asyncio.run(TsunOptionsFlow.async_step_init(flow, None))
    schema = flow.async_show_form.call_args.kwargs["data_schema"]
    key = next(k for k in schema.schema if str(k) == CONF_AT_RATE_LIMIT)
    assert schema.schema[key]("30") == 30
    try:
        schema.schema[key](101)
    except Exception:
        pass
    else:
        raise AssertionError("Werte > 100 müssen abgelehnt werden")


def test_cloud_options_enthalten_nur_polling() -> None:
    """Ein Cloud-Eintrag braucht kein MQTT-Steuerelement im Options-Flow."""
    flow = MagicMock()
    flow.config_entry = make_entry(
        data={CONF_DATA_SOURCE: DATA_SOURCE_CLOUD},
        options={},
    )
    asyncio.run(TsunOptionsFlow.async_step_init(flow, None))
    schema = flow.async_show_form.call_args.kwargs["data_schema"]
    keys = {str(key) for key in schema.schema}
    assert CONF_SCAN_INTERVAL in keys
    assert CONF_AT_RATE_LIMIT not in keys


def test_cloud_credentials_erzeugen_entry() -> None:
    """Eine erfolgreiche Cloud-Anmeldung erzeugt einen read-only Eintrag."""
    flow = _flow()
    flow.hass = MagicMock()
    api = MagicMock()
    api.login = AsyncMock()
    api.stations = AsyncMock(return_value=[{"id": 123456, "name": "Test Plant"}])
    with (
        patch(
            "custom_components.tsun.config_flow.async_get_clientsession",
            return_value=MagicMock(),
        ),
        patch(
            "custom_components.tsun.config_flow.TsunCloudApi",
            return_value=api,
        ),
    ):
        result = asyncio.run(
            TsunConfigFlow.async_step_cloud_credentials(
                flow,
                {
                    CONF_USERNAME: "test@example.invalid",
                    CONF_PASSWORD: "synthetic-password",
                    CONF_SCAN_INTERVAL: 10,
                },
            )
        )
    assert result["type"] == "create_entry"
    data = flow.async_create_entry.call_args.kwargs["data"]
    assert data[CONF_DATA_SOURCE] == DATA_SOURCE_CLOUD
    assert data[CONF_USERNAME] == "test@example.invalid"
    assert len(data[CONF_PASSWORD_HASH]) == 64
    assert data[CONF_STATION_ID] == 123456
    assert data[CONF_STATION_NAME] == "Test Plant"
    assert data[CONF_SCAN_INTERVAL] == 10


def test_cloud_scan_interval_validiert_sekundenbereich() -> None:
    """Das Polling akzeptiert 10 bis 180 Sekunden, keine Minutenwerte."""
    from custom_components.tsun.const import (
        MAX_SCAN_INTERVAL,
        MIN_SCAN_INTERVAL,
    )

    flow = MagicMock()
    flow.config_entry = make_entry(
        data={CONF_DATA_SOURCE: DATA_SOURCE_CLOUD},
        options={},
    )
    asyncio.run(TsunOptionsFlow.async_step_init(flow, None))
    schema = flow.async_show_form.call_args.kwargs["data_schema"]
    key = next(k for k in schema.schema if str(k) == CONF_SCAN_INTERVAL)
    validator = schema.schema[key]
    assert validator(MIN_SCAN_INTERVAL) == 10
    assert validator(MAX_SCAN_INTERVAL) == 180


def test_reauth_unknown_entry_bricht_ab() -> None:
    """Eine unbekannte Reauth-ID wird nicht still übernommen."""
    flow = MagicMock()
    flow.context = {"entry_id": "missing"}
    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = None
    flow.async_abort.return_value = {
        "type": "abort",
        "reason": "unknown_entry",
    }
    result = asyncio.run(TsunConfigFlow.async_step_reauth_confirm(flow, None))
    assert result["reason"] == "unknown_entry"


def test_reconfigure_unknown_entry_bricht_ab() -> None:
    """Eine unbekannte Reconfigure-ID wird nicht still übernommen."""
    flow = MagicMock()
    flow.context = {"entry_id": "missing"}
    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = None
    flow.async_abort.return_value = {
        "type": "abort",
        "reason": "unknown_entry",
    }
    result = asyncio.run(TsunConfigFlow.async_step_reconfigure(flow, None))
    assert result["reason"] == "unknown_entry"
