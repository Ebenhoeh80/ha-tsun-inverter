"""MQTT-Koordinator für die TSUN-Inverter-Integration."""

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from datetime import timedelta
from typing import Any

from homeassistant.components import mqtt
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import (
    ConfigEntryAuthFailed,
    ConfigEntryNotReady,
    HomeAssistantError,
)
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .cloud import TsunAuthError, TsunCloudApi, TsunCloudError
from .const import (
    CONF_DATA_SOURCE,
    CONF_NODE_ID,
    CONF_PASSWORD_HASH,
    CONF_SCAN_INTERVAL,
    CONF_STATION_ID,
    CONF_STATION_NAME,
    CONF_USERNAME,
    DATA_SOURCE_CLOUD,
    DATA_SOURCE_MQTT,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    LOGGER,
    MAX_NODES,
    STALE_TIMEOUT_SECONDS,
    TOPIC_PREFIX,
)
from .parser import (
    discovered_nodes,
    extract_values,
    format_state,
    parse_topic,
    spec_for_key,
)

_LOGGER = logging.getLogger(LOGGER)

DataT = dict[str, dict[str, Any]]


def _cloud_number(value: Any) -> int | float | None:
    """Accept only scalar numeric cloud values, including numeric strings."""
    if value is None or isinstance(value, (bool, dict, list)):
        return None
    if isinstance(value, (int, float)):
        return value
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            number = float(text)
        except ValueError:
            return None
        return int(number) if number.is_integer() else number
    return None


class TsunCoordinator(DataUpdateCoordinator[DataT]):
    """Hält die neuesten Messwerte aller Knoten des Proxys vor."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialisiert den Koordinator ohne Polling-Intervall."""
        source = entry.data.get(CONF_DATA_SOURCE, DATA_SOURCE_MQTT)
        minutes = entry.options.get(
            CONF_SCAN_INTERVAL,
            entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
        )
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=(
                timedelta(minutes=minutes) if source == DATA_SOURCE_CLOUD else None
            ),
        )
        self.entry: ConfigEntry = entry
        self.entry_id = entry.entry_id
        self.configured_node: str | None = entry.data.get(CONF_NODE_ID)
        self.source = source
        self._unsubscribe: Callable[[], None] | None = None
        self._cloud: TsunCloudApi | None = None
        if source == DATA_SOURCE_CLOUD:
            self._cloud = TsunCloudApi(
                async_get_clientsession(hass),
                str(entry.data.get(CONF_USERNAME) or ""),
                str(entry.data.get(CONF_PASSWORD_HASH) or ""),
            )
        self._last_seen: dict[str, float] = {}
        self._last_seen_wall: dict[str, float] = {}

    async def async_setup(self) -> None:
        """Set up the MQTT proxy or TSUN Smart cloud source."""
        if getattr(self, "source", DATA_SOURCE_MQTT) == DATA_SOURCE_CLOUD:
            try:
                await self._cloud_login()
            except TsunAuthError as err:
                raise ConfigEntryAuthFailed(str(err)) from err
            except TsunCloudError as err:
                raise ConfigEntryNotReady(str(err)) from err
            return

        if not await mqtt.async_wait_for_mqtt_client(self.hass):
            raise ConfigEntryNotReady("MQTT-Client nicht verfügbar")
        self._unsubscribe = await mqtt.async_subscribe(
            self.hass,
            f"{TOPIC_PREFIX}/#",
            self._handle_message,
        )
        _LOGGER.debug("Abonniert: %s/#", TOPIC_PREFIX)

    async def _cloud_login(self) -> None:
        """Log in to the TSUN Smart cloud and check that one station is visible."""
        if self._cloud is None:
            raise ConfigEntryNotReady("TSUN-Cloud-Client fehlt")
        await self._cloud.login()
        stations = await self._cloud.stations()
        station_id = self.entry.data.get(CONF_STATION_ID)
        if not stations:
            raise ConfigEntryNotReady("Keine TSUN-Anlage im Konto gefunden")
        if station_id is None:
            station_id = int(stations[0]["id"])
        if not any(int(station["id"]) == int(station_id) for station in stations):
            raise ConfigEntryNotReady(
                "Die konfigurierte TSUN-Anlage ist nicht verfügbar"
            )

    async def _async_update_data(self) -> DataT:
        """MQTT-Push-Daten oder periodischer TSUN-Smart-Cloud-Abruf."""
        if getattr(self, "source", DATA_SOURCE_MQTT) != DATA_SOURCE_CLOUD:
            return self.data if self.data is not None else {}
        if self._cloud is None:
            raise UpdateFailed("TSUN-Cloud-Client fehlt")

        station_id = self.entry.data.get(CONF_STATION_ID)
        try:
            if station_id is None:
                stations = await self._cloud.stations()
                if not stations:
                    raise UpdateFailed("Keine TSUN-Anlage im Konto gefunden")
                station_id = int(stations[0]["id"])

            flow = await self._cloud.current_flow(int(station_id))
            devices = await self._cloud.devices(int(station_id))
        except TsunAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except TsunCloudError as err:
            raise UpdateFailed(str(err)) from err

        inverter_devices = [
            device
            for device in devices
            if str(device.get("deviceSn") or "").startswith("Y")
            or device.get("deviceType") == 15
        ]
        inverter = inverter_devices[0] if inverter_devices else None
        serial = str(inverter.get("deviceSn") or "") if inverter else ""
        node_id = serial if serial.startswith("Y") else f"station_{station_id}"

        network_status = flow.get("networkStatus")
        battery_status = flow.get("batteryStatus")
        battery_power = flow.get("batteryPower")
        values: dict[str, Any] = {
            "station_name": (
                str(self.entry.data.get(CONF_STATION_NAME) or "") or str(node_id)
            ),
            "pv_power": _cloud_number(flow.get("generationPower")),
            "pv_today": _cloud_number(flow.get("generationValue")),
            "pv_month": _cloud_number(flow.get("generationValueMonth")),
            "pv_year": _cloud_number(flow.get("generationValueYear")),
            "pv_total": _cloud_number(flow.get("generationUploadTotal")),
            "battery_soc": _cloud_number(flow.get("batterySoc")),
            "battery_power": _cloud_number(battery_power),
            "battery_status": battery_status,
            "charge_today": _cloud_number(flow.get("chargeValue")),
            "discharge_today": _cloud_number(flow.get("dischargeValue")),
            "charge_total": _cloud_number(flow.get("chargeUploadTotal")),
            "discharge_total": _cloud_number(flow.get("dischargeUploadTotal")),
            "remaining_energy": _cloud_number(flow.get("remainingCapacity")),
            "use_power": _cloud_number(flow.get("usePower")),
            "grid_power": _cloud_number(flow.get("wirePower")),
            "online": (
                network_status
                if isinstance(network_status, bool)
                else (
                    network_status != "ALL_OFFLINE"
                    if isinstance(network_status, str)
                    else None
                )
            ),
        }

        # Unbekannte oder nicht numerische Werte werden nicht als Messwert übernommen.
        values = {key: value for key, value in values.items() if value is not None}
        self._last_seen[node_id] = time.monotonic()
        self._last_seen_wall[node_id] = time.time()
        return {node_id: values}

    @callback
    def new_nodes(self, known: set[str], exclude_proxy: bool = False) -> set[str]:
        """Liefert noch nicht registrierte Knoten, begrenzt und deterministisch.

        Diese gemeinsame Implementierung ersetzt die fünf duplizierten
        Listener in den Plattformen (A-28).
        """
        nodes = discovered_nodes(self.data, self.configured_node)
        if exclude_proxy:
            nodes.discard("proxy")
        return nodes - known

    def last_seen(self, node_id: str) -> float | None:
        """Zeitpunkt der letzten Nachricht eines Knotens (monoton)."""
        return self._last_seen.get(node_id)

    def last_seen_wall(self, node_id: str) -> float | None:
        """Wall-Clock-Zeitpunkt der letzten Nachricht (für Diagnostics)."""
        return self._last_seen_wall.get(node_id)

    def is_stale(self, node_id: str) -> bool:
        """Meldet, ob ein Knoten länger als zulässig keine Nachricht sandte."""
        seen = self._last_seen.get(node_id)
        return seen is None or time.monotonic() - seen > STALE_TIMEOUT_SECONDS

    @callback
    def _handle_message(self, message: Any) -> None:
        """Verarbeitet eine eingehende MQTT-Nachricht."""
        topic = str(message.topic)
        parsed = parse_topic(topic)
        if parsed is None:
            _LOGGER.debug("Ignoriere fremdes Topic: %s", topic)
            return
        node_id, group = parsed

        # Auch Nachrichten ohne bekannte Messwerte gelten als Lebenszeichen
        # (Upstream-Heartbeat 120 s). Damit bleibt ein Knoten verfügbar, solange
        # der Proxy erreichbar ist (A-21).
        self._last_seen[node_id] = time.monotonic()
        self._last_seen_wall[node_id] = time.time()

        existing = self.data or {}
        if node_id not in existing and len(existing) >= MAX_NODES:
            if node_id != self.configured_node:
                _LOGGER.warning(
                    "Knoten %s auf %s/# ignoriert: Maximum von %s erreicht",
                    node_id,
                    TOPIC_PREFIX,
                    MAX_NODES,
                )
                return

        updates: dict[str, Any] = {}
        unknown: set[str] = set()
        for key, raw_value in extract_values(message.payload).items():
            spec = spec_for_key(key, group)
            if spec is None:
                unknown.add(key)
                continue
            state = format_state(raw_value, spec)
            if state is None:
                _LOGGER.debug("Verwerfe Wert für %s/%s: ungültig", node_id, key)
                continue
            updates[spec.suffix] = state

        if not updates:
            if unknown:
                _LOGGER.debug(
                    "Keine bekannten Messwerte in %s (unbekannte Keys: %s)",
                    topic,
                    sorted(unknown)[:10],
                )
            return

        data: DataT = dict(existing)
        values = dict(data.get(node_id, {}))
        values.update(updates)
        data[node_id] = values

        # Nur noch erlaubte Knoten behalten, damit die Obergrenze auch nach
        # einem Neustart mit retains nicht überschritten wird.
        allowed = discovered_nodes(data, self.configured_node)
        self._last_seen = {
            node: seen for node, seen in self._last_seen.items() if node in allowed
        }
        self._last_seen_wall = {
            node: seen for node, seen in self._last_seen_wall.items() if node in allowed
        }
        self.async_set_updated_data(
            {node: data[node] for node in allowed if node in data}
        )

    async def async_unload(self) -> None:
        """Beendet das MQTT-Abonnement."""
        if self._unsubscribe is not None:
            self._unsubscribe()
            self._unsubscribe = None

    async def async_send_command(self, node_id: str, topic: str, value: str) -> bool:
        """Veröffentlicht einen Befehl für einen Knoten.

        QoS 0 und ``retain=False`` sind für Telemetrie-/Steuerbefehle korrekt.
        Bei einem Publish-Fehler wird der Aufrufer informiert, statt den Wert
        optimistisch in der UI zu setzen (A-23).
        """
        try:
            await mqtt.async_publish(
                self.hass,
                f"{TOPIC_PREFIX}/{node_id}/{topic}",
                value,
                retain=False,
            )
        except (HomeAssistantError, ValueError) as err:
            _LOGGER.error(
                "Befehl %s/%s konnte nicht gesendet werden: %s", node_id, topic, err
            )
            return False
        return True
