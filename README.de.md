# TSUN Inverter – Home-Assistant-Integration

[![Sponsor auf GitHub](https://img.shields.io/badge/%E2%9D%A4%20Sponsor%20auf%20GitHub-EA4AAA?style=for-the-badge&logo=githubsponsors&logoColor=white)](https://github.com/sponsors/Ebenhoeh80)
[![Über PayPal spenden](https://img.shields.io/badge/%E2%9D%A4%20Über%20PayPal%20spenden-00457C.svg?style=for-the-badge&logo=paypal&logoColor=white)](https://www.paypal.com/pool/9p84qTHCFr?sr=wccr)
[![Buy Me a Coffee](https://img.shields.io/badge/%E2%98%95%20Buy%20me%20a%20coffee-FFDD00.svg?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/daneben)

[English](README.md) · Deutsch · [Français](README.fr.md) · [Español](README.es.md)


[![HACS Custom Repository](https://img.shields.io/badge/HACS-custom-orange.svg)](https://hacs.xyz/docs/repositories)

Home-Assistant-Integration für TSUN-Gen3/Gen3+-Wechselrichter und Batterien. Sie unterstützt den lokalen [TSUN-Gen3-Proxy](https://github.com/s-allius/tsun-gen3-proxy) über MQTT und die TSUN-Smart-Cloud read-only. Die Integration stellt native PV-, Batterie- und Diagnoseentitäten bereit.

## Voraussetzungen

### MQTT-Datenquelle
- Home Assistant 2024.11.0 oder neuer (wegen `ConfigFlowResult` und Koordinator-Config-Entry)
- Die MQTT-Integration von Home Assistant muss konfiguriert sein
- Ein laufender TSUN-Gen3-Proxy, der seine Daten an denselben Broker veröffentlicht (Standard-Topic `tsun/<node_id>/<group>`)

### TSUN-Smart-Cloud-Datenquelle
- Ein gültiges TSUN-Smart-App-Konto
- Die Anlage und der Wechselrichter müssen in diesem Konto sichtbar sein
- Internetzugang zu `pro.talent-monitoring.com`

Cloud-Anmeldedaten werden nicht im Klartext gespeichert: Das Passwort wird vor dem Speichern im HA-Konfigurationseintrag als SHA-256-Hash verarbeitet.

## Installation über HACS

1. HACS → **Integrationen** → Menü (⋮) → **Benutzerdefinierte Repositories**.
2. `https://github.com/Ebenhoeh80/ha-tsun-inverter` als Typ **Integration** hinzufügen.
3. „TSUN Inverter" suchen, installieren und Home Assistant neu starten.
4. **Einstellungen → Geräte & Dienste → Integration hinzufügen** → „TSUN Inverter" auswählen.
5. Die Datenquelle wählen:
   - **MQTT-Proxy:** Einrichtung bestätigen. Die vorhandene Home-Assistant-MQTT-Integration erkennt Wechselrichter automatisch.
   - **TSUN-Smart-Cloud:** App-Kontozugang, gegebenenfalls die Anlage und ein Abfrageintervall von 10 bis 180 Sekunden auswählen.

## Manuelle Installation

`custom_components/tsun/` in das Verzeichnis `config/custom_components/` der Home-Assistant-Installation kopieren und HA neu starten.

## Bereitgestellte Entitäten

| Plattform | Entität |
|---|---|
| Sensor | Nennleistung, Tageserzeugung, Gesamterzeugung |
| Sensor (Cloud) | PV-Leistung, PV heute/Monat/Jahr/Gesamt, MPPT 1/2 Leistung/Spannung/Strom und Ertrag, Temperatur, Batterie-Ladestand/-leistung, Restenergie, Hausverbrauch, Netzleistung |
| Sensor (Diagnose) | Softwarefehler, blockierte AT-Befehle, MQTT-Zähler |
| Binärsensor | Online-Status |
| Number | AT-Befehlsrate |
| Select | AT-Zugriffsmodus |
| Update | Bekannte Version der Integration |

Neue Knoten werden automatisch erkannt, sobald der Proxy Daten veröffentlicht. Es werden höchstens 16 Knoten übernommen; der konfigurierte Knoten hat Vorrang.

> **Hinweis zu Number/Select:** Die beiden Steuerelemente senden die Topics `set_at_rate_limit` und `set_acl_mode` an den Proxy. Für die derzeit eingesetzte Upstream-Version ist keine verlässliche Wirkung dieser Befehle dokumentiert. Solange der Proxy keine Bestätigung zurückmeldet, dienen die Entitäten nur als lokale Merkwerte und können die tatsächliche Konfiguration des Wechselrichters nicht ändern. Ein Publish-Fehler wird geloggt und der Wert nicht optimistisch übernommen.

## Hinweis zu doppelten Entitäten

Der Proxy kann selbst MQTT-Discovery-Nachrichten veröffentlichen. Wenn beide Mechanismen aktiv sind, entstehen doppelte Entitäten. Entweder die Discovery im Proxy deaktivieren (`ha.discovery_prefix` auf einen unbenutzten Wert setzen) oder die automatisch erzeugten MQTT-Entitäten in Home Assistant ignorieren.

## Technische Dokumentation

- [Cloud-API-Vertrag](docs/API.de.md)
- [Architektur](docs/ARCHITECTURE.de.md)
- [English API documentation](docs/API.md)
- [English architecture documentation](docs/ARCHITECTURE.md)

## Entwicklung

Lokale Prüfung und GitHub-CI verwenden dieselben gepinnten Werkzeuge (Ruff 0.17.6, MyPy 2.4.1, pytest 9.0.3, Home Assistant 2026.11.2). Home Assistant 2026.11 verlangt Python ≥ 3.14.2. Die Root-`pyproject.toml` enthält die Ruff-Regeln, Formatierungsoptionen und `asyncio_mode = "auto"` für `pytest-homeassistant`.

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

Die Tests importieren echte Home-Assistant-Klassen und laufen mit `pytest-homeassistant` (2026.11.2). Globale Fake-Module in `sys.modules` gibt es bewusst nicht; HA-Objekte werden dort, wo nötig, gezielt mit `unittest.mock` ersetzt. `--source` wird als Dateipfad angegeben: als Paketname würde Coverage `custom_components.tsun` vor Messbeginn importieren und fälschlich 0 % melden.

## ❤️ Dieses Projekt unterstützen

<div align="center">

**Ich entwickle und pflege dieses Projekt in meiner Freizeit und trage die laufenden Kosten selbst – meine Zeit, Strom, Werkzeuge und IT-Ausstattung.**

Sponsoring ist freiwillig und begründet keinen Anspruch auf Support, Funktionen oder Antwortzeiten. Jeder Beitrag, egal wie klein, hilft. Vielen Dank! 🙏

<a href="https://github.com/sponsors/Ebenhoeh80">
  <img src="https://img.shields.io/badge/%E2%9D%A4%20Auf%20GitHub%20sponsern-EA4AAA?style=for-the-badge&logo=githubsponsors&logoColor=white" alt="GitHub Sponsors" height="42">
</a>
<a href="https://www.paypal.com/pool/9p84qTHCFr?sr=wccr">
  <img src="https://img.shields.io/badge/%E2%9D%A4%20Spenden%20via%20PayPal-PayPal-00457C?style=for-the-badge&logo=paypal&logoColor=white" alt="Spenden via PayPal" height="42">
</a>
<a href="https://buymeacoffee.com/daneben">
  <img src="https://img.shields.io/badge/%E2%98%95%20Spendier%20mir%20einen%20Kaffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black" alt="Buy Me a Coffee" height="42">
</a>

</div>

## Lizenz

MIT. Der TSUN-Gen3-Proxy selbst bleibt unter seiner ursprünglichen Lizenz.
