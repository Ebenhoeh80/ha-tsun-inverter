"""MQTT-Koordinator für die TSUN-Inverter-Integration."""

from __future__ import annotations

import hashlib
import logging
import math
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
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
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
from .repairs import async_create_reauth_issue

_LOGGER = logging.getLogger(LOGGER)

DataT = dict[str, dict[str, Any]]


def _cloud_number(value: Any) -> int | float | None:
    """Accept only scalar numeric cloud values, including numeric strings."""
    if value is None or isinstance(value, (bool, dict, list)):
        return None
    if isinstance(value, int):
        try:
            finite = math.isfinite(float(value))
        except (OverflowError, ValueError):
            return None
        return value if finite else None
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            number = float(text)
        except (ValueError, OverflowError):
            return None
        if not math.isfinite(number):
            return None
        return int(number) if number.is_integer() else number
    return None


def _flatten_device_detail(raw: dict[str, Any] | None) -> dict[str, Any]:
    """Flatten verified device-screen fields and drop serial-bearing fields."""
    out: dict[str, Any] = {}
    for category in (raw or {}).get("paramCategoryList") or []:
        if not isinstance(category, dict):
            continue
        for field in category.get("fieldList") or []:
            if not isinstance(field, dict):
                continue
            name = field.get("storageName")
            if not name:
                continue
            upper = str(name).upper()
            if "SN" in upper or "SERIAL" in upper:
                continue
            value = field.get("value")
            if isinstance(value, str):
                text = value.strip()
                if not text:
                    continue
                try:
                    out[str(name)] = float(text)
                except ValueError:
                    out[str(name)] = text
            elif isinstance(value, (int, float)) and not isinstance(value, bool):
                out[str(name)] = value
    return out


class TsunCoordinator(DataUpdateCoordinator[DataT]):
    """Hält die neuesten Messwerte aller Knoten des Proxys vor."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialisiert den Koordinator ohne Polling-Intervall."""
        source = entry.data.get(CONF_DATA_SOURCE, DATA_SOURCE_MQTT)
        try:
            seconds = int(
                entry.options.get(
                    CONF_SCAN_INTERVAL,
                    entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
                )
            )
        except (TypeError, ValueError):
            seconds = DEFAULT_SCAN_INTERVAL
        seconds = max(MIN_SCAN_INTERVAL, min(MAX_SCAN_INTERVAL, seconds))
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=(
                timedelta(seconds=seconds) if source == DATA_SOURCE_CLOUD else None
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
        self._stale_logged: set[str] = set()
        self._devices_cache: list[dict[str, Any]] = []
        self._devices_cache_at = 0.0
        self._logger_cache: int | float | None = None
        self._logger_cache_at = 0.0
        self._logger_cache_by_device: dict[int, int | float | None] = {}
        self._logger_cache_at_by_device: dict[int, float] = {}

    async def async_setup(self) -> None:
        """Set up the MQTT proxy or TSUN Smart cloud source."""
        if getattr(self, "source", DATA_SOURCE_MQTT) == DATA_SOURCE_CLOUD:
            try:
                await self._cloud_login()
            except TsunAuthError as err:
                async_create_reauth_issue(self.hass, self.entry)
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
        valid_stations: list[dict[str, Any]] = []
        for station in stations:
            if not isinstance(station, dict):
                continue
            try:
                station_id_value = int(station["id"])
            except (KeyError, TypeError, ValueError):
                continue
            if station_id_value <= 0:
                continue
            valid_stations.append({**station, "id": station_id_value})
        if not valid_stations:
            raise ConfigEntryNotReady("Keine gültige TSUN-Anlage im Konto gefunden")
        if station_id is None:
            station_id = int(valid_stations[0]["id"])
        else:
            try:
                station_id = int(station_id)
            except (TypeError, ValueError, OverflowError):
                raise ConfigEntryNotReady(
                    "Ungültige konfigurierte TSUN-Anlagen-ID"
                ) from None
        if not any(int(station["id"]) == station_id for station in valid_stations):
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
                valid_stations: list[dict[str, Any]] = []
                for station in stations:
                    if not isinstance(station, dict):
                        continue
                    try:
                        station_id_value = int(station["id"])
                    except (KeyError, TypeError, ValueError):
                        continue
                    if station_id_value > 0:
                        valid_stations.append({**station, "id": station_id_value})
                if not valid_stations:
                    raise UpdateFailed("Keine gültige TSUN-Anlage im Konto gefunden")
                station_id = int(valid_stations[0]["id"])
            else:
                try:
                    station_id = int(station_id)
                except (TypeError, ValueError, OverflowError):
                    raise UpdateFailed(
                        "Ungültige konfigurierte TSUN-Anlagen-ID"
                    ) from None

            flow = await self._cloud.current_flow(int(station_id))
            now_mono = time.monotonic()
            device_cache = getattr(self, "_devices_cache", [])
            device_cache_at = getattr(self, "_devices_cache_at", 0.0)
            if not device_cache or now_mono - device_cache_at >= 300:
                self._devices_cache = await self._cloud.devices(int(station_id))
                self._devices_cache_at = now_mono
            devices = self._devices_cache
        except TsunAuthError as err:
            async_create_reauth_issue(self.hass, self.entry)
            raise ConfigEntryAuthFailed(str(err)) from err
        except TsunCloudError as err:
            raise UpdateFailed(str(err)) from err

        inverter_devices = [
            device
            for device in devices
            if str(device.get("deviceSn") or "").startswith("Y")
            or device.get("deviceType") == 15
        ][:MAX_NODES]

        # Cloud stations can expose multiple inverters. Keep the station fallback
        # for accounts that do not advertise an identified inverter device.
        inverters: list[dict[str, Any] | None] = []
        inverters.extend(inverter_devices)
        if not inverters:
            inverters.append(None)
        if not hasattr(self, "_logger_cache_by_device"):
            self._logger_cache_by_device = {}
        if not hasattr(self, "_logger_cache_at_by_device"):
            self._logger_cache_at_by_device = {}
        result: DataT = {}

        for inverter in inverters:
            serial = str(inverter.get("deviceSn") or "") if inverter else ""
            device_id: int | None = None
            if inverter and inverter.get("deviceId") is not None:
                try:
                    device_id = int(inverter["deviceId"])
                except (TypeError, ValueError, OverflowError):
                    device_id = None

            if serial.startswith("Y"):
                node_id = serial
            elif len(inverter_devices) == 1:
                node_id = f"station_{station_id}"
            elif device_id is not None:
                node_id = f"station_{station_id}_{device_id}"
            else:
                node_id = f"station_{station_id}"

            detail: dict[str, Any] = {}
            logger_signal: int | float | None = None
            if inverter and device_id is not None:
                try:
                    detail = _flatten_device_detail(
                        await self._cloud.device_data(int(station_id), device_id)
                    )
                except TsunAuthError as err:
                    async_create_reauth_issue(self.hass, self.entry)
                    raise ConfigEntryAuthFailed(str(err)) from err
                except (TsunCloudError, TypeError, ValueError):
                    detail = {}
                try:
                    now_mono = time.monotonic()
                    logger_cache_at = getattr(
                        self, "_logger_cache_at_by_device", {}
                    ).get(device_id, 0.0)
                    if now_mono - logger_cache_at >= 300:
                        logger_entries = await self._cloud.logger_info(device_id)
                        logger_signal = None
                        if isinstance(logger_entries, list):
                            for logger_entry in logger_entries:
                                if (
                                    isinstance(logger_entry, dict)
                                    and logger_entry.get("signalIntensity") is not None
                                ):
                                    logger_signal = _cloud_number(
                                        logger_entry.get("signalIntensity")
                                    )
                                    break
                        self._logger_cache_by_device[device_id] = logger_signal
                        self._logger_cache_at_by_device[device_id] = now_mono
                    else:
                        logger_signal = self._logger_cache_by_device.get(device_id)
                except TsunAuthError as err:
                    async_create_reauth_issue(self.hass, self.entry)
                    raise ConfigEntryAuthFailed(str(err)) from err
                except (TsunCloudError, TypeError, ValueError):
                    logger_signal = self._logger_cache_by_device.get(device_id)

            network_status = flow.get("networkStatus")
            values: dict[str, Any] = {
                "station_name": (
                    str(self.entry.data.get(CONF_STATION_NAME) or "") or str(node_id)
                ),
                "pv_power": _cloud_number(flow.get("generationPower")),
                "pv_today": _cloud_number(flow.get("generationValue")),
                "pv_month": _cloud_number(flow.get("generationValueMonth")),
                "pv_year": _cloud_number(flow.get("generationValueYear")),
                "pv_total": _cloud_number(flow.get("generationUploadTotal")),
                "rated_power": _cloud_number(detail.get("P_r1")),
                "pv1_power": _cloud_number(detail.get("DP1")),
                "pv1_voltage": _cloud_number(detail.get("DV1")),
                "pv1_current": _cloud_number(detail.get("DC1")),
                "pv1_today": _cloud_number(detail.get("D_P_G_Pv1")),
                "pv1_total": _cloud_number(detail.get("C_P_G_Pv1")),
                "pv2_power": _cloud_number(detail.get("DP2")),
                "pv2_voltage": _cloud_number(detail.get("DV2")),
                "pv2_current": _cloud_number(detail.get("DC2")),
                "pv2_today": _cloud_number(detail.get("D_P_G_Pv2")),
                "pv2_total": _cloud_number(detail.get("C_P_G_Pv2")),
                "temperature": _cloud_number(detail.get("TEMP_3")),
                "output_voltage": _cloud_number(detail.get("AV1")),
                "output_current": _cloud_number(detail.get("AC1")),
                "firmware": detail.get("1106") or detail.get("DSP_V"),
                "work_mode": detail.get("W_M"),
                "output_state": detail.get("OP1"),
                "logger_signal": logger_signal,
                "charge_today": _cloud_number(flow.get("chargeValue")),
                "discharge_today": _cloud_number(flow.get("dischargeValue")),
                "charge_total": _cloud_number(flow.get("chargeUploadTotal")),
                "discharge_total": _cloud_number(flow.get("dischargeUploadTotal")),
                "online": (
                    network_status
                    if isinstance(network_status, bool)
                    else (
                        True
                        if isinstance(network_status, str)
                        and network_status.upper()
                        in {"NORMAL", "ONLINE", "CONNECTED", "ACTIVE", "PARTIAL"}
                        else False
                        if isinstance(network_status, str)
                        and network_status.upper()
                        in {"ALL_OFFLINE", "OFFLINE", "DISCONNECTED"}
                        else None
                    )
                ),
            }

            battery_soc = _cloud_number(flow.get("batterySoc"))
            if "batterySoc" in flow and battery_soc is not None:
                values["battery_soc"] = battery_soc
            battery_power = _cloud_number(flow.get("batteryPower"))
            if "batteryPower" in flow and battery_power is not None:
                values["battery_power"] = battery_power
            remaining_energy = _cloud_number(flow.get("remainingCapacity"))
            if "remainingCapacity" in flow and remaining_energy is not None:
                values["remaining_energy"] = remaining_energy

            meter_present = detail.get("METER_TYP") not in (None, "")
            if "usePower" in flow:
                use_power = _cloud_number(flow.get("usePower"))
                if use_power is not None:
                    values["use_power"] = use_power
            if meter_present and "wirePower" in flow:
                grid_power = _cloud_number(flow.get("wirePower"))
                if grid_power is not None:
                    values["grid_power"] = grid_power

            # Unbekannte oder nicht numerische Werte werden nicht übernommen.
            values = {key: value for key, value in values.items() if value is not None}
            result[node_id] = values
            self._last_seen[node_id] = time.monotonic()
            self._last_seen_wall[node_id] = time.time()
            self._stale_logged = getattr(self, "_stale_logged", set())
            self._stale_logged.discard(node_id)

        return result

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

    def log_when_stale(self, node_id: str) -> None:
        """Logs stale transitions once without flooding HA logs."""
        stale_logged: set[str] = getattr(self, "_stale_logged", set())
        self._stale_logged = stale_logged
        if not self.is_stale(node_id) or node_id in stale_logged:
            return
        stale_logged.add(node_id)
        entry_id = getattr(getattr(self, "entry", None), "entry_id", "tsun")
        node_label = hashlib.sha256(f"{entry_id}\0{node_id}".encode()).hexdigest()[:12]
        _LOGGER.warning(
            "Knoten node-%s hat seit mehr als %s Sekunden keine Daten geliefert",
            node_label,
            STALE_TIMEOUT_SECONDS,
        )

    @callback
    def _handle_message(self, message: Any) -> None:
        """Verarbeitet eine eingehende MQTT-Nachricht."""
        topic = str(message.topic)
        parsed = parse_topic(topic)
        if parsed is None:
            _LOGGER.debug("Ignoriere fremdes Topic: %s", topic)
            return
        node_id, group = parsed

        existing = self.data or {}
        if (
            node_id not in existing
            and node_id not in self._last_seen
            and len(self._last_seen) >= MAX_NODES
        ):
            _LOGGER.warning(
                "Weiterer Knoten auf %s/# ignoriert: Maximum von %s erreicht",
                TOPIC_PREFIX,
                MAX_NODES,
            )
            return
        if node_id not in existing and len(existing) >= MAX_NODES:
            if node_id != self.configured_node:
                _LOGGER.warning(
                    "Weiterer Knoten auf %s/# ignoriert: Maximum von %s erreicht",
                    TOPIC_PREFIX,
                    MAX_NODES,
                )
                return

        # Auch Nachrichten ohne bekannte Messwerte gelten als Lebenszeichen
        # (Upstream-Heartbeat 120 s). Diese Aufnahme erfolgt erst nach der
        # Obergrenzenprüfung, damit fremde Publisher keine Speicherlisten füllen.
        self._last_seen[node_id] = time.monotonic()
        self._last_seen_wall[node_id] = time.time()
        self._stale_logged = getattr(self, "_stale_logged", set())
        self._stale_logged.discard(node_id)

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
            if node_id in existing or node_id == self.configured_node:
                self.async_set_updated_data(existing)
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
