"""Konfigurationsablauf für die TSUN-Inverter-Integration."""

from __future__ import annotations

from typing import Any

try:  # HA >= 2026.11
    import probatio as vol
except ImportError:  # pragma: no cover - HA 2024.11 ... 2026.10
    # Ältere HA-Versionen erwarten voluptuous-Schemas in `data_entry_flow`.
    import voluptuous as vol  # type: ignore[no-redef]

from homeassistant import config_entries
from homeassistant.components.mqtt import async_wait_for_mqtt_client
from homeassistant.config_entries import ConfigFlowResult
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .cloud import TsunAuthError, TsunCloudApi, TsunCloudError, hash_password
from .const import (
    CONF_AT_RATE_LIMIT,
    CONF_DATA_SOURCE,
    CONF_PASSWORD,
    CONF_PASSWORD_HASH,
    CONF_SCAN_INTERVAL,
    CONF_STATION_ID,
    CONF_STATION_NAME,
    CONF_USERNAME,
    DATA_SOURCE_CLOUD,
    DATA_SOURCE_MQTT,
    DEFAULT_AT_RATE_LIMIT,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
    NAME,
)


class TsunConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):  # type: ignore[call-arg]
    """Behandelt den Konfigurationsablauf."""

    VERSION = 1
    MINOR_VERSION = 2

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Wählt MQTT-Proxy oder TSUN-Smart-Cloud als Datenquelle."""
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")

        if user_input is not None:
            source = user_input.get(CONF_DATA_SOURCE, DATA_SOURCE_MQTT)
            if source == DATA_SOURCE_CLOUD:
                return await self.async_step_cloud_credentials()

            await self.async_set_unique_id(DOMAIN)
            self._abort_if_unique_id_configured()
            if not await async_wait_for_mqtt_client(self.hass):
                return self.async_abort(reason="mqtt_unavailable")
            return self.async_create_entry(
                title=NAME,
                data={CONF_DATA_SOURCE: DATA_SOURCE_MQTT},
            )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_DATA_SOURCE, default=DATA_SOURCE_MQTT): vol.In(
                        {
                            DATA_SOURCE_MQTT: "MQTT-Proxy",
                            DATA_SOURCE_CLOUD: "TSUN-Smart-Cloud",
                        }
                    )
                }
            ),
        )

    async def async_step_cloud_credentials(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Anmeldung an der TSUN-Smart-Cloud und Auswahl der Anlage."""
        errors: dict[str, str] = {}
        if user_input is not None:
            username = str(user_input[CONF_USERNAME]).strip()
            password = str(user_input[CONF_PASSWORD])
            # lgtm[py/weak-sensitive-data-hashing]
            # codeql[py/weak-sensitive-data-hashing]
            pw_hash = hash_password(password)
            api = TsunCloudApi(async_get_clientsession(self.hass), username, pw_hash)
            try:
                await api.login()
                stations = await api.stations()
            except TsunAuthError:
                errors["base"] = "invalid_auth"
            except TsunCloudError:
                errors["base"] = "cannot_connect"
            else:
                if not stations:
                    errors["base"] = "no_stations"
                elif len(stations) == 1:
                    station = stations[0]
                    await self.async_set_unique_id(f"{DOMAIN}_cloud_{username.lower()}")
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title=str(station.get("name") or NAME),
                        data={
                            CONF_DATA_SOURCE: DATA_SOURCE_CLOUD,
                            CONF_USERNAME: username,
                            CONF_PASSWORD_HASH: pw_hash,
                            CONF_STATION_ID: int(station["id"]),
                            CONF_STATION_NAME: str(station.get("name") or ""),
                            CONF_SCAN_INTERVAL: int(
                                user_input.get(
                                    CONF_SCAN_INTERVAL,
                                    DEFAULT_SCAN_INTERVAL,
                                )
                            ),
                        },
                    )
                else:
                    self._cloud_api = api
                    self._cloud_username = username
                    self._cloud_password_hash = pw_hash
                    self._cloud_stations = stations
                    self._cloud_scan_interval = int(
                        user_input.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
                    )
                    return await self.async_step_cloud_station()

        return self.async_show_form(
            step_id="cloud_credentials",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_USERNAME): str,
                    vol.Required(CONF_PASSWORD): str,
                    vol.Optional(
                        CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL
                    ): vol.All(
                        vol.Coerce(int),
                        vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL),
                    ),
                }
            ),
            errors=errors,
        )

    async def async_step_reauth(self, entry_data: dict[str, Any]) -> ConfigFlowResult:
        """Starts credential reauthentication for an existing cloud entry."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Replaces only the stored cloud password hash after validation."""
        errors: dict[str, str] = {}
        entry_id = self.context.get("entry_id")
        entry = self.hass.config_entries.async_get_entry(entry_id) if entry_id else None
        if entry is None:
            return self.async_abort(reason="unknown_entry")

        if user_input is not None:
            username = str(entry.data.get(CONF_USERNAME) or "").strip()
            # lgtm[py/weak-sensitive-data-hashing]
            # codeql[py/weak-sensitive-data-hashing]
            pw_hash = hash_password(str(user_input[CONF_PASSWORD]))
            api = TsunCloudApi(
                async_get_clientsession(self.hass),
                username,
                pw_hash,
            )
            try:
                await api.login()
                stations = await api.stations()
            except TsunAuthError:
                errors["base"] = "invalid_auth"
            except TsunCloudError:
                errors["base"] = "cannot_connect"
            else:
                station_id = entry.data.get(CONF_STATION_ID)
                if not stations or (
                    station_id is not None
                    and not any(
                        int(station["id"]) == int(station_id) for station in stations
                    )
                ):
                    errors["base"] = "no_stations"
                else:
                    self.hass.config_entries.async_update_entry(
                        entry,
                        data={**entry.data, CONF_PASSWORD_HASH: pw_hash},
                    )
                    await self.hass.config_entries.async_reload(entry.entry_id)
                    return self.async_abort(reason="reauth_successful")

        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_PASSWORD): str}),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Update cloud station and polling interval on an existing entry."""
        entry_id = self.context.get("entry_id")
        entry = self.hass.config_entries.async_get_entry(entry_id) if entry_id else None
        if entry is None:
            return self.async_abort(reason="unknown_entry")
        if entry.data.get(CONF_DATA_SOURCE) != DATA_SOURCE_CLOUD:
            return self.async_abort(reason="cloud_reconfigure_not_supported")

        errors: dict[str, str] = {}
        username = str(entry.data.get(CONF_USERNAME) or "")
        password_hash = str(entry.data.get(CONF_PASSWORD_HASH) or "")
        api = TsunCloudApi(
            async_get_clientsession(self.hass),
            username,
            password_hash,
        )

        if user_input is not None:
            station_id = int(user_input[CONF_STATION_ID])
            scan_interval = int(user_input[CONF_SCAN_INTERVAL])
            try:
                stations = await api.stations()
            except TsunAuthError:
                errors["base"] = "invalid_auth"
                stations = []
            except TsunCloudError:
                errors["base"] = "cannot_connect"
                stations = []
            else:
                station = next(
                    (item for item in stations if int(item["id"]) == station_id),
                    None,
                )
                if station is None:
                    errors["base"] = "no_stations"
                else:
                    self.hass.config_entries.async_update_entry(
                        entry,
                        data={
                            **entry.data,
                            CONF_STATION_ID: station_id,
                            CONF_STATION_NAME: str(station.get("name") or ""),
                        },
                        options={
                            **entry.options,
                            CONF_SCAN_INTERVAL: scan_interval,
                        },
                    )
                    await self.hass.config_entries.async_reload(entry.entry_id)
                    return self.async_abort(reason="reconfigure_successful")
        else:
            try:
                await api.login()
                stations = await api.stations()
            except TsunAuthError:
                errors["base"] = "invalid_auth"
                stations = []
            except TsunCloudError:
                errors["base"] = "cannot_connect"
                stations = []

        if not stations:
            if "base" not in errors:
                errors["base"] = "no_stations"

        options = {
            int(item["id"]): str(
                item.get("name") or item.get("stationName") or item["id"]
            )
            for item in stations
        }
        current_station = entry.data.get(CONF_STATION_ID)
        current_interval = entry.options.get(
            CONF_SCAN_INTERVAL,
            entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
        )
        fields: dict[Any, Any] = {
            vol.Optional(
                CONF_SCAN_INTERVAL,
                default=int(current_interval),
            ): vol.All(
                vol.Coerce(int),
                vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL),
            ),
        }
        if options:
            fields[vol.Required(CONF_STATION_ID, default=current_station)] = vol.In(
                options
            )
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=vol.Schema(fields),
            errors=errors,
        )

    async def async_step_cloud_station(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        stations = getattr(self, "_cloud_stations", [])
        if user_input is not None:
            station_id = int(user_input[CONF_STATION_ID])
            station = next(
                (item for item in stations if int(item["id"]) == station_id),
                None,
            )
            if station is None:
                return self.async_abort(reason="no_stations")
            await self.async_set_unique_id(
                f"{DOMAIN}_cloud_{getattr(self, '_cloud_username', '').lower()}"
            )
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=str(station.get("name") or NAME),
                data={
                    CONF_DATA_SOURCE: DATA_SOURCE_CLOUD,
                    CONF_USERNAME: getattr(self, "_cloud_username", ""),
                    CONF_PASSWORD_HASH: getattr(self, "_cloud_password_hash", ""),
                    CONF_STATION_ID: station_id,
                    CONF_STATION_NAME: str(station.get("name") or ""),
                    CONF_SCAN_INTERVAL: getattr(
                        self,
                        "_cloud_scan_interval",
                        DEFAULT_SCAN_INTERVAL,
                    ),
                },
            )

        options = {
            int(item["id"]): str(
                item.get("name") or item.get("stationName") or item["id"]
            )
            for item in stations
        }
        return self.async_show_form(
            step_id="cloud_station",
            data_schema=vol.Schema({vol.Required(CONF_STATION_ID): vol.In(options)}),
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> TsunOptionsFlow:
        """Liefert den Options-Ablauf.

        Der Config Entry wird seit HA 2026.11 vom Flow-Manager bereitgestellt
        und nicht mehr im Konstruktor übergeben.
        """
        return TsunOptionsFlow()


class TsunOptionsFlow(config_entries.OptionsFlow):
    """Optionen zur Laufzeit ändern."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Zeigt und speichert die Optionen."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        current = self.config_entry.options
        fields: dict[Any, Any] = {}
        if self.config_entry.data.get(CONF_DATA_SOURCE) == DATA_SOURCE_CLOUD:
            fields[
                vol.Optional(
                    CONF_SCAN_INTERVAL,
                    default=current.get(
                        CONF_SCAN_INTERVAL,
                        self.config_entry.data.get(
                            CONF_SCAN_INTERVAL,
                            DEFAULT_SCAN_INTERVAL,
                        ),
                    ),
                )
            ] = vol.All(
                vol.Coerce(int),
                vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL),
            )
        else:
            fields[
                vol.Optional(
                    CONF_AT_RATE_LIMIT,
                    default=current.get(CONF_AT_RATE_LIMIT, DEFAULT_AT_RATE_LIMIT),
                )
            ] = vol.All(vol.Coerce(int), vol.Range(min=0, max=100))
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(fields),
        )
