"""Tests für Topic-Auflösung, Payload und MQTT-Verfügbarkeit im Flow."""

from __future__ import annotations

import asyncio
import inspect
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.helpers.selector import TextSelectorType

from custom_components.tsun.cloud import TsunAuthError, TsunCloudError
from custom_components.tsun.config_flow import TsunConfigFlow, TsunOptionsFlow
from custom_components.tsun.const import (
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


def test_password_fields_use_password_selector() -> None:
    """Login and reauthentication both configure a password selector."""
    from custom_components.tsun.config_flow import PASSWORD_SELECTOR

    assert PASSWORD_SELECTOR.config["type"] == TextSelectorType.PASSWORD
    source = inspect.getsource(TsunConfigFlow)
    assert source.count("vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR") >= 2


def test_mqtt_options_enthalten_kein_at_control() -> None:
    """Nicht bestätigte AT-Steueroptionen werden nicht angeboten."""
    flow = MagicMock()
    flow.config_entry = make_entry(options={CONF_LATEST_VERSION: "0.2.4"})
    asyncio.run(TsunOptionsFlow.async_step_init(flow, None))
    schema = flow.async_show_form.call_args.kwargs["data_schema"]
    keys = {str(key) for key in schema.schema}
    assert "at_rate_limit" not in keys
    assert CONF_LATEST_VERSION not in keys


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
    assert "at_rate_limit" not in keys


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


def test_malformed_station_payload_reaches_no_stations_error() -> None:
    """Malformed station rows must not raise KeyError in setup."""
    flow = _flow()
    flow.hass = MagicMock()
    api = MagicMock()
    api.login = AsyncMock()
    api.stations = AsyncMock(return_value=[{"id": "bad"}, "not-a-dict", {"id": 0}])
    flow.async_show_form.side_effect = lambda step_id, data_schema, **kwargs: {
        "type": "form",
        "step_id": step_id,
        "data_schema": data_schema,
        "errors": kwargs.get("errors", {}),
    }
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
                    CONF_SCAN_INTERVAL: 60,
                },
            )
        )
    assert result["type"] == "form"
    assert result["errors"] == {"base": "no_stations"}


def test_reauth_malformed_station_id_returns_no_stations() -> None:
    """A malformed stored station ID must not raise during reauthentication."""
    entry = make_entry(
        data={
            CONF_DATA_SOURCE: DATA_SOURCE_CLOUD,
            CONF_USERNAME: "test@example.invalid",
            CONF_PASSWORD_HASH: "hash",
            CONF_STATION_ID: "bad",
        },
        options={},
    )
    flow = MagicMock()
    flow.context = {"entry_id": "entry1"}
    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = entry
    flow.async_show_form.side_effect = lambda step_id, data_schema, **kwargs: {
        "type": "form",
        "step_id": step_id,
        "data_schema": data_schema,
        "errors": kwargs.get("errors", {}),
    }

    api = MagicMock()
    api.login = AsyncMock()
    api.stations = AsyncMock(return_value=[{"id": 123456, "name": "Test"}])
    with (
        patch(
            "custom_components.tsun.config_flow.TsunCloudApi",
            return_value=api,
        ),
        patch(
            "custom_components.tsun.config_flow.async_get_clientsession",
            return_value=MagicMock(),
        ),
    ):
        result = asyncio.run(
            TsunConfigFlow.async_step_reauth_confirm(
                flow,
                {CONF_PASSWORD: "synthetic-password"},
            )
        )

    assert result["type"] == "form"
    assert result["errors"] == {"base": "no_stations"}


def test_reconfigure_interval_fallback_clamps_malformed_legacy_value() -> None:
    """Malformed stored intervals cannot crash reconfigure."""
    entry = make_entry(
        data={CONF_DATA_SOURCE: DATA_SOURCE_CLOUD, CONF_STATION_ID: 123},
        options={CONF_SCAN_INTERVAL: "invalid"},
    )
    flow = MagicMock()
    flow.context = {"entry_id": "entry1"}
    flow.hass = MagicMock()
    flow.hass.config_entries.async_get_entry.return_value = entry

    api = MagicMock()
    api.login = AsyncMock()
    api.stations = AsyncMock(return_value=[{"id": 123, "name": "Test"}])
    flow.async_show_form.side_effect = lambda step_id, data_schema, **kwargs: {
        "type": "form",
        "step_id": step_id,
        "data_schema": data_schema,
        "errors": kwargs.get("errors", {}),
    }
    with (
        patch(
            "custom_components.tsun.config_flow.TsunCloudApi",
            return_value=api,
        ),
        patch(
            "custom_components.tsun.config_flow.async_get_clientsession",
            return_value=MagicMock(),
        ),
    ):
        result = asyncio.run(TsunConfigFlow.async_step_reconfigure(flow, None))

    assert result["type"] == "form"
    schema = result["data_schema"]
    assert schema is not None
    key = next(k for k in schema.schema if str(k) == CONF_SCAN_INTERVAL)
    assert key.default() == 60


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


def _reconfigure_flow() -> tuple[MagicMock, MagicMock]:
    """Build a cloud reconfigure flow backed by a mocked config entry."""
    flow = MagicMock()
    flow.context = {"entry_id": "entry-1"}
    flow.hass = MagicMock()
    flow.hass.config_entries.async_reload = AsyncMock()
    flow.async_abort.side_effect = lambda *, reason: {
        "type": "abort",
        "reason": reason,
    }
    flow.async_show_form.side_effect = lambda **kwargs: {
        "type": "form",
        **kwargs,
    }
    entry = make_entry(
        entry_id="entry-1",
        data={
            CONF_DATA_SOURCE: DATA_SOURCE_CLOUD,
            CONF_USERNAME: "test@example.invalid",
            CONF_PASSWORD_HASH: "a" * 64,
            CONF_STATION_ID: 123456,
            CONF_STATION_NAME: "Test Plant",
            CONF_SCAN_INTERVAL: 60,
        },
        options={},
    )
    flow.hass.config_entries.async_get_entry.return_value = entry
    return flow, entry


def _run_reconfigure(
    flow: MagicMock,
    api: MagicMock,
    user_input: dict | None = None,
) -> Any:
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
        return asyncio.run(TsunConfigFlow.async_step_reconfigure(flow, user_input))


def test_reconfigure_aborts_on_invalid_auth() -> None:
    """A rejected cloud login aborts instead of showing a broken form."""
    flow, _ = _reconfigure_flow()
    api = MagicMock()
    api.login = AsyncMock(side_effect=TsunAuthError("denied"))
    api.stations = AsyncMock()

    result = _run_reconfigure(flow, api)

    assert result == {"type": "abort", "reason": "invalid_auth"}
    flow.async_show_form.assert_not_called()


def test_reconfigure_aborts_on_cloud_connection_error() -> None:
    """An unavailable cloud aborts with a clear connection reason."""
    flow, _ = _reconfigure_flow()
    api = MagicMock()
    api.login = AsyncMock(side_effect=TsunCloudError("offline"))
    api.stations = AsyncMock()

    result = _run_reconfigure(flow, api)

    assert result == {"type": "abort", "reason": "cannot_connect"}
    flow.async_show_form.assert_not_called()


def test_reconfigure_aborts_without_stations() -> None:
    """An account without stations aborts instead of omitting the plant field."""
    flow, _ = _reconfigure_flow()
    api = MagicMock()
    api.login = AsyncMock()
    api.stations = AsyncMock(return_value=[])

    result = _run_reconfigure(flow, api)

    assert result == {"type": "abort", "reason": "no_stations"}
    flow.async_show_form.assert_not_called()


def test_reconfigure_submit_without_station_retries_lookup() -> None:
    """A submitted form without a plant retries lookup and shows the form again."""
    flow, _ = _reconfigure_flow()
    api = MagicMock()
    api.login = AsyncMock()
    api.stations = AsyncMock(return_value=[{"id": 123456, "name": "Test Plant"}])

    result = _run_reconfigure(flow, api, {CONF_SCAN_INTERVAL: 30})

    assert result["type"] == "form"
    assert result["step_id"] == "reconfigure"
    keys = {str(key) for key in result["data_schema"].schema}
    assert CONF_STATION_ID in keys
    flow.hass.config_entries.async_update_entry.assert_not_called()
    flow.hass.config_entries.async_reload.assert_not_called()


def test_reconfigure_submit_without_station_aborts_on_auth_error() -> None:
    """A retry triggered by a station-less submit still aborts on login failure."""
    flow, _ = _reconfigure_flow()
    api = MagicMock()
    api.login = AsyncMock(side_effect=TsunAuthError("denied"))
    api.stations = AsyncMock()

    result = _run_reconfigure(flow, api, {CONF_SCAN_INTERVAL: 30})

    assert result == {"type": "abort", "reason": "invalid_auth"}
    flow.async_show_form.assert_not_called()


def test_reconfigure_submit_unknown_station_aborts() -> None:
    """A station missing from the current account aborts with no_stations."""
    flow, _ = _reconfigure_flow()
    api = MagicMock()
    api.login = AsyncMock()
    api.stations = AsyncMock(return_value=[{"id": 654321, "name": "Other Plant"}])

    result = _run_reconfigure(
        flow,
        api,
        {CONF_STATION_ID: 123456, CONF_SCAN_INTERVAL: 30},
    )

    assert result == {"type": "abort", "reason": "no_stations"}
    flow.hass.config_entries.async_update_entry.assert_not_called()


def test_reconfigure_success_updates_station_and_interval() -> None:
    """Choosing a station and interval still persists both values."""
    flow, entry = _reconfigure_flow()
    api = MagicMock()
    api.login = AsyncMock()
    api.stations = AsyncMock(
        return_value=[
            {"id": 123456, "name": "Test Plant"},
            {"id": 654321, "name": "Other Plant"},
        ]
    )

    result = _run_reconfigure(
        flow,
        api,
        {CONF_STATION_ID: 654321, CONF_SCAN_INTERVAL: 30},
    )

    assert result == {"type": "abort", "reason": "reconfigure_successful"}
    flow.hass.config_entries.async_update_entry.assert_called_once_with(
        entry,
        data={
            **entry.data,
            CONF_STATION_ID: 654321,
            CONF_STATION_NAME: "Other Plant",
        },
        options={CONF_SCAN_INTERVAL: 30},
    )
    flow.hass.config_entries.async_reload.assert_awaited_once_with(entry.entry_id)
