[English](RELEASE_NOTES.md) · [Deutsch](RELEASE_NOTES.de.md)

# TSUN Inverter - Release Notes

## 0.5.7 - 2027-01-02

- **Version:** 0.5.7
- **Main changes:** bounded MQTT payload/heartbeat memory, transient cloud retries, reauth propagation for detail endpoints, separate cloud inverter nodes, entry-scoped diagnostics pseudonyms and stricter numeric validation.
- **Security:** no device writes or MQTT publish; stale logs use pseudonyms and cloud node growth is capped at 16.
- **Verification:** 111 tests pass locally; coverage 71 percent; Ruff, Ruff format and MyPy pass.
- **Live HAOS gate:** Snapshot `0694edd3` completed successfully; manifest readback is `0.5.7`; config entry is `loaded`; Config Check is valid; 18/18 text runtime files match the repository; PV `9.1 W`, MPPT 1 `3.2 W`, MPPT 2 `8.0 W`, AC voltage `219.0 V`, rated power `800 W` and online state `on` were read back. No TSUN runtime error recurred.
- **Release gremium:** Integration/Architecture GO; Live/HAOS GO for readback and rollback; Security/API GO for prioritized blockers; Overall status GO for v0.5.7 as a read-only integration hardening release.

## 0.5.6 - 2027-01-02

- **Version:** 0.5.6
- **Main changes:** hardened cloud station parsing, safe reconfigure intervals, legacy latest-version fallback migration, update platform for cloud entries, finite MQTT values and stale-device removal safeguards.
- **Security:** no device writes, no MQTT publish, no plaintext credential storage; SHA-256 digest remains a vendor-required API protocol field.
- **Verification:** local Ruff, format, MyPy and 97-test suite pass; coverage 69%.

## 0.5.5 - 2026-12-31

- **Version:** 0.5.5
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter

### Main changes

- Aborts Cloud reconfigure with `invalid_auth`, `cannot_connect` or `no_stations` when station discovery fails, and retries the lookup instead of raising `KeyError` when a submitted form has no plant.
- Restores the rated-power sensor for MQTT proxy data while keeping it for Cloud data.
- Raises the minimum Home Assistant version to 2026.6.0 (`RepairsFlowResult`) and points Cloud-login troubleshooting to the reauthentication flow only.

### Live HAOS gate

- Candidate `50fb410` deployed to Home Assistant OS 18.4 / Core 2026.12.4 after full backup `48f11109`; all 18 files matched by readback after restart.
- Config entry stayed `loaded` with reconfigure support, diagnostics reported no issues, the error log had no TSUN errors, and the rated-power sensor (`800 W`) was present again.

### Verification

- Local gates on the release candidate: 90 tests passed; Ruff, Ruff format and MyPy green; coverage 71 percent.

## 0.5.4 - 2026-12-30

- **Version:** 0.5.4
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter

### Main changes

- Adds password selectors for Cloud setup and reauthentication.
- Adds a fixable repair for rejected TSUN Smart cloud credentials and documents the reauthentication/removal lifecycle.
- Removes the unconfirmed AT command rate and access mode entities and options; orphaned entity-registry entries must be deleted manually after upgrading.
- Adds an explicit, narrowly scoped CodeQL protocol exception for the vendor-required SHA-256 login digest (not used for password storage or credential strengthening).

### Live HAOS gate

- Pending candidate readback on the release candidate.

### Verification

- Local gates on the release candidate: pending.

## 0.5.3 - 2026-12-16

- **Version:** 0.5.3
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter

### Main changes

- Fixes the remaining-battery-energy state class for Home Assistant energy sensors.
- Replaces deprecated dict-like `serial_number` mutation with the `DeviceInfo` dataclass field.
- Adds regression tests for state class and serial-number handling.

### Live HAOS gate

- v0.5.2 live evidence: 29 entities, inverter online, PV `8.5 W`, AC voltage `221.6 V`.
- Post-patch v0.5.3 readback: 29 entities retained, PV `31.1 W`, AC voltage `224.8 V`, inverter `on`.
- Remaining battery energy now reports `state_class=total`; neither warning recurred in the post-patch log search.

### Verification

- 84 tests, Ruff, Ruff format and MyPy pass locally; coverage remains 66 percent.

<details><summary>Deutsch</summary>

- State-Class für verbleibende Batterieenergie korrigiert.
- Deprecated `serial_number`-Mutation durch Dataclass-Feld ersetzt.
- Live-HAOS-Patchgate mit Post-Patch-Readback bestätigt; keine erneuten Warnungen.

</details>

## 0.5.2 - 2026-12-16

- **Version:** 0.5.2
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter

### Main changes

- Adds Home Assistant Bronze quality-scale metadata and a complete Gold-readiness gap record.
- Adds an HACS/Marketplace release ZIP workflow and visible download counter.
- Adds coverage enforcement at 65 percent.
- Adds use cases, an automation example, troubleshooting and removal guidance.

### Release gremium

- Integration/API: **amber** — Gold gaps are explicit; 80 tests pass and the implementation remains read-only.
- Live/HAOS: **amber** — 0.5.0 cloud evidence exists; no live deployment of 0.5.2 is documented yet.
- Security/API: **amber** — credentials are hashed and no write endpoint is implemented, but remaining control-payload limitations must stay documented.
- Overall risk: **conditional GO** — release ZIP, badges and quality metadata are packaging/documentation quickwins; no 0.5.2 behavior claim is made beyond these changes.

### Verification

- 80 tests passed in the local HAOS-compatible Linux environment.
- Integration coverage was measured at 66 percent before the 65-percent CI gate was introduced.
- Gold is not claimed: test coverage at Silver and strict typing at Platinum remain open.

<details><summary>Deutsch</summary>

- Bronze-Qualitätsmetadaten und vollständige Gold-Reifeanalyse ergänzt.
- HACS-/Marketplace-Release-ZIP und sichtbaren Download-Zähler ergänzt.
- Coverage-Grenze bei 65 Prozent ergänzt.
- Use-Cases, Automationsbeispiel, Troubleshooting und Deinstallation dokumentiert.
- 80 Tests bestanden; Gemessen 66 Prozent Coverage. Gold wird nicht beansprucht.

</details>

## 0.5.1 - 2026-12-15

- **Version:** 0.5.1
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter

### Main changes

- Adds Marketplace/HACS readiness metadata, categories and connectivity.
- Adds My Home Assistant repository link and matching English/German documentation.
- Adds catalog-submission documentation and complete brand assets.
- Keeps Cloud/MQTT behavior unchanged.

### Verification

- 77 tests, Ruff, format and MyPy pass locally.
- HACS, Hassfest and CodeQL checks pass for the repository.

<details><summary>Deutsch</summary>

- Marketplace-/HACS-Aufnahmemetadaten, Kategorien und Connectivity ergänzt.
- My-Home-Assistant-Link sowie DE-/EN-Dokumentation ergänzt.
- Katalog-Aufnahme- und Brand-Dokumentation ergänzt.
- Kein Verhalten des Cloud-/MQTT-Datenpfads geändert.

</details>

## 0.5.0 - 2026-12-15

- **Version:** 0.5.0
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter

### Main changes

- Adds polling from 10 to 180 seconds, default 60 seconds.
- Adds reconfiguration for station and polling interval.
- Adds live MPPT 1/2 power, voltage, current, today and total generation entities.
- Creates battery, meter and MPPT entities dynamically from field presence.
- Caches inventory and logger data for API-load control.
- Adds valid HACS and local integration PNG icons.

### Verification

- 77 tests passing locally.
- Live read-only cloud probe verified PV, MPPT, temperature and generation fields.
- Ruff, Ruff format and MyPy green; GitHub CI and HACS/Hassfest passed on the final main commit.
- No Turbo start or write endpoint is implemented.

### Release gremium

Four-perspective review completed: integration/API, live HAOS evidence, security/API and overall release risk. Recommendation: **conditional GO**, limited to read-only cloud operation. Live probes confirmed PV/MPPT fields and Turbo `NOT_SUPPORT`; no live code deployment or write/Unlock evidence was used. The final review found and corrected interval clamping and invalid brand-icon assets.

<details><summary>Deutsch</summary>

- Abfrage von 10 bis 180 Sekunden, Standard 60 Sekunden.
- Reconfigure für Anlage und Abfrageintervall.
- Live-MPPT-1/2-Leistung, -Spannung, -Strom und Tages-/Gesamtertrag.
- Dynamische Batterie-, Zähler- und MPPT-Entitäten nach Feldpräsenz.
- Geräteinventar und Loggerdaten werden für geringere API-Last gecacht.
- Gültige HACS-/Integrationsicons ergänzt.
- 77 Tests, Ruff, Format und MyPy grün.
- Kein Turbo-Start oder Schreibpfad.

</details>

## 0.4.0-rc1 - 2026-12-15

- **Version:** 0.4.0
- **Prerelease tag:** v0.4.0-rc1
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter

### Main changes

- Adds an optional read-only TSUN Smart cloud login source.
- Adds plant selection, 10–180 second polling and credential reauthentication.
- Adds Y-series inverter detection and cloud PV, generation, battery, consumption and grid values.
- Adds public API and architecture documentation.
- Keeps the existing MQTT proxy source for backward compatibility; it is not the target of this release.

### Security and scope

- Passwords are converted to SHA-256 before storage; plaintext passwords and OAuth tokens are not persisted.
- Cloud calls are read-only. No unlock or write endpoint is implemented.
- Public tests and documentation contain synthetic identifiers only.

### Verification

- Read-only live cloud probe completed on 2026-12-15: login, one plant, Y-series device, PV power and generation fields verified.
- 71 tests passed locally; Ruff, Ruff format and MyPy passed.
- Full GitHub CI and HACS/Hassfest results are pending for the release commit.

### Installation

1. Add the custom HACS repository if needed.
2. Install the `v0.4.0-rc1` prerelease.
3. Choose **TSUN Smart Cloud** in the setup flow and provide the app credentials.

## 0.3.1 - 2026-11-29

- **Version:** 0.3.1
- **Date:** 2026-11-29
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter
- **Manifest version:** 0.3.1

### Main changes

- The CI test job had been red since 28 November 2026: `RuntimeError: httpx was already imported; call alias_httpx() before any import httpx`. The auto-loaded `respx` pytest plugin imported `httpx` before Home Assistant installed its `httpx2` alias – before `conftest.py` was even loaded. This is not an integration-code error and not a `httpx2` version problem.
- Fix: `addopts = "-p no:respx"` in `pyproject.toml`. Only the auto-loaded plugin is disabled; `pytest-homeassistant`'s HTTP mocks still use `respx` directly.
- No change to entities, MQTT behaviour or setup. Existing installations need no re-setup.

### Test bench / verification

Green: CI run `46257850276` for the PR state and the subsequent main run after merge – `test` with 61 passing tests and 76 % coverage, plus `hacs`, `hassfest` and CodeQL (`Analyze (python)`, `Analyze (actions)`). Locally on Windows, Ruff, Ruff format and MyPy are green; pytest cannot run there because the HA runner needs `fcntl`, so the test result is evidenced by CI (Ubuntu) only.

### Installation and upgrade

1. Add `https://github.com/Ebenhoeh80/ha-tsun-inverter` to HACS under **Integrations → Custom repositories** (if not already done).
2. Update "TSUN Inverter" to version 0.3.1 and restart Home Assistant.
3. Existing installations need no re-setup.

### Deutsche Fassung

CI-only-Patch: Das automatisch geladene `respx`-Pytest-Plugin importierte `httpx`, bevor Home Assistant den `httpx2`-Alias installierte. `addopts = "-p no:respx"` deaktiviert nur dieses Plugin; die Integration ist unverändert. CI-Lauf `46257850276` grün mit 61 Tests und 76 % Coverage; Ruff, Format und MyPy lokal grün.

## 0.3.0 - 2026-11-22

- **Version:** 0.3.0
- **Date:** 2026-11-22
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter
- **Manifest version:** 0.3.0

### Main changes

- Removed the `latest_version` option default; the GitHub query supplies the current release status. A legacy value from an old config entry remains as a fallback; `DEFAULT_VERSION` is only the initial value until the first query.
- Coordinator with `PARALLEL_UPDATES` and runtime data via `entry.runtime_data` instead of `hass.data`.
- Added a device-remove hook so that removed devices also disappear from the registry.
- Numeric sensors now return real numbers instead of formatted strings; power values use the device class `power`, the update entity uses `firmware`.
- Icons and entity names come from the translation files.
- Diagnostics include `last_seen` per node and continue to reliably redact sensitive values.
- Availability is calculated per node; a node cap and payload depth limit curb registry and memory growth.
- Tests import real Home Assistant classes with `pytest-homeassistant`; global fake modules in `sys.modules` were removed.
- CI: root `pyproject.toml` for Ruff, additional `ruff format --check`, exactly pinned Python packages, pinned HACS/Hassfest refs, `permissions: contents: read` and timeouts.
- Documentation correction: contradictory old statements from 0.2.x were struck through with date and reason, not deleted.

### Test bench / verification

Green locally: 61 tests, Ruff lint, Ruff format, MyPy and Coverage (76 % of the integration files). CI run `45051181152` for commit `2e721df` was green after the push (jobs `test`, `hacs`, `hassfest`); only non-blocking notes about manifest categories and Node-20 actions. (confirmed 22.11.2026)

### Installation and upgrade

1. Add `https://github.com/Ebenhoeh80/ha-tsun-inverter` in HACS under **Integrations → Custom repositories** (if not already done).
2. Update "TSUN Inverter" to version 0.3.0 and restart Home Assistant.
3. For an existing installation, no new setup dialog is required.

## 0.2.4 - 2026-11-22

### Release information

- **Version:** 0.2.4
- **Date:** 2026-11-22
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter
- **Prerequisite:** Home Assistant 2024.11.0 or newer, configured MQTT integration

### Main changes

This version improves ~~two points~~ (corrected 22.11.2026: there are three points) in line with Home Assistant best practices:

- **AT command rate and access mode:** `at_rate_limit` now uses `RestoreNumber`, `acl_mode` combines `SelectEntity` and `RestoreEntity`. A set value is retained after a HA restart; implausible stored values are discarded. ~~The first version of these notes named `RestoreSelect`.~~ (corrected 22.11.2026: `RestoreSelect` does not exist in Home Assistant; the authoritative mechanisms are `RestoreNumber` and `SelectEntity` + `RestoreEntity`.)
- **Latest version:** The update entity queries the current GitHub release (at startup and every 6 hours) and shows the version, release page and description. ~~A manually set value in the options is retained as an offline fallback.~~ (corrected 22.11.2026: with 0.3.0 the option value `latest_version` was removed; only a legacy value from an old config entry remains as a fallback.)
- **Control commands:** MQTT commands are sent with `retain=false` so that an old command does not take effect again after a proxy restart.

The changes from 0.2.2 and 0.2.3 remain valid unchanged.

### Installation and upgrade

1. Add `https://github.com/Ebenhoeh80/ha-tsun-inverter` in HACS under **Integrations → Custom repositories** (if not already done).
2. Update "TSUN Inverter" to version 0.2.4 and restart Home Assistant.
3. For an existing installation, no new setup dialog is required.

**Upgrade note:** Anyone who used 0.2.1 with the old default node `inverter` will then see the old update entity and its associated device as "unavailable" in the HA entity registry. The placeholder is now ignored and the update entity has a node-independent unique ID. The orphaned entries can be removed manually under **Settings → Devices & services → Entities/Devices**; automatic cleanup is not included in this version.

For a new installation: **Settings → Devices & services → Add integration** → select "TSUN Inverter" and confirm the setup. Host, port and credentials are not needed.

### Test bench

~~43/43 pytest tests, ruff, mypy (20 files) and compileall green locally. GitHub CI `test`, `hacs` and `hassfest` green for the release commit.~~ (corrected 22.11.2026: the figures and the green CI status could not be verified for 0.2.4; there is no confirmed CI run for this state.)

### Notes

- During development the repository was named `ha-tsun-gen3-proxy` and was renamed to `ha-tsun-inverter` before publication; please update HACS entries that use the old URL.
- If the proxy itself publishes MQTT discovery, duplicate entities can occur. Disable discovery in the proxy or ignore the automatically generated MQTT entities.
- `at_rate_limit` and `acl_mode` send MQTT commands for which the upstream proxy currently defines no matching topics. The commands are therefore ineffective, but are no longer retained.
- During the HA live check on 22.11.2026 the integration was loaded, but no `tsun/#` data arrived. Without a data stream, no sensors or devices are created – this is expected. The update entity in the installation came from HACS (marketplace platform), not from this integration.

### Older versions

- **0.2.3** (2026-11-22): Corrected the name in the setup dialog to "TSUN Inverter".
- **0.2.2** (2026-11-22): Made license, UX and MQTT availability fixes available as a HACS release.
- **0.2.1** (2026-11-22): Corrected the PV values from `tsun/<node>/input`, the version display and the manifest.
- **0.2.0** (2026-11-22): First stable HACS version with real entities and CI. The prerelease `v0.2.0-rc1` was temporarily red (MyPy `ConfigFlowResult`, missing HACS topics) and has been replaced.
- **0.1.0** (2026-11-21): Published in the fork `Ebenhoeh80/tsun-gen3-proxy`, but functionally only a scaffold with placeholder tests and an unwired MQTT handler. The release text at the time described features (aiomqtt, MQTT discovery, repair flow) that never existed in that form. The original text is preserved unchanged in `raw/projekte/tsun/RELEASE_NOTES.md` and in the fork's Git history.
