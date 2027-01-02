"""Reine Hilfsfunktionen zum Verarbeiten der TSUN-MQTT-Nachrichten.

Dieses Modul hat bewusst keine Abhängigkeit von Home Assistant. Dadurch
lassen sich Topic-Auflösung, Payload-Auswertung und Entitätszuordnung
ohne HA-Laufzeit testen.
"""

from __future__ import annotations

import json
import logging
import math
import re
from dataclasses import dataclass
from typing import Any

from .const import (
    DEFAULT_NODE_ID,
    DEVICE_CLASS_CONNECTIVITY,
    DEVICE_CLASS_ENERGY,
    DEVICE_CLASS_POWER,
    ENTITY_CATEGORY_DIAGNOSTIC,
    LOGGER,
    MAX_NODES,
    MAX_PAYLOAD_DEPTH,
    MAX_PAYLOAD_SIZE,
    PROXY_NODE,
    STATE_CLASS_MEASUREMENT,
    STATE_CLASS_TOTAL,
    STATE_CLASS_TOTAL_INCREASING,
    TOPIC_PREFIX,
    UNIT_COUNT,
    UNIT_KILO_WATT_HOUR,
    UNIT_WATT,
)

_LOGGER = logging.getLogger(LOGGER)


@dataclass(frozen=True)
class EntitySpec:
    """Beschreibung einer Entität, die aus Proxy-MQTT-Daten gespeist wird."""

    keys: tuple[str, ...]
    platform: str
    suffix: str
    name: str
    unit: str | None = None
    device_class: str | None = None
    state_class: str | None = None
    entity_category: str | None = None
    icon: str | None = None
    command: str | None = None
    options: tuple[str, ...] = ()
    min_value: float | None = None
    max_value: float | None = None
    # Leer = jede Topic-Gruppe. Eingeschränkte Gruppen verhindern, dass
    # verschachtelte PV-Werte die Wechselrichter-Summen überschreiben.
    groups: tuple[str, ...] = ()


ENTITY_SPECS: tuple[EntitySpec, ...] = (
    EntitySpec(
        ("Rated_Power", "rated_power"),
        "sensor",
        "rated_power",
        "Nennleistung",
        unit=UNIT_WATT,
        device_class=DEVICE_CLASS_POWER,
        state_class=STATE_CLASS_MEASUREMENT,
        groups=("inverter",),
    ),
    EntitySpec(
        ("Daily_Generation", "total_generation_today"),
        "sensor",
        "total_generation_today",
        "Tageserzeugung",
        unit=UNIT_KILO_WATT_HOUR,
        device_class=DEVICE_CLASS_ENERGY,
        state_class=STATE_CLASS_TOTAL_INCREASING,
        groups=("total",),
    ),
    EntitySpec(
        ("Total_Generation", "total_generation_total"),
        "sensor",
        "total_generation_total",
        "Gesamterzeugung",
        unit=UNIT_KILO_WATT_HOUR,
        device_class=DEVICE_CLASS_ENERGY,
        state_class=STATE_CLASS_TOTAL_INCREASING,
        groups=("total",),
    ),
    EntitySpec(
        ("SW_Exception", "sw_exception"),
        "sensor",
        "sw_exception",
        "Softwarefehler",
        unit=UNIT_COUNT,
        state_class=STATE_CLASS_MEASUREMENT,
        entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
        groups=("proxy",),
    ),
    EntitySpec(
        ("AT_Command_Blocked", "at_command_blocked"),
        "sensor",
        "at_command_blocked",
        "Blockierte AT-Befehle",
        unit=UNIT_COUNT,
        state_class=STATE_CLASS_MEASUREMENT,
        entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
        groups=("proxy",),
    ),
    EntitySpec(
        ("mqtt_published",),
        "sensor",
        "mqtt_published",
        "MQTT-Nachrichten gesendet",
        unit=UNIT_COUNT,
        state_class=STATE_CLASS_MEASUREMENT,
        entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
    ),
    EntitySpec(
        ("mqtt_received",),
        "sensor",
        "mqtt_received",
        "MQTT-Nachrichten empfangen",
        unit=UNIT_COUNT,
        state_class=STATE_CLASS_MEASUREMENT,
        entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
    ),
    EntitySpec(
        ("online",),
        "binary_sensor",
        "online",
        "Online",
        device_class=DEVICE_CLASS_CONNECTIVITY,
    ),
    EntitySpec(
        (),
        "update",
        "update",
        "Update",
    ),
    EntitySpec(
        ("pv_power",),
        "sensor",
        "pv_power",
        "PV-Leistung",
        unit=UNIT_WATT,
        device_class=DEVICE_CLASS_POWER,
        state_class=STATE_CLASS_MEASUREMENT,
    ),
    EntitySpec(
        ("pv_today",),
        "sensor",
        "pv_today",
        "PV-Tagesertrag",
        unit=UNIT_KILO_WATT_HOUR,
        device_class=DEVICE_CLASS_ENERGY,
        state_class=STATE_CLASS_TOTAL_INCREASING,
    ),
    EntitySpec(
        ("pv_month",),
        "sensor",
        "pv_month",
        "PV-Monatsertrag",
        unit=UNIT_KILO_WATT_HOUR,
        device_class=DEVICE_CLASS_ENERGY,
        state_class=STATE_CLASS_TOTAL_INCREASING,
    ),
    EntitySpec(
        ("pv_year",),
        "sensor",
        "pv_year",
        "PV-Jahesertrag",
        unit=UNIT_KILO_WATT_HOUR,
        device_class=DEVICE_CLASS_ENERGY,
        state_class=STATE_CLASS_TOTAL_INCREASING,
    ),
    EntitySpec(
        ("pv_total",),
        "sensor",
        "pv_total",
        "PV-Gesamtertrag",
        unit=UNIT_KILO_WATT_HOUR,
        device_class=DEVICE_CLASS_ENERGY,
        state_class=STATE_CLASS_TOTAL_INCREASING,
    ),
    EntitySpec(
        ("battery_soc",),
        "sensor",
        "battery_soc",
        "Batterieladestand",
        unit="%",
        device_class="battery",
        state_class=STATE_CLASS_MEASUREMENT,
    ),
    EntitySpec(
        ("battery_power",),
        "sensor",
        "battery_power",
        "Batterieleistung",
        unit=UNIT_WATT,
        device_class=DEVICE_CLASS_POWER,
        state_class=STATE_CLASS_MEASUREMENT,
    ),
    EntitySpec(
        ("remaining_energy",),
        "sensor",
        "remaining_energy",
        "Verbleibende Batterieenergie",
        unit=UNIT_KILO_WATT_HOUR,
        device_class=DEVICE_CLASS_ENERGY,
        state_class=STATE_CLASS_TOTAL,
    ),
    EntitySpec(
        ("use_power",),
        "sensor",
        "use_power",
        "Hausverbrauch",
        unit=UNIT_WATT,
        device_class=DEVICE_CLASS_POWER,
        state_class=STATE_CLASS_MEASUREMENT,
    ),
    EntitySpec(
        ("grid_power",),
        "sensor",
        "grid_power",
        "Netzleistung",
        unit=UNIT_WATT,
        device_class=DEVICE_CLASS_POWER,
        state_class=STATE_CLASS_MEASUREMENT,
    ),
    EntitySpec(
        ("pv1_power",),
        "sensor",
        "pv1_power",
        "MPPT 1 Leistung",
        unit=UNIT_WATT,
        device_class=DEVICE_CLASS_POWER,
        state_class=STATE_CLASS_MEASUREMENT,
    ),
    EntitySpec(
        ("pv1_voltage",),
        "sensor",
        "pv1_voltage",
        "MPPT 1 Spannung",
        unit="V",
        device_class="voltage",
        state_class=STATE_CLASS_MEASUREMENT,
    ),
    EntitySpec(
        ("pv1_current",),
        "sensor",
        "pv1_current",
        "MPPT 1 Strom",
        unit="A",
        device_class="current",
        state_class=STATE_CLASS_MEASUREMENT,
    ),
    EntitySpec(
        ("pv1_today",),
        "sensor",
        "pv1_today",
        "MPPT 1 Tagesertrag",
        unit=UNIT_KILO_WATT_HOUR,
        device_class=DEVICE_CLASS_ENERGY,
        state_class=STATE_CLASS_TOTAL_INCREASING,
    ),
    EntitySpec(
        ("pv1_total",),
        "sensor",
        "pv1_total",
        "MPPT 1 Gesamtertrag",
        unit=UNIT_KILO_WATT_HOUR,
        device_class=DEVICE_CLASS_ENERGY,
        state_class=STATE_CLASS_TOTAL,
    ),
    EntitySpec(
        ("pv2_power",),
        "sensor",
        "pv2_power",
        "MPPT 2 Leistung",
        unit=UNIT_WATT,
        device_class=DEVICE_CLASS_POWER,
        state_class=STATE_CLASS_MEASUREMENT,
    ),
    EntitySpec(
        ("pv2_voltage",),
        "sensor",
        "pv2_voltage",
        "MPPT 2 Spannung",
        unit="V",
        device_class="voltage",
        state_class=STATE_CLASS_MEASUREMENT,
    ),
    EntitySpec(
        ("pv2_current",),
        "sensor",
        "pv2_current",
        "MPPT 2 Strom",
        unit="A",
        device_class="current",
        state_class=STATE_CLASS_MEASUREMENT,
    ),
    EntitySpec(
        ("pv2_today",),
        "sensor",
        "pv2_today",
        "MPPT 2 Tagesertrag",
        unit=UNIT_KILO_WATT_HOUR,
        device_class=DEVICE_CLASS_ENERGY,
        state_class=STATE_CLASS_TOTAL_INCREASING,
    ),
    EntitySpec(
        ("pv2_total",),
        "sensor",
        "pv2_total",
        "MPPT 2 Gesamtertrag",
        unit=UNIT_KILO_WATT_HOUR,
        device_class=DEVICE_CLASS_ENERGY,
        state_class=STATE_CLASS_TOTAL,
    ),
    EntitySpec(
        ("temperature",),
        "sensor",
        "temperature",
        "PV-Eingangstemperatur",
        unit="°C",
        device_class="temperature",
        state_class=STATE_CLASS_MEASUREMENT,
    ),
    EntitySpec(
        ("output_voltage",),
        "sensor",
        "output_voltage",
        "Ausgangsspannung",
        unit="V",
        device_class="voltage",
        state_class=STATE_CLASS_MEASUREMENT,
    ),
    EntitySpec(
        ("output_current",),
        "sensor",
        "output_current",
        "Ausgangsstrom",
        unit="A",
        device_class="current",
        state_class=STATE_CLASS_MEASUREMENT,
    ),
    EntitySpec(
        ("firmware",),
        "sensor",
        "firmware",
        "Firmware",
        entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
    ),
    EntitySpec(
        ("work_mode",),
        "sensor",
        "work_mode",
        "Arbeitsmodus",
        entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
    ),
    EntitySpec(
        ("output_state",),
        "sensor",
        "output_state",
        "Ausgangszustand",
        entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
    ),
    EntitySpec(
        ("logger_signal",),
        "sensor",
        "logger_signal",
        "Logger-Signal",
        state_class=STATE_CLASS_MEASUREMENT,
        entity_category=ENTITY_CATEGORY_DIAGNOSTIC,
    ),
)

CLOUD_SENSOR_SUFFIXES = frozenset(
    {
        "rated_power",
        "pv_power",
        "pv_today",
        "pv_month",
        "pv_year",
        "pv_total",
        "battery_soc",
        "battery_power",
        "remaining_energy",
        "use_power",
        "grid_power",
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
        "output_voltage",
        "output_current",
        "firmware",
        "work_mode",
        "output_state",
        "logger_signal",
    }
)

# Sensors available from both the cloud API and the local MQTT proxy.
SHARED_SENSOR_SUFFIXES = frozenset({"rated_power"})
CLOUD_ONLY_SENSOR_SUFFIXES = CLOUD_SENSOR_SUFFIXES - SHARED_SENSOR_SUFFIXES

_SPEC_BY_KEY: dict[str, EntitySpec] = {
    key: spec for spec in ENTITY_SPECS for key in spec.keys
}

_INVALID_ENTITY_CHARS = re.compile(r"[^a-z0-9_]+")


def sanitize(value: str) -> str:
    """Wandelt einen Namen in einen HA-Entitätsschlüssel um."""
    return _INVALID_ENTITY_CHARS.sub("_", value.strip().lower()).strip("_")


def parse_topic(topic: str, prefix: str = TOPIC_PREFIX) -> tuple[str, str] | None:
    """Liefert ``(node_id, gruppe)`` für einen Proxy-Topic zurück.

    Sowohl ``tsun/<node>/<gruppe>`` als auch das ältere Format
    ``tsun//<node>//<gruppe>`` werden akzeptiert.
    """
    parts = [part for part in topic.split("/") if part]
    if len(parts) < 3 or parts[0] != prefix:
        return None
    return parts[1], "/".join(parts[2:])


def _flatten(value: Any, target: dict[str, Any], depth: int = 0) -> None:
    """Legt verschachtelte JSON-Objekte flach auf oberste Schlüssel.

    Die Tiefe ist begrenzt: eine fremde, extrem verschachtelte Payload auf
    `tsun/#` darf die CPU nicht binden (A-34).
    """
    if not isinstance(value, dict) or depth >= MAX_PAYLOAD_DEPTH:
        return
    for key, item in value.items():
        if isinstance(item, dict):
            _flatten(item, target, depth + 1)
        else:
            target[str(key)] = item


def extract_values(payload: bytes | bytearray | str) -> dict[str, Any]:
    """Wandelt eine MQTT-Nachricht in flache Messwerte um.

    Der Proxy sendet JSON-Objekte, teils verschachtelt (z. B.
    ``{"pv1": {"Daily_Generation": 1.2}}``). Reine Zahlen landen unter
    ``value``. Welche Werte übernommen werden, entscheidet ``spec_for_key``
    anhand der Topic-Gruppe.
    """
    if isinstance(payload, (bytes, bytearray)):
        if len(payload) > MAX_PAYLOAD_SIZE:
            _LOGGER.warning("MQTT-Payload wird wegen Größe ignoriert")
            return {}
        text = payload.decode("utf-8", errors="replace")
    else:
        if len(payload.encode("utf-8")) > MAX_PAYLOAD_SIZE:
            _LOGGER.warning("MQTT-Payload wird wegen Größe ignoriert")
            return {}
        text = payload

    text = text.strip()
    if not text:
        return {}

    try:
        decoded = json.loads(text)
    except (ValueError, TypeError):
        return {"value": text}

    if isinstance(decoded, dict):
        values: dict[str, Any] = {}
        _flatten(decoded, values)
        return values
    return {"value": decoded}


def spec_for_key(key: str, group: str | None = None) -> EntitySpec | None:
    """Findet die Entitätsdefinition zu einem Messwert-Schlüssel.

    Ist ``group`` angegeben, werden nur Entitäten akzeptiert, die für diese
    Topic-Gruppe vorgesehen sind. So können ``pv1.Daily_Generation`` und
    ``total.Daily_Generation`` nicht dieselbe Entität überschreiben.
    """
    spec = _SPEC_BY_KEY.get(key)
    if spec is None:
        return None
    if group is not None and spec.groups and group not in spec.groups:
        return None
    return spec


def discovered_nodes(
    data: dict[str, dict[str, Any]] | None, configured_node: str | None = None
) -> set[str]:
    """Liefert erkannte Knoten aus MQTT-Daten und optional einen Legacy-Knoten.

    Neue Einträge enthalten keine Knoten-ID: Die Knoten ergeben sich aus den
    verarbeiteten MQTT-Nachrichten. Bestehende Einträge mit einer eigenen
    Knoten-ID behalten ihr Verhalten; der alte Standardwert `inverter` wird
    ignoriert, damit kein Platzhaltergerät entsteht.
    """
    nodes = {str(node) for node in (data or {}) if node}
    configured = (
        configured_node
        if configured_node and configured_node != DEFAULT_NODE_ID
        else None
    )
    if configured:
        nodes.add(configured)
    if len(nodes) <= MAX_NODES:
        return nodes

    # Der konfigurierte Knoten hat Vorrang; danach alphabetisch, damit das
    # Ergebnis deterministisch bleibt. Bestehende Knoten werden nie entfernt,
    # sondern nur die Erzeugung weiterer Entitäten begrenzt (A-33).
    ordered = sorted(nodes)
    if configured and configured in nodes:
        others = [node for node in ordered if node != configured][: MAX_NODES - 1]
        return {configured, *others}
    _LOGGER.warning(
        "Mehr als %s Knoten auf %s/# erkannt; nur die ersten werden übernommen",
        MAX_NODES,
        TOPIC_PREFIX,
    )
    return set(ordered[:MAX_NODES])


def specs_for_node(specs: list[EntitySpec], node_id: str) -> list[EntitySpec]:
    """Liefert nur die Entitäten, die für einen Knoten sinnvoll sind.

    Der Upstream veröffentlicht unter `proxy` nur Diagnosewerte. Dort dürfen
    keine Wechselrichter-Summen und keine Steuerungsbefehle erzeugt werden.
    """
    if node_id == PROXY_NODE:
        proxy_counter_suffixes = {"mqtt_published", "mqtt_received"}
        return [
            spec
            for spec in specs
            if PROXY_NODE in spec.groups or spec.suffix in proxy_counter_suffixes
        ]
    return [spec for spec in specs if PROXY_NODE not in spec.groups]


def unique_id(entry_id: str, node_id: str, spec: EntitySpec) -> str:
    """Baut eine stabile eindeutige ID für eine Entität."""
    return sanitize(f"{entry_id}_{node_id}_{spec.suffix}")


def device_info(node_id: str, manufacturer: str, model: str) -> dict[str, Any]:
    """Liefert die Geräteinformation für Home Assistant."""
    return {
        "identifiers": {(TOPIC_PREFIX, sanitize(node_id))},
        "manufacturer": manufacturer,
        "model": model,
        "name": f"TSUN {node_id}",
    }


def format_state(value: Any, spec: EntitySpec) -> str | int | float | None:
    """Normalisiert einen Messwert auf den nativen Zustand im Koordinator.

    Numerische Sensoren liefern echte Zahlen statt Strings. Home Assistant
    erzeugt zwar auch aus numerischen Strings Statistiken, verliert dabei
    aber den Typvertrag und die Präzision (``f"{value:g}"`` begrenzt auf
    sechs signifikante Stellen). Binärsensoren bleiben bei ``on``/``off``.
    """
    if value is None or isinstance(value, (dict, list)):
        return None
    if spec.platform == "binary_sensor":
        if isinstance(value, bool):
            return "on" if value else "off"
        text = str(value).strip().lower()
        if text in {"1", "true", "online", "on", "yes"}:
            return "on"
        if text in {"0", "false", "offline", "off", "no"}:
            return "off"
        return None
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, int):
        try:
            finite = math.isfinite(float(value))
        except (OverflowError, ValueError):
            return None
        return value if finite else None
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    text = str(value).strip()
    if not text:
        return None
    if spec.platform == "sensor":
        try:
            number = float(text)
        except (ValueError, OverflowError):
            if spec.unit or spec.device_class:
                return None
            return text
        if not math.isfinite(number):
            return None
        return int(number) if number.is_integer() else number
    return text
