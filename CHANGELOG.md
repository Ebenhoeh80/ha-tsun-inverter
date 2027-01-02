# Changelog

[English](CHANGELOG.md) · [Deutsch](CHANGELOG.de.md)

All notable changes to this project will be documented in this file.

## Unreleased

## 0.5.7 - 2027-01-02

- Added bounded MQTT payload handling, one-time stale-node logging and memory-safe heartbeat tracking.
- Added transient cloud login/request retries and reauthentication propagation for detail endpoints.
- Added multiple cloud-inverter nodes, entry-scoped diagnostics pseudonyms and stricter numeric/sensor validation.
- Added malformed reauth station-ID and proxy-only sensor regression coverage.
- Verification: 111 tests pass, coverage 71 percent, Ruff and MyPy pass.
- Live HAOS gate: snapshot `0694edd3`, manifest `0.5.7`, config entry loaded, 18/18 text runtime files matched, PV/MPPT/online values read back, no TSUN runtime error recurred.

## 0.5.6 - 2027-01-02

- Hardened shared cloud station parsing: malformed IDs/names no longer crash setup or reconfigure.
- Cloud entries now also load the integration update platform; MQTT remains unchanged.
- Preserved the legacy `latest_version` fallback through migration and corrected stale-device removal for active/stale nodes.
- Rejected non-finite MQTT numeric values and unknown network-status strings instead of assuming online.
- Added station/interval/finite-value/stale-device regression coverage and updated API, architecture and security documentation.

## 0.5.5 - 2026-12-31

- Fixed the cloud reconfigure flow to abort with `invalid_auth`, `cannot_connect` or `no_stations` when station discovery fails, and to retry station lookup instead of raising `KeyError` when a submitted form has no plant.
- Restored the rated-power sensor for MQTT proxy data while retaining it for cloud data.
- Raised the minimum Home Assistant version to 2026.6.0 (`RepairsFlowResult`) and pointed cloud-login troubleshooting to the reauthentication flow only.

## 0.5.4 - 2026-12-30

- Removed the unconfirmed AT command rate and access mode Number/Select entities and options. Removed entities may leave orphaned entries in the Home Assistant entity registry; delete them manually after upgrading.
- Added password selectors for Cloud setup and reauthentication.
- Added a fixable Home Assistant repair for rejected TSUN Smart cloud credentials and documented the reauthentication/removal lifecycle.
- Added an explicit CodeQL protocol exception for the vendor-required SHA-256 login digest; it is not used for password storage or credential strengthening. The prior CodeQL alert was dismissed on 2026-12-28 as a false positive after source and data-flow review.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/lang/en/).

## 0.5.3 - 2026-12-16

### Fixed

- Use `state_class=total` for the remaining-battery-energy sensor, which is not compatible with `measurement` for an energy device class.
- Pass `serial_number` through the `DeviceInfo` dataclass constructor instead of deprecated dict-like mutation.

### Verification

- Live HAOS evidence on 2026-12-16: v0.5.2 exposed two warning classes. The v0.5.3 post-patch readback loaded a real Y-series inverter entry, retained 29 entities, reported PV power `31.1 W`, AC voltage `224.8 V` and inverter state `on`. Remaining battery energy now reports `state_class=total`; neither the remaining-energy warning nor the `DeviceInfo.serial_number` dict-mutation warning recurred in the post-patch log search.

### Fixed

- Use `state_class=total` for the remaining-battery-energy sensor, which is not compatible with `measurement` for an energy device class.

### Tests

- Added `requirements_test.txt` for the verified Python 3.14 / Home Assistant 2026.11.2 test stack. `habluetooth` is pinned to 9.0.0 for pytest-HA fixture compatibility.
- Pass `serial_number` through the `DeviceInfo` dataclass constructor instead of deprecated dict-like mutation.

### Verification

- Live HAOS evidence on 2026-12-16: v0.5.2 loaded a real Y-series inverter entry, exposed 29 entities and reported PV power `8.5 W` and AC voltage `221.6 V`. The live run identified the two fixed warning classes above.
- Status 2026-12-20: the post-patch readback has been published in `0.5.3` on `main` (29 entities, PV `31.1 W`, AC `224.8 V`, state `on`; neither warning recurred). This local documentation branch predates that changelog entry; see [release status](docs/RELEASE_STATUS.md).

## 0.5.2 - 2026-12-16

### Added

- Home Assistant Bronze quality-scale metadata and a documented Gold-readiness gap analysis.
- Marketplace download badge and documented use cases, automation example, troubleshooting and removal instructions.
- Coverage gate at 65 percent in GitHub CI.

### Changed

- Release workflow now builds and verifies `tsun.zip` before publishing it as a GitHub release asset.

## 0.5.1 - 2026-12-15

### Added

- Marketplace/HACS readiness metadata: manifest categories, connectivity and My Home Assistant link.
- Catalog and brand documentation for default-repository submission.
- Explicit 256 px/512 px integration and brand icon assets.

### Changed

- README structure follows other published integrations with logo, highlights, installation, entities and technical documentation.

### Fixed

- Marketplace manifest and repository metadata describe the energy/solar and cloud/MQTT scope without overstating a core integration.

## 0.5.0 - 2026-12-15

### Added

- Configurable cloud polling interval from 10 to 180 seconds, default 60 seconds.
- Reconfigure flow for changing the TSUN plant and polling interval.
- Live MPPT 1/2 voltage, current, power, today and total generation entities.
- Dynamic cloud entity creation from field presence instead of fixed battery, meter or MPPT assumptions.
- Device-screen, logger and live temperature support for verified fields.
- Valid HACS and local integration PNG icons in standard and 2× sizes.

### Changed

- Battery, meter and MPPT entities are created only when the cloud response contains the corresponding field.
- Device inventory and logger data are cached to reduce Cloud API load at short polling intervals.
- 10-second polling does not start Turbo or any write endpoint.

### Fixed

- Cloud interval from the initial config entry is now honored instead of using an implicit legacy fallback.
- Station fallback nodes no longer expose a numeric station ID as a device serial number.
- Diagnostics pseudonymize node IDs and redact station, username and credential fields.

### Verification

- 77 tests passing locally.
- Live read-only probe verified PV, MPPT, temperature and generation fields.
- Ruff, Ruff format and MyPy pass.
- Integration icon, HACS assets and Hassfest metadata verified locally.

## 0.4.0-rc1 - 2026-12-15

### Added

- Optional read-only TSUN Smart cloud source with username/password login, plant selection and 10–180 second polling.
- Reauthentication flow that replaces only the stored SHA-256 password hash.
- Y-series inverter discovery and PV power, generation totals, battery, house-consumption and grid sensors.
- Cloud API and architecture documentation, including field mapping and security boundaries.

### Changed

- MQTT remains available as the backward-compatible local source; cloud setup does not require MQTT availability.
- Cloud diagnostics redact usernames and password hashes.

### Security

- No plaintext password, OAuth token or real device identifier is stored or documented.
- No unlock or write endpoints are called.

### Verification

- Live read-only cloud probe: login, plant discovery, Y-series device discovery and PV/current-flow fields verified.
- Local CI-equivalent checks: 71 tests, Ruff lint/format and MyPy green.

### Documentation

- The README is now available in English (primary), German, French and Spanish. The duplicate `README.en.md` was removed; the language switcher at the top links all four versions. The support badge links now point to the correct targets.

### Deutsch

- Die README ist jetzt auf Englisch (Hauptfassung), Deutsch, Französisch und Spanisch verfügbar. Das doppelte `README.en.md` wurde entfernt; die Sprachleiste oben verlinkt alle vier Fassungen. Die Links der Support-Badges zeigen jetzt auf die richtigen Ziele.

## 0.3.1 - 2026-11-29

### Fixed

- The CI test job failed with `RuntimeError: httpx was already imported; call alias_httpx() before any import httpx`. The cause was not the integration code but the auto-loaded `respx` pytest plugin: it imported `httpx` while loading entry points, before Home Assistant could install its `httpx2` alias.
- `addopts = "-p no:respx"` in `pyproject.toml` disables only that auto-loaded plugin. `pytest-homeassistant`'s HTTP mocks still use `respx` directly; the tests do not need `respx_mock`.
- No change to entities, MQTT behaviour, manifest dependencies or setup. Existing installations need no re-setup.
- Checks: Ruff, Ruff format and MyPy green locally; CI run `46257850276` fully green with 61 passing tests and 76 % coverage.

### Deutsch

- Der CI-Testjob brach mit `RuntimeError: httpx was already imported; call alias_httpx() before any import httpx` ab. Ursache war nicht der Integrationscode, sondern das automatisch geladene `respx`-Pytest-Plugin: Es importierte `httpx` beim Laden der Entry-Points, bevor Home Assistant seinen `httpx2`-Alias installieren konnte.
- `addopts = "-p no:respx"` in `pyproject.toml` deaktiviert nur dieses automatisch geladene Plugin. Die HTTP-Mocks von `pytest-homeassistant` nutzen `respx` weiterhin direkt; die Tests benötigen kein `respx_mock`.
- Keine Änderung an Entitäten, MQTT-Verhalten, Manifest-Abhängigkeiten oder Einrichtung. Für bestehende Installationen ist kein erneuter Einrichtungsdialog nötig.
- Prüfung: Ruff, Ruff-Format und MyPy lokal grün; CI-Lauf `46257850276` mit 61 bestandenen Tests und 76 % Coverage vollständig grün.

## 0.3.0 - 2026-11-22

### Changed

- Removed the `latest_version` option default; the GitHub query supplies the current release status. A legacy value from an old config entry remains as a fallback; `DEFAULT_VERSION` is only the initial value until the first query.
- Added `PARALLEL_UPDATES` to all platforms and provided runtime data via `entry.runtime_data` instead of `hass.data`.
- Added a device-remove hook so that removed devices also disappear from the registry.
- Numeric sensors now return real numbers instead of formatted strings; power values use the device class `power`, the update entity uses `firmware`.
- Icons and entity names now come from the translation files (`strings.json`, `translations/de.json`, `translations/en.json`).
- Diagnostics include `last_seen` per node and continue to reliably redact sensitive values.
- Availability is calculated per node; a node cap and a payload depth limit curb memory and registry growth.
- Tests import real Home Assistant classes with `pytest-homeassistant`; global fake modules in `sys.modules` were removed. 61 tests, Ruff, Ruff format, MyPy and Coverage (76 %) pass locally.
- CI: root `pyproject.toml` for Ruff (`line-length = 88`, `select = ["E", "F", "W", "I", "B", "UP"]`), additional `ruff format --check`, exactly pinned Python packages, pinned HACS/Hassfest refs, `permissions: contents: read` and timeouts for HACS/Hassfest.

### Documentation

- Contradictory old statements (a class that does not exist, unverified CI/test-bench claims and outdated version/fixture notes) were struck through with date and reason instead of deleted.
- Verification status: 61 tests, 76 % coverage, Ruff lint, Ruff format and MyPy pass locally. CI run `45051181152` for commit `2e721df` was green after the push (jobs `test`, `hacs`, `hassfest`); only non-blocking notes about manifest categories and Node-20 actions. The manifest version is 0.3.0. (confirmed 22.11.2026)

## [0.2.4] - 2026-11-22

### Added

- The update entity queries the latest GitHub release (every 6 hours) and dynamically shows the version, release page and description. A manually set value in `entry.data`/options remains the authoritative offline fallback.

### Changed

- `at_rate_limit` now uses `RestoreNumber`; `acl_mode` combines `SelectEntity` and `RestoreEntity`. Set values survive a HA restart and are checked against valid value ranges. ~~The first version of this note named `RestoreSelect`.~~ (corrected 22.11.2026: `RestoreSelect` does not exist in Home Assistant; the authoritative mechanisms are `RestoreNumber` and `SelectEntity` + `RestoreEntity`.)
- MQTT control commands are published with `retain=False` so that stale commands are not reapplied after a proxy restart.

### Fixed

- The update entity no longer permanently shows a statically configured version, but the actually available release status.

## [0.2.3] - 2026-11-22

### Fixed

- The setup dialog now says "TSUN Inverter" instead of the old name "TSUN-Gen3-Proxy" (found by a user on 22.11.2026); the German and English versions and `strings.json` are consistent. The wording correctly describes that the integration receives measurement data.

## [0.2.2] - 2026-11-22

### Changed

- Changed the integration's license from Apache-2.0 to MIT (user decision 2026-11-22); the license of the upstream TSUN-Gen3-Proxy remains unchanged
- Reduced the setup dialog to a single confirmation: it no longer asks for MQTT host, port, credentials or node ID; the existing HA MQTT integration and automatic node detection are used
- Number, Select and Update entities are created for detected nodes just like the sensors; existing entries with a stored `node_id` keep their behavior
- Upgrade note: Anyone who used v0.2.1 with the old default node `inverter` will see the old update entity and its associated device as "unavailable" in the HA entity registry after the update. The placeholder is now ignored and the update entity has a node-independent unique ID. The orphaned entries can be removed manually under "Settings → Devices & services → Entities/Devices"; no new findings or automatic cleanup are planned for this version.

### Fixed

- The pseudo-node `proxy` no longer receives inverter totals or control/update entities; only diagnostic sensors remain there
- The update entity uses a stable unique ID without node reference, so no orphaned second entity is created after a restart
- The old placeholder `inverter` is ignored for legacy entries so that no phantom device is created
- Diagnostics output redacts MQTT host, user, password and the unique ID even for legacy entries
- The coordinator waits for the client before subscribing to MQTT (`async_wait_for_mqtt_client`, as recommended by the Home Assistant documentation); without a client, setup is retried later via `ConfigEntryNotReady` instead of losing the first measurements on restart (modeled on the HA core integration `silla_prism`)
- The setup dialog aborts without an available MQTT client with the clear message `mqtt_unavailable` instead of producing a generic setup error

## [0.2.1] - 2026-11-22

### Fixed

- PV values from `tsun/<node>/input` overwrote the inverter totals from `tsun/<node>/total`; measurement data is now assigned by topic group
- Aligned `const.VERSION` and the manifest to 0.2.1; the update entity also takes `entry.data` into account
- Removed the invalid manifest key `keywords`; added `hassfest` as an additional CI job

### Changed

- README and RELEASE_NOTES: note that MQTT host/port and credentials are not used; reduced the outdated 0.1.0 block in the release notes to a historical note

## [0.2.0] - 2026-11-22

### Added

- HACS repository `Ebenhoeh80/ha-tsun-inverter` with `hacs.json`, CI and German/English translation
- `DataUpdateCoordinator` with push updates via the Home Assistant MQTT integration (`tsun/#`)
- Pure parser logic for topic formats, nested JSON payloads and entity mapping
- Real entity platforms: sensor, binary sensor, number, select and update; new nodes at runtime
- Configuration dialog with unique ID and options flow, diagnostics with password redaction
- 15 meaningful logic tests, Ruff and MyPy checks, HACS validation
- Minimum version Home Assistant 2024.11.0 (`ConfigFlowResult`, coordinator config entry)

### Changed

- Replaced the own MQTT client and state-store manipulation with the HA MQTT integration and real entities
- Reduced the manifest to HA-allowed keys: `dependencies: ["mqtt"]`, `requirements: []`, `iot_class: local_push`
- Removed old placeholder modules (`mqtt_handler.py`, `*_setup.py`, `repair.py`)
- Switched documentation and release notes to the new HACS repository
- Changed the repository and display name to `ha-tsun-inverter` and "TSUN Inverter" respectively (from the former working name `ha-tsun-gen3-proxy`)

### Fixed

- Fixed MyPy error caused by `ConfigFlowResult` in Home Assistant 2025.1
- Met HACS validation via repository topics (`home-assistant`, `hacs`, `integration`, …)
- Sanitized device identifiers and unique IDs, passed the config entry to the coordinator

## [0.1.0] - 2026-11-21

> Historical: v0.1.0 was a scaffold with placeholder tests and an unwired MQTT handler. The features listed below were not actually implemented until 0.2.0.

### Added

- Initial Home Assistant TSUN-Gen3-Proxy integration
- MQTT connection support for TSUN Gen3/Gen3+ inverters
- 9 sensor entities (rated_power, total_generation_today, total_generation_total, sw_exception, at_command_blocked, mqtt_published, mqtt_received, online, at_rate_limit)
- 1 binary sensor (inverter online/offline status)
- 1 number entity (AT command rate limit)
- 1 select entity (ACL mode: standard/strict/disabled)
- 1 update entity (firmware update support)
- Config flow with user-friendly setup wizard
- Options flow for runtime configuration changes
- MQTT Home Assistant discovery for automatic entity registration
- Diagnostics endpoint
- Repair flow for configuration fixes
- Brand assets for HACS (brand/icon.png)
- Full licensing and attribution documentation (LICENSE, THIRD_PARTY_LICENSES.md, ATTRIBUTION.md)

### Changed

- Repository structure relocated to HACS-compliant `custom_components/tsun/`
- Manifest.json enhanced with all required HACS keys (domain, name, codeowners, config_flow, documentation, integration_type, iot_class, issue_tracker, version, categories)
- License updated from none to Apache-2.0

### Deprecated

- None (initial release)

### Fixed

- None (initial release)

### Security

- None (initial release)
