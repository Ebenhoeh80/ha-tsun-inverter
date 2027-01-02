"""Tests für die Entitätszuordnung der TSUN-Integration (ohne HA-Laufzeit)."""

from typing import cast

from homeassistant.helpers.device_registry import DeviceInfo

from custom_components.tsun.const import DATA_SOURCE_CLOUD, DATA_SOURCE_MQTT
from custom_components.tsun.parser import (
    CLOUD_ONLY_SENSOR_SUFFIXES,
    CLOUD_SENSOR_SUFFIXES,
    ENTITY_SPECS,
    device_info,
    extract_values,
    format_state,
    spec_for_key,
    unique_id,
)
from custom_components.tsun.sensor import TsunSensor, sensor_specs_for_source
from custom_components.tsun.tests.helpers import make_coordinator


def test_entity_specs_decken_alle_proxy_werte_ab():
    """Die relevanten Messwerte des Proxys müssen eine Entität haben."""
    keys = {key for spec in ENTITY_SPECS for key in spec.keys}
    assert {
        "Rated_Power",
        "Daily_Generation",
        "Total_Generation",
        "SW_Exception",
        "AT_Command_Blocked",
    } <= keys


def test_spec_for_key_findet_aliase():
    """Sowohl Upstream- als auch Legacy-Schlüssel werden erkannt."""
    assert spec_for_key("Rated_Power") is not None
    assert spec_for_key("rated_power") is not None
    assert spec_for_key("gibts_nicht") is None


def test_spec_for_key_prueft_topic_gruppe():
    """Gleich lautende Schlüssel werden über die Gruppe unterschieden."""
    assert spec_for_key("Daily_Generation", "total") is not None
    assert spec_for_key("Daily_Generation", "input") is None
    assert spec_for_key("Rated_Power", "inverter") is not None
    assert spec_for_key("Rated_Power", "input") is None
    assert spec_for_key("SW_Exception", "proxy") is not None
    assert spec_for_key("SW_Exception", "total") is None


def test_unique_id_ist_stabil():
    """Eindeutige IDs dürfen sich bei Leerzeichen nicht ändern."""
    spec = spec_for_key("Daily_Generation")
    assert spec is not None
    assert unique_id("entry1", "inv 1", spec) == "entry1_inv_1_total_generation_today"


def test_format_state_numerisch_und_binaer():
    """Zahlen und Binärzustände werden in Koordinator-Werte übersetzt."""
    power = spec_for_key("Rated_Power")
    online = spec_for_key("online")
    assert power is not None
    assert online is not None
    assert format_state(800.0, power) == 800.0
    assert format_state("7.5", power) == 7.5
    assert format_state("800", power) == 800
    assert format_state("n/a", power) is None
    assert isinstance(format_state("7.5", power), float)
    assert format_state(True, online) == "on"
    assert format_state("offline", online) == "off"
    assert format_state(None, power) is None
    assert format_state({"nested": 1}, power) is None


def test_device_info_enthält_identifikator():
    """Geräte müssen über die Knoten-ID zuordenbar sein."""
    info = device_info("inv 1", "TSUN", "TSUN Gen3")
    assert ("tsun", "inv_1") in info["identifiers"]
    assert info["manufacturer"] == "TSUN"


def test_plattformen_sind_vollständig():
    """Alle für HACS relevanten Plattformen müssen Specs haben."""
    platforms = {spec.platform for spec in ENTITY_SPECS}
    assert {"sensor", "binary_sensor", "update"} <= platforms


def test_rated_power_hat_device_class():
    """Nennleistung ist als Leistung semantisch korrekt klassifiziert."""
    power = spec_for_key("Rated_Power")
    assert power is not None
    assert power.device_class == "power"


def test_uebersetzungen_und_icons_sind_vollständig() -> None:
    """Jede Entität braucht einen Namen und ein Icon in den JSON-Dateien."""
    import json
    from pathlib import Path

    base = Path(__file__).resolve().parents[1]
    strings = json.loads((base / "strings.json").read_text(encoding="utf-8"))
    icons = json.loads((base / "icons.json").read_text(encoding="utf-8"))
    for spec in ENTITY_SPECS:
        assert spec.suffix in strings["entity"][spec.platform], spec.suffix
        assert spec.suffix in icons["entity"][spec.platform], spec.suffix
    for language in ("en", "de"):
        data = json.loads(
            (base / "translations" / f"{language}.json").read_text(encoding="utf-8")
        )
        for spec in ENTITY_SPECS:
            assert spec.suffix in data["entity"][spec.platform], spec.suffix


def test_non_finite_numeric_states_are_rejected() -> None:
    """NaN and infinities must not enter sensor state."""
    power = spec_for_key("pv_power")
    assert power is not None
    assert format_state(float("nan"), power) is None
    assert format_state(float("inf"), power) is None
    assert format_state("-inf", power) is None
    assert format_state(10**400, power) is None


def test_oversized_mqtt_payload_is_rejected() -> None:
    """A hostile MQTT payload cannot trigger a large JSON allocation."""
    from custom_components.tsun.const import MAX_PAYLOAD_SIZE

    assert extract_values("x" * (MAX_PAYLOAD_SIZE + 1)) == {}
    assert extract_values(b"x" * (MAX_PAYLOAD_SIZE + 1)) == {}


def test_remaining_energy_uses_valid_energy_state_class() -> None:
    """Remaining battery energy must not use HA's measurement state class."""
    spec = spec_for_key("remaining_energy")
    assert spec is not None
    assert spec.state_class == "total"


def test_device_info_serial_number_uses_dataclass_field() -> None:
    """Serial-number metadata is passed through DeviceInfo constructor fields."""
    coordinator = make_coordinator()
    spec = spec_for_key("pv_power")
    assert spec is not None
    sensor = TsunSensor(coordinator, "entry1", "Y001994E0210012F", spec)
    device_info = cast(DeviceInfo, sensor._attr_device_info)
    assert device_info["serial_number"] == "Y001994E0210012F"


def test_device_info_placeholder_serial_number_is_ignored() -> None:
    """Placeholder node IDs must not become device serial numbers."""
    coordinator = make_coordinator()
    spec = spec_for_key("pv_power")
    assert spec is not None
    sensor = TsunSensor(coordinator, "entry1", "inv_1", spec)
    device_info = cast(DeviceInfo, sensor._attr_device_info)
    assert device_info.get("serial_number") is None


def test_repair_translation_is_present_in_all_languages() -> None:
    """The reauth repair key is present in strings and every shipped language."""
    import json
    from pathlib import Path

    base = Path(__file__).resolve().parents[1]
    for filename in ("strings.json", "translations/en.json", "translations/de.json"):
        data = json.loads((base / filename).read_text(encoding="utf-8"))
        assert "reauth_required" in data["issues"]


def test_cloud_mppt_specs_are_defined() -> None:
    """Both live MPPT channels have voltage, current and generation entities."""
    for suffix in (
        "pv1_power",
        "pv1_voltage",
        "pv1_current",
        "pv1_today",
        "pv1_total",
        "pv2_power",
        "pv2_voltage",
        "pv2_current",
        "pv2_today",
        "pv2_total",
        "temperature",
    ):
        assert suffix in CLOUD_SENSOR_SUFFIXES
        assert spec_for_key(suffix) is not None


def test_rated_power_is_available_for_mqtt_and_cloud() -> None:
    """The shared rated-power sensor must be created for both data sources."""
    mqtt_suffixes = {spec.suffix for spec in sensor_specs_for_source(DATA_SOURCE_MQTT)}
    cloud_suffixes = {
        spec.suffix for spec in sensor_specs_for_source(DATA_SOURCE_CLOUD)
    }

    assert "rated_power" in mqtt_suffixes
    assert "rated_power" in cloud_suffixes


def test_mqtt_source_excludes_only_cloud_only_sensors() -> None:
    """MQTT keeps its proxy sensors and does not gain cloud-only sensors."""
    mqtt_suffixes = {spec.suffix for spec in sensor_specs_for_source(DATA_SOURCE_MQTT)}
    expected_mqtt = {
        spec.suffix
        for spec in ENTITY_SPECS
        if spec.platform == "sensor" and spec.suffix not in CLOUD_ONLY_SENSOR_SUFFIXES
    }

    assert mqtt_suffixes == expected_mqtt
    assert "rated_power" in mqtt_suffixes
    assert "pv_power" not in mqtt_suffixes
    assert "pv_power" in CLOUD_ONLY_SENSOR_SUFFIXES
    assert "total_generation_today" in mqtt_suffixes
    assert "total_generation_total" in mqtt_suffixes


def test_cloud_source_keeps_all_cloud_sensors() -> None:
    """Cloud sensor selection remains unchanged, including rated power."""
    cloud_suffixes = {
        spec.suffix for spec in sensor_specs_for_source(DATA_SOURCE_CLOUD)
    }
    expected_cloud = {
        spec.suffix
        for spec in ENTITY_SPECS
        if spec.platform == "sensor" and spec.suffix in CLOUD_SENSOR_SUFFIXES
    }

    assert cloud_suffixes == expected_cloud
    assert "rated_power" in cloud_suffixes
    assert "pv_power" in cloud_suffixes
