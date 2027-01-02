<p align="center">
  <img src="custom_components/tsun/brand/icon@2x.png" alt="TSUN Inverter" width="128">
</p>

<h1 align="center">TSUN Inverter für Home Assistant</h1>

<p align="center">
  <a href="https://github.com/sponsors/Ebenhoeh80"><img src="https://img.shields.io/badge/%E2%9D%A4%20Sponsor%20auf%20GitHub-EA4AAA?style=for-the-badge&logo=githubsponsors&logoColor=white" alt="Sponsor auf GitHub"></a>
  <a href="https://www.paypal.com/pool/9p84qTHCFr?sr=wccr"><img src="https://img.shields.io/badge/%E2%9D%A4%20Über%20PayPal%20spenden-00457C.svg?style=for-the-badge&logo=paypal&logoColor=white" alt="Über PayPal spenden"></a>
  <a href="https://buymeacoffee.com/daneben"><img src="https://img.shields.io/badge/%E2%98%95%20Buy%20me%20a%20coffee-FFDD00.svg?style=for-the-badge&logo=buymeacoffee&logoColor=black" alt="Buy Me a Coffee"></a>
</p>

<p align="center">
  <a href="https://my.home-assistant.io/redirect/marketplace_repository/?owner=Ebenhoeh80&repository=ha-tsun-inverter&category=integration"><img src="https://my.home-assistant.io/badges/marketplace_repository.svg" alt="Repository im Marketplace öffnen"></a>
  <a href="https://hacs.xyz/docs/repositories"><img src="https://img.shields.io/badge/HACS-custom-orange.svg?style=for-the-badge" alt="HACS Custom Repository"></a>
  <a href="https://github.com/Ebenhoeh80/ha-tsun-inverter/releases"><img src="https://img.shields.io/github/v/release/Ebenhoeh80/ha-tsun-inverter?style=for-the-badge" alt="GitHub Release"></a>
  <a href="https://github.com/Ebenhoeh80/ha-tsun-inverter/releases"><img src="https://img.shields.io/github/downloads/Ebenhoeh80/ha-tsun-inverter/total?style=for-the-badge&label=Downloads" alt="Release-Downloads"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/Lizenz-MIT-green.svg?style=for-the-badge" alt="Lizenz: MIT"></a>
</p>

<p align="center"><strong><a href="README.md">English</a> · Deutsch · <a href="README.fr.md">Français</a> · <a href="README.es.md">Español</a></strong></p>

Home-Assistant-Integration für TSUN-Gen3/Gen3+-Wechselrichter und Batterien. Sie unterstützt den lokalen [TSUN-Gen3-Proxy](https://github.com/s-allius/tsun-gen3-proxy) über MQTT und die TSUN-Smart-Cloud read-only. Die Integration stellt native PV-, Batterie- und Diagnoseentitäten bereit.

## Schnellstart

1. Integration über Marketplace oder HACS installieren und Home Assistant neu starten.
2. **Einstellungen → Geräte & Dienste → Integration hinzufügen** öffnen und **TSUN Inverter** auswählen.
3. Datenquelle **MQTT-Proxy** oder **TSUN-Smart-Cloud** wählen.
4. Bei MQTT die Topics unter `tsun/#` prüfen; bei Cloud App-Zugangsdaten und Anlage auswählen.
5. Das erzeugte Gerät öffnen und prüfen, ob PV-, Batterie-, Diagnose- oder Statusentitäten erscheinen.

## Umfang und Grenzen

Die Integration unterstützt lokale MQTT-Daten und read-only Cloud-Abfragen. Kein Modell-, Firmware- oder Proxy-Funktionssatz ist damit für jede Hardware garantiert. Number/Select sind derzeit lokale Merkwerte ohne bestätigten Wechselrichter-Schreibpfad. Firmware-Updates, Unlock und ferne Schreibkonfiguration gehören nicht zum unterstützten Umfang.

## Sicherheit und Datenschutz

- MQTT-Zugangsdaten und Topics lokal am Broker halten und einen öffentlichen Broker vermeiden.
- Das Cloud-Anmeldepasswort wird vor Speicherung in Home Assistant als SHA-256-Hash verarbeitet.
- Die Cloud-Kommunikation ist read-only; kein Unlock-, Firmware- oder Konfigurations-Schreibpfad wird bereitgestellt.
- Kontodaten, Token, Seriennummern, Stations-IDs, private Broker-IP-Adressen und MQTT-Zugangsdaten vor öffentlichen Berichten entfernen.
- Die Deinstallation löscht den Config-Entry, nicht Broker-, Proxy- oder Cloud-Konfigurationen.

## Verifikation und Evidenz

- **verified:** wiederholt oder unabhängig geprüft.
- **measured:** Live-/Hardware-Messung mit Datum/Kontext.
- **derived:** aus Beobachtungen berechnet oder abgeleitet.
- **hypothesis:** plausibel, aber unbestätigt.
- **unknown:** keine Evidenz; kein Kompatibilitätsversprechen.

Unit-Tests und gepinnte Testwerkzeuge prüfen lokalen Code. Live-Cloud-, HAOS- und Firmware-/Modellkompatibilität bleiben separat zu verifizieren.

## Highlights

| | |
|---|---|
| ☁️ **Cloud-Anmeldung** — Benutzername/Passwort und Anlagenerkennung | ⚡ **PV und MPPT** — Leistung, Spannung, Strom und Ertrag, soweit die Cloud sie liefert |
| 🔋 **Dynamische Batterie-Entitäten** — nur tatsächlich gelieferte Felder | 📈 **Marketplace-/HACS-fähig** — Manifest, Kategorien, Brand-Assets und Release-Metadaten |
| 🔄 **Reconfigure** — Anlage oder Abfrageintervall ändern, ohne den Eintrag neu anzulegen | 🛡️ **Read-only** — kein Unlock-, Firmware-Update- oder Konfigurations-Schreibpfad |

## Voraussetzungen

### MQTT-Datenquelle
- Home Assistant 2026.6.0 oder neuer (wegen `RepairsFlowResult` im Cloud-Reparaturablauf)
- Die MQTT-Integration von Home Assistant muss konfiguriert sein
- Ein laufender TSUN-Gen3-Proxy, der seine Daten an denselben Broker veröffentlicht (Standard-Topic `tsun/<node_id>/<group>`)

### TSUN-Smart-Cloud-Datenquelle
- Ein gültiges TSUN-Smart-App-Konto
- Die Anlage und der Wechselrichter müssen in diesem Konto sichtbar sein
- Internetzugang zu `pro.talent-monitoring.com`

Cloud-Anmeldedaten werden nicht im Klartext gespeichert: Das Passwort wird vor dem Speichern im HA-Konfigurationseintrag als SHA-256-Hash verarbeitet.

## Installation über Marketplace oder HACS

### Home Assistant 2026.11 und neuer

1. **Einstellungen → Marketplace** öffnen.
2. Nach „TSUN Inverter" suchen und das Repository installieren.
3. Bei Bedarf Home Assistant neu starten.
4. **Einstellungen → Geräte & Dienste → Integration hinzufügen** → „TSUN Inverter" auswählen.

Direktlink:

[![Repository im Marketplace öffnen](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=Ebenhoeh80&repository=ha-tsun-inverter&category=integration)

Falls das Repository noch nicht im Katalog erscheint: **Marketplace → ⋮ → Benutzerdefinierte Repositories** und folgende URL hinzufügen:

```text
https://github.com/Ebenhoeh80/ha-tsun-inverter
```

### Home Assistant 2026.6 bis 2026.10

1. HACS → **Integrationen** öffnen.
2. Menü (⋮) → **Benutzerdefinierte Repositories**.
3. Die Repository-URL als Typ **Integration** hinzufügen.
4. „TSUN Inverter" installieren und Home Assistant neu starten.

### Datenquelle wählen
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
| Update | Bekannte Version der Integration (MQTT und Cloud) |

Neue Knoten werden automatisch erkannt, sobald der Proxy Daten veröffentlicht. Es werden höchstens 16 Knoten übernommen; der konfigurierte Knoten hat Vorrang.


## Hinweis zu doppelten Entitäten

Der Proxy kann selbst MQTT-Discovery-Nachrichten veröffentlichen. Wenn beide Mechanismen aktiv sind, entstehen doppelte Entitäten. Entweder die Discovery im Proxy deaktivieren (`ha.discovery_prefix` auf einen unbenutzten Wert setzen) oder die automatisch erzeugten MQTT-Entitäten in Home Assistant ignorieren.

## Use-Cases

- Live-PV-, Batterie-, Zähler- und MPPT-Werte im Energie-Dashboard oder in einer eigenen Ansicht anzeigen.
- Warnen, wenn ein Wechselrichter nicht mehr erreichbar ist oder Softwarefehler gemeldet werden.
- Tages-/Gesamtertrag, Batteriestatus und Hausverbrauch vergleichen.
- Die Integration-Version überwachen, ohne lokale oder Cloud-Gerätekonfiguration zu ändern.

## Automationsbeispiel

```yaml
automation:
  - alias: "Warnen, wenn der TSUN-Wechselrichter offline ist"
    triggers:
      - trigger: state
        entity_id: binary_sensor.tsun_inv_1_online
        to: "off"
        for:
          minutes: 10
    actions:
      - action: persistent_notification.create
        data:
          title: "TSUN-Wechselrichter offline"
          message: "Der TSUN-Wechselrichter ist seit 10 Minuten nicht verfügbar."
```

Die Entity-ID ist ein Beispiel. Verwende die tatsächliche Entity-ID unter **Einstellungen → Geräte & Dienste**.

## Troubleshooting

- **Keine Entitäten:** MQTT-Themen unter `tsun/#` prüfen oder Cloud-Anmeldung, Anlagenauswahl und Kontozugriff bestätigen.
- **Cloud-Anmeldung schlägt fehl:** den Reauth-Reparaturablauf verwenden und App-Zugangsdaten prüfen.
- **Veraltete Werte:** Cloud-Abfrageintervall abwarten oder MQTT-Proxy und Broker-Verbindung prüfen.
- **Doppelte Entitäten:** Proxy-MQTT-Discovery deaktivieren oder doppelte MQTT-Entitäten entfernen.
- **Entfernte Entitäten nach dem Upgrade:** Die entfernten AT-Rate- und Zugriffsmodus-Entitäten können als verwaiste Einträge im Entity-Register verbleiben; diese unter **Einstellungen → Geräte & Dienste → Entitäten** manuell löschen.


## Deinstallation

Die Integration unter **Einstellungen → Geräte & Dienste → Geräte** entfernen und den TSUN-Config-Entry löschen. Nach dem Entladen werden MQTT-Proxy-Themen nicht weiter konsumiert. Cloud-, MQTT- oder Gerätekonfigurationen werden nicht automatisch gelöscht.

## Dokumentation

- [Dokumentationsübersicht](docs/README.md)
- [Cloud-API-Vertrag](docs/API.de.md)
- [Architektur](docs/ARCHITECTURE.de.md)
- [English API documentation](docs/API.md)
- [English architecture documentation](docs/ARCHITECTURE.md)
- [Marketplace- und HACS-Katalogaufnahme](docs/MARKETPLACE.de.md)
- [Sicherheitsrichtlinie](SECURITY.md)
- [Mitwirken](CONTRIBUTING.md)
- [Support](SUPPORT.md)
- [Changelog](CHANGELOG.de.md)

## Mitwirken

Siehe [CONTRIBUTING.md](CONTRIBUTING.md) und führe die gepinnten lokalen Prüfungen aus. Datenschutz- und Evidenzregeln gelten für Code, Tests, Logs und öffentliche Berichte.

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

## Support

Vorbereitung und Kanalregeln siehe [SUPPORT.md](SUPPORT.md). Sicherheitslücken privat gemäß [SECURITY.md](SECURITY.md) melden.

## Lizenz

MIT. Der TSUN-Gen3-Proxy selbst bleibt unter seiner ursprünglichen Lizenz.
