# TSUN Smart Cloud API

English · [Deutsch](API.de.md)

## Purpose and scope

This integration uses the read-only TSUN Smart App API as an optional data source. It does not send
configuration, unlock, device-control or maintenance commands. MQTT remains available for backward
compatibility with existing installations.

## Live verification

The following contract was verified read-only on 2026-12-15:

- password/username login succeeds;
- one plant can be discovered;
- a Y-series inverter and a data logger can be discovered;
- current flow includes PV power and generation fields;
- battery fields can be present;
- device-screen detail is available for live MPPT fields on the verified Y-series inverter;
- Turbo status is `NOT_SUPPORT` on the live account, so no Turbo start or write path is used.

No real account values, tokens or device identifiers are stored in this repository.

### Live HAOS verification on 2026-12-16

- HACS installation and restart of `v0.5.2` loaded the integration with the manifest version `v0.5.2` and exposed 29 associated entities.
- The post-patch `v0.5.3` live readback loaded the Y-series entry, retained 29 entities and reported PV power `31.1 W`, AC output voltage `224.8 V` and inverter state `on`.
- Remaining battery energy is live-read as `state_class=total` with kWh units.
- Post-patch log search found no renewed remaining-battery-energy state-class warning and no renewed `DeviceInfo.serial_number` dict-mutation warning.
- The live account exposed no write or unlock behavior; this evidence remains read-only.

## Endpoints

| Operation | Method | Path |
|---|---|---|
| OAuth login/refresh | `POST` | `/oauth2-s/oauth/token` |
| Station list | `POST` | `/station-s/station/query/list?order.direction=ASC&order.property=name&page=1&size=9999` |
| Current station flow | `GET` | `/station-s/station/statistic/current/flow/{stationId}?year=...&month=...&day=...` |
| Common device inventory | `GET` | `/station-s/{stationId}/device/common?page=1&size=200` |
| Real-time device screen | `POST` | `/device-s/device-monitor/current-data` |
| Turbo status (read-only probe) | `GET` | `/station-s/station/{stationId}/refresh/status` |

Base URL: `https://pro.talent-monitoring.com`

## Authentication

The config flow converts the app password with SHA-256 before sending it to the API. The integration stores
only the username and resulting password hash in the Home Assistant config entry, never the plaintext password.

OAuth password grant parameters:

```text
grant_type=password
username=<app username>
password=<sha256(password)>
client_id=sdl_client
identity_type=2
system=TSUN
```

The API returns an access token, an optional refresh token and an expiry. The client refreshes or re-logs in
when needed. Authentication failures are mapped to `TsunAuthError`; network and unexpected HTTP responses are
mapped to `TsunCloudError`.

## Station discovery

The station list request sends a region object and expects a list under `data[].station`. Relevant fields:

- `id`: positive integer station identifier;
- `name`: display name;
- `networkStatus`: optional station status.

Malformed station rows, missing IDs, non-positive IDs and non-object entries are ignored before setup, reconfigure or polling.

## Current flow mapping

The integration reads `stationCurrentDto` from the current-flow endpoint.

| Cloud field | HA data key | Type |
|---|---|---|
| `generationPower` | `pv_power` | W |
| `generationValue` | `pv_today` | kWh |
| `generationValueMonth` | `pv_month` | kWh |
| `generationValueYear` | `pv_year` | kWh |
| `generationUploadTotal` | `pv_total` | kWh |
| `batterySoc` | `battery_soc` | % |
| `batteryPower` | `battery_power` | W |
| `remainingCapacity` | `remaining_energy` | kWh; energy sensor state class `total` |
| `usePower` | `use_power` | W |
| `wirePower` | `grid_power` | W |
| `networkStatus` | `online` | boolean or `unknown` | Known positive values map to online, `ALL_OFFLINE`/`OFFLINE`/`DISCONNECTED` map to offline, and unknown strings remain unknown. |
| `DV1` | `pv1_voltage` | V |
| `DC1` | `pv1_current` | A |
| `DP1` | `pv1_power` | W |
| `D_P_G_Pv1` | `pv1_today` | kWh |
| `C_P_G_Pv1` | `pv1_total` | kWh |
| `DV2` | `pv2_voltage` | V |
| `DC2` | `pv2_current` | A |
| `DP2` | `pv2_power` | W |
| `D_P_G_Pv2` | `pv2_today` | kWh |
| `C_P_G_Pv2` | `pv2_total` | kWh |
| `TEMP_3` | `temperature` | °C |

Additional cloud fields may be returned, but only mapped fields and explicitly defined entities are exposed.

## Device discovery

The device inventory under `data[]` is read to identify the inverter. Y-series serial numbers and
`deviceType == 15` are treated as inverter candidates. The data logger (`deviceType == 18`) is not exposed as
a separate PV source.

## Polling and availability

- default interval: 60 seconds;
- allowed interval: 10–180 seconds;
- station/current-flow/device calls are read-only;
- a successful poll updates `last_seen`;
- stale nodes follow the existing coordinator timeout;
- authentication rejection triggers Home Assistant reauthentication.

## Error handling

- HTTP 400/401/403 during login or refresh: authentication error;
- unexpected login payload or non-200 status: cloud error;
- 401 during an authenticated call: one token refresh/retry is attempted;
- network timeout or client error: cloud error; the coordinator reports `UpdateFailed`.

## Security

- no plaintext password;
- no access or refresh tokens in config entries;
- no secret or device identifiers in logs or public documentation;
- diagnostics redact username and password hash;
- no write endpoints are called.
