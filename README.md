<p align="center">
  <img src="custom_components/tsun/brand/icon@2x.png" alt="TSUN Inverter" width="128">
</p>

<h1 align="center">TSUN Inverter for Home Assistant</h1>

<p align="center">
  <a href="https://github.com/sponsors/Ebenhoeh80"><img src="https://img.shields.io/badge/%E2%9D%A4%20Sponsor%20on%20GitHub-EA4AAA?style=for-the-badge&logo=githubsponsors&logoColor=white" alt="Sponsor on GitHub"></a>
  <a href="https://www.paypal.com/pool/9p84qTHCFr?sr=wccr"><img src="https://img.shields.io/badge/%E2%9D%A4%20Donate-PayPal-00457C.svg?style=for-the-badge&logo=paypal&logoColor=white" alt="Donate via PayPal"></a>
  <a href="https://buymeacoffee.com/daneben"><img src="https://img.shields.io/badge/%E2%98%95%20Buy%20me%20a%20coffee-FFDD00.svg?style=for-the-badge&logo=buymeacoffee&logoColor=black" alt="Buy Me a Coffee"></a>
</p>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/marketplace_repository/?owner=Ebenhoeh80&repository=ha-tsun-inverter&category=integration"><img src="https://my.home-assistant.io/badges/marketplace_repository.svg" alt="Open in Marketplace"></a>
  <a href="https://hacs.xyz/docs/repositories"><img src="https://img.shields.io/badge/HACS-custom-orange.svg?style=for-the-badge" alt="HACS Custom Repository"></a>
  <a href="https://github.com/Ebenhoeh80/ha-tsun-inverter/releases"><img src="https://img.shields.io/github/v/release/Ebenhoeh80/ha-tsun-inverter?style=for-the-badge" alt="GitHub Release"></a>
  <a href="https://github.com/Ebenhoeh80/ha-tsun-inverter/releases"><img src="https://img.shields.io/github/downloads/Ebenhoeh80/ha-tsun-inverter/total?style=for-the-badge&label=Downloads" alt="Release downloads"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge" alt="License: MIT"></a>
</p>

<p align="center"><strong>English · <a href="README.de.md">Deutsch</a> · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a></strong></p>

Home Assistant integration for TSUN Gen3/Gen3+ inverters and batteries. It supports the local
[TSUN Gen3 proxy](https://github.com/s-allius/tsun-gen3-proxy) via MQTT and the read-only TSUN Smart
cloud API. It exposes native PV, battery and diagnostic entities.

## Quick start

1. Install the integration through the Marketplace/HACS instructions below and restart Home Assistant.
2. Open **Settings → Devices & services → Add integration** and select **TSUN Inverter**.
3. Choose **MQTT proxy** or **TSUN Smart cloud**.
4. For MQTT, verify topics under `tsun/#`; for cloud, enter the app-account credentials and select the plant.
5. Open the created device and confirm that the expected PV, battery, diagnostic or binary-sensor entities appear.

## Requirements

- Home Assistant 2024.11.0 or newer for the integration API used here.
- MQTT source: configured MQTT integration, broker and a running proxy.
- Cloud source: valid app account, visible plant/inverter and internet access to `pro.talent-monitoring.com`.
- Network access must allow the proxy or Home Assistant to reach only the endpoints required for the selected source.

## Scope and limits

This integration provides local MQTT readings and read-only cloud data. It does not verify or promise every TSUN model, firmware or proxy feature. Number/Select entities are currently local remembered values and do not have a confirmed inverter-write effect. Firmware updates, unlock actions and remote configuration writes are outside the supported integration scope.

## Highlights

| | |
|---|---|
| ☁️ **Cloud login** — Username/password setup and plant discovery | ⚡ **PV and MPPT** — Power, voltage, current and generation values where the cloud provides them |
| 🔋 **Dynamic battery entities** — Only fields actually delivered by the account are created | 📈 **HACS/Marketplace ready** — Valid manifest, categories, brand assets and release metadata |
| 🔄 **Reconfigure** — Change the plant or polling interval without recreating the entry | 🛡️ **Read-only** — No unlock, firmware update or configuration write path |


## Prerequisites

### MQTT source
- Home Assistant 2026.6.0 or newer (required for `RepairsFlowResult` in the cloud repair flow)
- The Home Assistant MQTT integration must be configured
- A running TSUN Gen3 proxy publishing its data to the same broker (default topic `tsun/<node_id>/<group>`)

### TSUN Smart cloud source
- A valid TSUN Smart app account
- The plant and inverter visible in that account
- Internet access to `pro.talent-monitoring.com`

Cloud credentials are not written in plaintext to the integration: the login password is converted to a SHA-256 hash before the HA config entry stores it.

## Installation via Marketplace or HACS

### Home Assistant 2026.11 and newer

Use the built-in Marketplace:

1. Open **Settings → Marketplace**.
2. Search for "TSUN Inverter".
3. Open the repository and select **Install**.
4. Restart Home Assistant if prompted.
5. Open **Settings → Devices & services → Add integration** and select "TSUN Inverter".

Or open this repository directly:

[![Open in Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=Ebenhoeh80&repository=ha-tsun-inverter&category=integration)

If it is not listed in the catalog yet, use **Settings → Marketplace → ⋮ → Custom repositories** and add:

```text
https://github.com/Ebenhoeh80/ha-tsun-inverter
```

### Home Assistant 2026.6 to 2026.10

1. Open HACS → **Integrations**.
2. Open the menu (⋮) → **Custom repositories**.
3. Add the repository URL with type **Integration**.
4. Install "TSUN Inverter" and restart Home Assistant.

After installation, choose the data source:

- **MQTT proxy:** confirm the setup. The existing Home Assistant MQTT integration detects inverters automatically.
- **TSUN Smart cloud:** enter the app account credentials, select the plant if needed, and choose a polling interval from 10 to 180 seconds.

## Manual installation

Copy `custom_components/tsun/` into the `config/custom_components/` directory of your Home Assistant
installation and restart HA.

## Provided entities

| Platform | Entity |
|---|---|
| Sensor | Rated power, daily generation, total generation |
| Sensor (cloud) | PV power, PV today/month/year/total, MPPT 1/2 power/voltage/current and generation, temperature, battery SOC/power, remaining energy, house consumption, grid power |
| Sensor (diagnostic) | Software errors, blocked AT commands, MQTT counters |
| Binary sensor | Online status |
| Update | Known version of the integration (MQTT and cloud) |

New nodes are detected automatically as soon as the proxy publishes data. At most 16 nodes are adopted;
the configured node takes priority.


## Note on duplicate entities

The proxy can publish MQTT discovery messages itself. If both mechanisms are active, duplicate entities
are created. Either disable discovery in the proxy (set `ha.discovery_prefix` to an unused value) or ignore
the automatically created MQTT entities in Home Assistant.

## Use cases

- Display live PV, battery, meter and MPPT values on an Energy dashboard or custom view.
- Alert when an inverter becomes unavailable or when software errors are reported.
- Compare daily and total generation, battery state and house consumption.
- Monitor the integration version without changing local or cloud device configuration.

## Automation example

```yaml
automation:
  - alias: "Alert when the TSUN inverter goes offline"
    triggers:
      - trigger: state
        entity_id: binary_sensor.tsun_inv_1_online
        to: "off"
        for:
          minutes: 10
    actions:
      - action: persistent_notification.create
        data:
          title: "TSUN inverter offline"
          message: "The TSUN inverter has not been available for 10 minutes."
```

The entity ID is an example; use the actual entity ID from **Settings → Devices & services**.

## Troubleshooting

- **No entities:** confirm MQTT topics under `tsun/#`, or verify cloud login, station selection and account access.
- **Cloud authentication fails:** use the reauthentication repair, then check the app credentials.
- **Stale values:** wait for the configured cloud poll interval or check the MQTT proxy and broker connection.
- **Duplicate entities:** disable proxy MQTT discovery or remove the duplicate MQTT entities.
- **Removed entities after upgrading:** the removed AT rate and access-mode entities may remain as orphaned entries in the entity registry; delete them manually under **Settings → Devices & services → Entities**.

## Security and privacy

- MQTT credentials and proxy topics stay on the local broker; use authentication and private network access rather than a public broker.
- Cloud login passwords are converted to a SHA-256 hash before storage in the Home Assistant config entry.
- Cloud communication is read-only in this integration: no unlock, firmware update or remote configuration-write path is exposed.
- Do not publish account data, tokens, serial numbers, MQTT credentials or private broker IP addresses. Remove identifiers from logs and screenshots before reporting issues.
- Removal deletes the integration/config entry state but does not delete proxy, broker or cloud account configuration.

## Verification and evidence

Evidence labels distinguish public claims: `verified` means repeatedly or independently checked, `measured` means live or hardware observation, `derived` means calculated from observed values, `hypothesis` means unconfirmed and `unknown` means no evidence.

Existing unit tests and the pinned test environment are verification evidence for local code behavior. Live cloud behavior, HAOS behavior and firmware/model compatibility must be checked separately; this README does not turn implementation presence into an assurance of all device support.

## Removal

Remove the integration under **Settings → Devices & services → Devices**, then delete the TSUN config entry. MQTT proxy topics stop being consumed after the entry is unloaded. No cloud, MQTT or device configuration is deleted automatically.

## Documentation

- [Documentation index](docs/README.md)
- [Cloud API contract](docs/API.md)
- [Architecture](docs/ARCHITECTURE.md)
- [German API documentation](docs/API.de.md)
- [German architecture documentation](docs/ARCHITECTURE.de.md)
- [Marketplace and HACS catalog readiness](docs/MARKETPLACE.md)
- [Security policy](SECURITY.md)
- [Contributing](CONTRIBUTING.md)
- [Support](SUPPORT.md)
- [Changelog](CHANGELOG.md)

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md), keep changes focused and run the pinned local checks. Privacy and evidence rules apply to code, tests, logs and public reports.

## Development

Local checks and GitHub CI use the same pinned tools (Ruff 0.17.6, MyPy 2.4.1, pytest 9.0.3, Home Assistant
2026.11.2). Home Assistant 2026.11 requires Python ≥ 3.14.2. The root `pyproject.toml` contains the Ruff
rules, formatting options and `asyncio_mode = "auto"` for `pytest-homeassistant`.

```bash
python -m pip install \
  coverage==7.17.4 \
  pytest==9.0.3 \
  pytest-asyncio==1.4.0 \
  ruff==0.17.6 \
  mypy==2.4.1 \
  homeassistant==2026.11.2 \
  pytest-homeassistant==2026.11.2 \
  probatio==0.13.0 \
  voluptuous==0.16.0
```

```bash
ruff check custom_components/tsun
ruff format --check custom_components/tsun
mypy custom_components/tsun --ignore-missing-imports --explicit-package-bases
coverage run --source=custom_components/tsun --omit=*/tests/* \
  -m pytest custom_components/tsun/tests -q --tb=short
coverage report -m
```

The tests import real Home Assistant classes and run with `pytest-homeassistant` (2026.11.2). There are
deliberately no global fake modules in `sys.modules`; HA objects are replaced with `unittest.mock` where
needed. `--source` is given as a file path: as a package name, coverage would import `custom_components.tsun`
before measurement starts and incorrectly report 0 %.

## ❤️ Support this project

<div align="center">

**I develop and maintain this project in my spare time and cover the running costs myself – my time,
electricity, tools and IT equipment.**

Sponsoring is voluntary and does not entitle you to support, features or response times. Every
contribution, however small, helps. Thank you! 🙏

<a href="https://github.com/sponsors/Ebenhoeh80">
  <img src="https://img.shields.io/badge/%E2%9D%A4%20Sponsor%20on%20GitHub-EA4AAA?style=for-the-badge&logo=githubsponsors&logoColor=white" alt="GitHub Sponsors" height="42">
</a>
<a href="https://www.paypal.com/pool/9p84qTHCFr?sr=wccr">
  <img src="https://img.shields.io/badge/%E2%9D%A4%20Donate%20via%20PayPal-PayPal-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="Donate via PayPal" height="42">
</a>
<a href="https://buymeacoffee.com/daneben">
  <img src="https://img.shields.io/badge/%E2%98%95%20Buy%20me%20a%20coffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black" alt="Buy Me a Coffee" height="42">
</a>

</div>

## Support

For issue preparation and channel guidance, see [SUPPORT.md](SUPPORT.md). Vulnerabilities must be reported privately as described in [SECURITY.md](SECURITY.md).

## License

MIT. The TSUN Gen3 proxy itself remains under its original license.
