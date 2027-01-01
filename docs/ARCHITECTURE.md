# Architecture

English · [Deutsch](ARCHITECTURE.de.md)

## Goal

The integration provides TSUN inverter data as native Home Assistant entities. It supports a local MQTT
push source and an optional read-only cloud source. Cloud login is the primary new integration path.

## Repository layout

```text
custom_components/tsun/
  cloud.py          # Read-only cloud client and error model
  config_flow.py    # Source selection, login, station selection and reauth
  coordinator.py    # MQTT push and cloud polling
  parser.py         # Topic and entity mapping
  sensor.py         # Sensor platform
  binary_sensor.py  # Connectivity platform
  update.py         # Integration update entity for MQTT and cloud entries
  entity.py         # Shared device and availability model
  diagnostics.py    # Redacted diagnostics
  tests/            # Unit and HA test suite
```

## Data sources

### TSUN Smart cloud

1. The config flow receives the app username and password.
2. The password is hashed with SHA-256.
3. `TsunCloudApi.login()` obtains access and optional refresh tokens.
4. The station list identifies the selected plant.
5. The coordinator polls current flow and device inventory every 10–180 seconds.
6. Y-series serial numbers or `deviceType == 15` identify the inverter.
7. Verified Y-series device-screen fields are added only when returned by `device-monitor/current-data`. The logger signal is loaded separately and cached.
8. `TsunCoordinator` publishes a normalized node data map.

The password hash is stored in the config entry. Plaintext password and OAuth tokens are not persisted.

### MQTT proxy

The existing source remains available for compatibility:

1. Wait for the Home Assistant MQTT client.
2. Subscribe to `tsun/#`.
3. Parse topic and payload groups.
4. Normalize known values per entity specification.
5. Update entity listeners as push events arrive.

## Entity model

Cloud values are normalized to stable keys:

- `pv_power`, `pv_today`, `pv_month`, `pv_year`, `pv_total`;
- `battery_soc`, `battery_power`, `remaining_energy`;
- `use_power`, `grid_power`;
- `online`.

Entity specifications in `parser.py` define units, device classes and state classes. Sensor and binary-sensor
platforms create entities only for discovered or initialized nodes.

## Availability and stale data

Every cloud success updates `last_seen` for the inverter node. `TsunEntity.available` combines coordinator
success with node freshness. MQTT heartbeats and cloud polls therefore use the same availability contract.

## Security boundaries

- Cloud operations are read-only.
- No unlock, write or configuration API is implemented.
- Config-flow credentials are redacted from diagnostics.
- Unit tests use synthetic identifiers only.
- Live probes print counts and field presence, never account secrets or serial numbers.

## Failure handling

- Invalid login: ConfigEntry reauthentication or config-flow auth error.
- Cloud unavailable: coordinator `UpdateFailed` and HA retry behavior.
- Station missing: setup retry or configuration error.
- MQTT unavailable: `ConfigEntryNotReady` until the HA MQTT client is ready.
- 401 cloud response: refresh/relogin followed by one retry.

## Verification layers

- `ruff` lint and format;
- `mypy` type checking;
- `pytest-homeassistant` unit and integration tests;
- live read-only cloud probe;
- live HAOS readback after HACS/Marketplace installation;
- HACS and Hassfest validation in CI;
- secret/identifier scan before public release.

## Live HAOS evidence on 2026-12-16

A real HAOS installation using HACS `v0.5.2` returned one loaded `tsun` config entry, an online Y-series inverter,
29 associated entities, PV power `8.5 W` and AC output voltage `221.6 V`. The live run identified two P1
modeling/compatibility warnings:

1. the remaining-battery-energy entity used `measurement` with a `device_class=energy` value, so the patch uses
   `state_class=total`;
2. `DeviceInfo.serial_number` used dict-like mutation, so the patch passes `serial_number` as a dataclass field
   instead.

Post-patch v0.5.3 readback on 2026-12-16 retained 29 entities, reported PV power `31.1 W`, AC voltage `224.8 V`,
inverter state `on`, and remaining battery energy with `state_class=total`. A post-patch log search found neither
warning. These findings do not indicate a credential leak or write path.
