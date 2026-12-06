# TSUN Inverter – Home Assistant Integration

[![Sponsor on GitHub](https://img.shields.io/badge/%E2%9D%A4%20Sponsor%20on%20GitHub-EA4AAA?style=for-the-badge&logo=githubsponsors&logoColor=white)](https://github.com/sponsors/Ebenhoeh80)
[![Donate via PayPal](https://img.shields.io/badge/%E2%9D%A4%20Donate-PayPal-00457C.svg?style=for-the-badge&logo=paypal&logoColor=white)](https://www.paypal.com/pool/9p84qTHCFr?sr=wccr)
[![Buy Me a Coffee](https://img.shields.io/badge/%E2%98%95%20Buy%20me%20a%20coffee-FFDD00.svg?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/daneben)

English · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md)


[![HACS Custom Repository](https://img.shields.io/badge/HACS-custom-orange.svg)](https://hacs.xyz/docs/repositories)

Home Assistant integration for TSUN Gen3/Gen3+ inverters and batteries. It reads the measurements of the
[TSUN Gen3 proxy](https://github.com/s-allius/tsun-gen3-proxy) via MQTT and exposes them as native Home
Assistant entities.

## Prerequisites

- Home Assistant 2024.11.0 or newer (required for `ConfigFlowResult` and the coordinator config entry)
- The Home Assistant MQTT integration must be configured
- A running TSUN Gen3 proxy publishing its data to the same broker (default topic `tsun/<node_id>/<group>`)

## Installation via HACS

1. HACS → **Integrations** → menu (⋮) → **Custom repositories**.
2. Add `https://github.com/Ebenhoeh80/ha-tsun-inverter` with type **Integration**.
3. Search for "TSUN Inverter", install it and restart Home Assistant.
4. **Settings → Devices & services → Add integration** → select "TSUN Inverter".
5. Confirm the setup. Host, port, credentials and node ID are not required: the connection uses the
   already configured Home Assistant MQTT integration, and inverters are detected automatically.

## Manual installation

Copy `custom_components/tsun/` into the `config/custom_components/` directory of your Home Assistant
installation and restart HA.

## Provided entities

| Platform | Entity |
|---|---|
| Sensor | Rated power, daily generation, total generation |
| Sensor (diagnostic) | Software errors, blocked AT commands, MQTT counters |
| Binary sensor | Online status |
| Number | AT command rate |
| Select | AT access mode |
| Update | Known version of the integration |

New nodes are detected automatically as soon as the proxy publishes data. At most 16 nodes are adopted;
the configured node takes priority.

> **Note on Number/Select:** The two controls send the topics `set_at_rate_limit` and `set_acl_mode` to
> the proxy. For the currently used upstream version, no reliable effect of these commands is documented.
> As long as the proxy does not confirm them, the entities only serve as local remembered values and
> cannot change the inverter's actual configuration. A publishing error is logged and the value is not
> accepted optimistically.

## Note on duplicate entities

The proxy can publish MQTT discovery messages itself. If both mechanisms are active, duplicate entities
are created. Either disable discovery in the proxy (set `ha.discovery_prefix` to an unused value) or ignore
the automatically created MQTT entities in Home Assistant.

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

## License

MIT. The TSUN Gen3 proxy itself remains under its original license.
