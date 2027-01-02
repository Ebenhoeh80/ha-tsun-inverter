# Changelog

All notable changes to this project will be documented in this file.

## Unreleased

## 0.5.7 - 02.01.2027

- MQTT-Payloads begrenzen, fremde Knoten-Speicherpfade absichern und stale Knoten einmalig loggen.
- Wiederholungsversuche bei transienten Cloud-Login-/Requestfehlern und Reauth-Weiterleitung aus Detailabfragen ergänzt.
- Mehrere Cloud-Wechselrichter als separate Knoten, eintragsbezogene Diagnostics-Pseudonyme und strengere numerische Prüfung ergänzt.
- Malformed Reauth-Anlagen-ID, große Ganzzahlen, Heartbeat-Lifecycle und Proxy-only-Sensor-Regressionsabdeckung ergänzt.
- Verifikation: 111 Tests, Coverage 71 %, Ruff und MyPy grün.
- Live-HAOS-Gate: Snapshot `0694edd3`, Manifest `0.5.7`, Config Entry geladen, 18/18 Text-Laufzeitdateien identisch, PV/MPPT/Online-Werte gelesen, kein TSUN-Runtimefehler erneut aufgetreten.

## 0.5.6 - 02.01.2027

- Geteilte Cloud-Anlagendaten gehärtet: Malformierte IDs/Namen verursachen kein Setup-/Reconfigure-Fehler mehr.
- Cloud-Einträge laden jetzt auch die Update-Plattform; MQTT bleibt unverändert.
- Legacy-`latest_version`-Fallback bleibt durch Migration erhalten; stale Devices werden nur nach Alter entfernt.
- Nicht-endliche MQTT-Zahlen und unbekannte Netzstatuswerte werden verworfen bzw. nicht als online angenommen.
- Regressionsabdeckung für Stationen, Intervalle, finite Werte und stale Devices ergänzt; API-, Architektur- und Security-Doku aktualisiert.

## 0.5.5 - 2026-12-31

- Cloud-Reconfigure-Flow bricht bei fehlgeschlagener Anlagenerkennung mit `invalid_auth`, `cannot_connect` oder `no_stations` ab und wiederholt die Anlagensuche, statt bei einem ohne Anlage übermittelten Formular einen `KeyError` auszulösen.
- Nennleistungs-Sensor für MQTT-Proxy-Daten wiederhergestellt und für Cloud-Daten beibehalten.
- Mindestversion Home Assistant auf 2026.6.0 angehoben (`RepairsFlowResult`) und Cloud-Login-Troubleshooting ausschließlich auf den Reauthentifizierungsablauf verwiesen.

## 0.5.4 - 2026-12-30

- Unbestätigte AT-Befehlsrate-/Zugriffsmodus-Number-/Select-Entitäten und Option entfernt. Entfernte Entitäten können verwaiste Einträge im Entity-Register von Home Assistant hinterlassen; diese nach dem Upgrade bitte manuell löschen.
- Passwortfelder für Cloud-Einrichtung und erneute Anmeldung als Password-Selector ergänzt.
- Behebbares Home-Assistant-Reparatur-Issue für abgelehnte TSUN-Smart-Cloud-Zugangsdaten und dokumentierten Reauth-/Entfernungs-Lebenszyklus ergänzt.
- CodeQL-Protokollausnahme für den vom Anbieter geforderten SHA-256-Anmeldedigest ergänzt; nicht für Passwortspeicherung oder Credential-Härtung verwendet. Der frühere CodeQL-Befund wurde am 28.12.2026 nach Quell-/Datenflussprüfung als False Positive geschlossen.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/lang/en/).

[English](CHANGELOG.md) · [Deutsch](CHANGELOG.de.md)

## 0.5.3 - 2026-12-16

### Fixed

- Für die verbleibende Batterieenergie wird `state_class=total` statt einer mit `device_class=energy` inkompatiblen Mess-State-Class verwendet.
- `serial_number` wird als `DeviceInfo`-Dataclass-Feld übergeben statt über veraltete dict-artige Mutation.

### Verification

- Live-HAOS-Nachweis am 2026-12-16: v0.5.2 löste zwei Warnklassen aus. Der post-patch 0.5.3-Readback lud einen realen Y-Serie-Wechselrichter-Entry, behielt 29 Entitäten, meldete PV-Leistung `31,1 W`, AC-Spannung `224,8 V` und Wechselrichterstatus `on`. Verbleibende Batterieenergie meldet jetzt `state_class=total`; weder die State-Class-Warnung noch die `DeviceInfo.serial_number`-Mutationswarnung trat in der Post-Patch-Protokollsuche erneut auf.

### Fixed

- Für die verbleibende Batterieenergie wird `state_class=total` statt einer mit `device_class=energy` inkompatiblen Mess-State-Class verwendet.
- `serial_number` wird als `DeviceInfo`-Dataclass-Feld übergeben statt über veraltete dict-artige Mutation.

### Tests

- `requirements_test.txt` ergänzt für den verifizierten Python-3.14-/Home-Assistant-2026.11.2-Teststack. `habluetooth` ist für die pytest-HA-Fixture-Kompatibilität auf 9.0.0 gepinnt.

### Verification

- Live-HAOS-Nachweis am 2026-12-16: v0.5.2 lud einen realen Y-Serie-Wechselrichter-Entry, 29 Entitäten sowie PV-Leistung `8.5 W` und AC-Spannung `221.6 V`. Der Live-Lauf fand die beiden oben korrigierten Warnklassen.
- Status 2026-12-20: Der Readback nach dem Patch ist in `0.5.3` auf `main` veröffentlicht (29 Entitäten, PV `31.1 W`, AC `224.8 V`, Zustand `on`; keine der beiden Warnungen erneut aufgetreten). Dieser lokale Dokumentationsbranch liegt vor diesem Changelog-Eintrag; siehe [Release-Status](docs/RELEASE_STATUS.de.md).

## 0.5.2 - 2026-12-16

### Added

- Bronze-Qualitätsmetadaten für Home Assistant und dokumentierte Gold-Reifeanalyse.
- Marketplace-Download-Badge sowie Use-Cases, Automationsbeispiel, Troubleshooting und Deinstallationshinweise.
- Coverage-Gate bei 65 Prozent in der GitHub-CI.

### Changed

- Der Release-Workflow baut und prüft `tsun.zip`, bevor das GitHub-Release-Asset veröffentlicht wird.

## 0.5.1 - 2026-12-15

### Added

- Marketplace-/HACS-Aufnahmemetadaten: Manifest-Kategorien, Connectivity und My-Home-Assistant-Link.
- Katalog- und Brand-Dokumentation für die Aufnahme in den HACS-Default-Katalog.
- Explizite 256-px-/512-px-Integrations- und Brand-Assets.

### Changed

- README-Aufteilung folgt anderen veröffentlichten Integrationen mit Logo, Highlights, Installation, Entitäten und technischer Dokumentation.

### Fixed

- Marketplace-Metadaten beschreiben Energy/Solar sowie Cloud/MQTT ohne eine Core-Integration vorzutäuschen.

## 0.5.0 - 2026-12-15

### Added

- Einstellbares Cloud-Abfrageintervall von 10 bis 180 Sekunden, Standard 60 Sekunden.
- Reconfigure-Flow zum Wechseln der Anlage und des Abfrageintervalls.
- Live-MPPT-1/2-Sensoren für Spannung, Strom, Leistung, Tages- und Gesamtertrag.
- Dynamische Cloud-Entitäten nach Feldpräsenz statt festen Batterie-, Zähler- oder MPPT-Annahmen.
- Gerätebildschirm, Logger und Temperatur für verifizierte Live-Felder.
- Gültige HACS- und lokale Integrations-PNG-Icons in Standard- und 2x-Größe.

### Changed

- Batterie-, Zähler- und MPPT-Entitäten werden nur angelegt, wenn die Cloud das Feld liefert.
- Geräteinventar und Loggerdaten werden gecacht, um API-Last bei kurzen Abfrageintervallen zu reduzieren.
- 10-Sekunden-Polling startet kein Turbo und keinen Schreibpfad.

### Fixed

- Das initial gewählte Intervall wird aus dem Config Entry übernommen.
- Stations-ID wird nicht mehr als Geräte-Seriennummer ausgegeben.
- Diagnosedaten pseudonymisieren Node-IDs und redigieren Anlagen-, Benutzer- und Zugangsdaten.

### Verification

- 77 Tests lokal bestanden.
- Rein lesende Live-Probe für PV, MPPT, Temperatur und Ertrag erfolgreich.
- Ruff, Ruff-Format und MyPy grün.
- Integrationsicon, HACS-Assets und Hassfest-Metadaten lokal geprüft.

## 0.4.0-rc1 - 2026-12-15

### Added

- Optionale rein lesende TSUN-Smart-Cloud-Datenquelle mit Benutzername/Passwort, Anlagenauswahl und 10–180-Sekunden-Abfrage.
- Reauthentifizierungsablauf, der nur den gespeicherten SHA-256-Passworthash ersetzt.
- Y-Serie-Wechselrichtererkennung sowie PV-Leistung, Ertragswerte, Batterie-, Hausverbrauchs- und Netzsensoren.
- Öffentliche API- und Architektur-Dokumentation mit Feldmapping und Sicherheitsgrenzen.

### Changed

- MQTT bleibt als rückwärtskompatible lokale Datenquelle erhalten; Cloud-Setup benötigt keine MQTT-Verfügbarkeit.
- Cloud-Diagnosen redigieren Benutzername und Passwort-Hash.

### Security

- Kein Klartextpasswort, kein OAuth-Token und keine echte Gerätekennung wird gespeichert oder dokumentiert.
- Keine Unlock- oder Schreib-Endpunkte werden aufgerufen.

### Verification

- Live-Probe rein lesend: Anmeldung, Anlagenerkennung, Y-Geräteerkennung und PV-/Messflussfelder verifiziert.
- Lokale CI-äquivalente Prüfung: 71 Tests sowie Ruff-Lint/-Format und MyPy grün.

### Documentation

- Die README ist jetzt auf Englisch (Hauptfassung), Deutsch, Französisch und Spanisch verfügbar. Das doppelte `README.en.md` wurde entfernt; die Sprachleiste oben verlinkt alle vier Fassungen. Die Links der Support-Badges zeigen jetzt auf die richtigen Ziele.

## 0.3.1 - 2026-11-29

### Fixed

- Der CI-Testjob brach mit `RuntimeError: httpx was already imported; call alias_httpx() before any import httpx` ab. Ursache war nicht der Integrationscode, sondern das automatisch geladene `respx`-Pytest-Plugin: Es importierte `httpx` beim Laden der Entry-Points, bevor Home Assistant seinen `httpx2`-Alias installieren konnte.
- `addopts = "-p no:respx"` in `pyproject.toml` deaktiviert nur dieses automatisch geladene Plugin. Die HTTP-Mocks von `pytest-homeassistant` nutzen `respx` weiterhin direkt; die Tests benötigen kein `respx_mock`.
- Keine Änderung an Entitäten, MQTT-Verhalten, Manifest-Abhängigkeiten oder Einrichtung. Für bestehende Installationen ist kein erneuter Einrichtungsdialog nötig.
- Prüfung: Ruff, Ruff-Format und MyPy lokal grün; CI-Lauf `46257850276` mit 61 bestandenen Tests und 76 % Coverage vollständig grün.

### English

- The CI test job failed with `RuntimeError: httpx was already imported; call alias_httpx() before any import httpx`. The cause was not the integration code but the auto-loaded `respx` pytest plugin: it imported `httpx` while loading entry points, before Home Assistant could install its `httpx2` alias.
- `addopts = "-p no:respx"` in `pyproject.toml` disables only that auto-loaded plugin. `pytest-homeassistant`'s HTTP mocks still use `respx` directly; the tests do not need `respx_mock`.
- No change to entities, MQTT behaviour, manifest dependencies or setup. Existing installations need no re-setup.
- Checks: Ruff, Ruff format and MyPy green locally; CI run `46257850276` fully green with 61 passing tests and 76 % coverage.

## 0.3.0 - 2026-11-22

### Changed

- Options-Default `latest_version` entfernt; die GitHub-Abfrage liefert den aktuellen Release-Stand. Ein Legacy-Wert aus einem alten Config Entry bleibt als Ausweichwert, `DEFAULT_VERSION` ist nur der Startwert bis zur ersten Abfrage.
- Alle Plattformen mit `PARALLEL_UPDATES` versehen und Laufzeitdaten über `entry.runtime_data` statt `hass.data` bereitgestellt.
- Device-Remove-Hook ergänzt, damit entfernte Geräte auch aus der Registrierung verschwinden.
- Numerische Sensoren liefern echte Zahlen statt formatierter Strings; Leistungswerte nutzen die Device-Class `power`, die Update-Entität `firmware`.
- Icons und Entity-Namen kommen aus den Translation-Dateien (`strings.json`, `translations/de.json`, `translations/en.json`).
- Diagnostics enthalten `last_seen` je Knoten und redigieren sensible Werte weiterhin zuverlässig.
- Availability wird pro Knoten berechnet; eine Knoten-Obergrenze und ein Payload-Tiefenlimit begrenzen Speicher und Registry-Wachstum.
- Tests importieren echte Home-Assistant-Klassen mit `pytest-homeassistant`; globale Fake-Module in `sys.modules` wurden entfernt. 61 Tests, Ruff, Ruff-Format, MyPy und Coverage (76 %) lokal grün.
- CI: Root-`pyproject.toml` für Ruff (`line-length = 88`, `select = ["E", "F", "W", "I", "B", "UP"]`), zusätzlicher `ruff format --check`, exakt gepinnte Python-Pakete, gepinnte HACS-/Hassfest-Refs, `permissions: contents: read` und Timeouts für HACS/Hassfest.

### Documentation

- Widersprüchliche Altaussagen (nicht existierende Klasse, nicht verifizierte CI-/Prüfstandsangaben und veraltete Versions-/Fixture-Hinweise) wurden mit Datum und Grund durchgestrichen statt gelöscht.
- Verifikationsstatus: 61 Tests, 76 % Coverage, Ruff-Lint, Ruff-Format und MyPy lokal grün. CI-Lauf `45051181152` für Commit `2e721df` nach dem Push grün (Jobs `test`, `hacs`, `hassfest`); nur nicht-blockierende Hinweise zu Manifest-Kategorien und Node-20-Actions. Die Manifest-Version ist 0.3.0. (bestätigt 22.11.2026)

## [0.2.4] - 2026-11-22

### Added

- Die Update-Entität fragt das neueste GitHub-Release ab (alle 6 Stunden) und zeigt Version, Release-Seite und Beschreibung dynamisch an. Ein manuell gesetzter Wert in `entry.data`/Optionen bleibt als Offline-Fallback maßgeblich.

### Changed

- `at_rate_limit` nutzt jetzt `RestoreNumber`; `acl_mode` kombiniert `SelectEntity` und `RestoreEntity`. Gesetzte Werte überstehen einen HA-Neustart und werden auf gültige Wertebereiche geprüft. ~~Die erste Fassung dieser Notiz nannte `RestoreSelect`.~~ (korrigiert 22.11.2026: `RestoreSelect` existiert in Home Assistant nicht; maßgeblich sind `RestoreNumber` sowie `SelectEntity` + `RestoreEntity`.)
- MQTT-Steuer-Kommandos werden mit `retain=False` veröffentlicht, damit veraltete Befehle nicht nach einem Proxy-Neustart erneut angewendet werden.

### Fixed

- Die Update-Entität zeigt nicht mehr dauerhaft eine statisch konfigurierte Version, sondern den tatsächlich verfügbaren Release-Stand.

## [0.2.3] - 2026-11-22

### Fixed

- Der Einrichtungsdialog nennt jetzt „TSUN Inverter" statt der alten Bezeichnung „TSUN-Gen3-Proxy" (Nutzerfund 22.11.2026); deutsche und englische Fassung sowie `strings.json` sind konsistent. Die Formulierung beschreibt korrekt, dass die Integration Messwerte empfängt.

## [0.2.2] - 2026-11-22

### Changed

- Lizenz der Integration von Apache-2.0 auf MIT umgestellt (Nutzerentscheidung 2026-11-22); die Lizenz des Upstream-TSUN-Gen3-Proxys bleibt unverändert
- Einrichtungsdialog auf eine Bestätigung reduziert: keine Abfrage von MQTT-Host, -Port, Zugangsdaten oder Knoten-ID mehr; die vorhandene HA-MQTT-Integration und die automatische Knotenerkennung werden genutzt
- Number-, Select- und Update-Entitäten werden wie die Sensoren für erkannte Knoten erzeugt; bestehende Einträge mit gespeicherter `node_id` behalten ihr Verhalten
- Upgrade-Hinweis: Wer v0.2.1 mit dem alten Standardknoten `inverter` nutzte, sieht nach dem Update die alte Update-Entität samt zugehörigem Gerät als „nicht verfügbar" in der HA-Entity-Registry. Der Platzhalter wird jetzt ignoriert und die Update-Entität hat eine knotunabhängige Unique-ID. Die verwaisten Einträge können manuell unter „Einstellungen → Geräte & Dienste → Entitäten/Geräte" entfernt werden; neue Erkenntnisse oder automatische Bereinigung sind für diese Version nicht vorgesehen.

### Fixed

- Der Pseudoknoten `proxy` erhält keine Wechselrichter-Summen und keine Steuerungs- oder Update-Entitäten mehr; dort bleiben nur Diagnosesensoren
- Die Update-Entität nutzt eine stabile Unique-ID ohne Knotenbezug, damit nach einem Neustart keine verwaiste zweite Entität entsteht
- Der alte Platzhalter `inverter` wird bei Legacy-Einträgen ignoriert, damit kein Phantom-Gerät entsteht
- Diagnoseausgabe redigiert MQTT-Host, -Benutzer, -Passwort und die Unique-ID auch bei Legacy-Einträgen
- Der Koordinator wartet vor dem MQTT-Abonnement auf den Client (`async_wait_for_mqtt_client`, Vorgabe der Home-Assistant-Dokumentation); ohne Client wird das Setup über `ConfigEntryNotReady` später erneut versucht, statt beim Neustart die ersten Messwerte zu verlieren (Vorbild: HA-Core-Integration `silla_prism`)
- Der Einrichtungsdialog bricht ohne verfügbaren MQTT-Client mit der verständlichen Meldung `mqtt_unavailable` ab, statt einen generischen Setup-Fehler zu erzeugen

## [0.2.1] - 2026-11-22

### Fixed

- PV-Werte aus `tsun/<knoten>/input` überschrieben die Wechselrichter-Summen aus `tsun/<knoten>/total`; Messwerte werden jetzt nach Topic-Gruppe zugeordnet
- `const.VERSION` und Manifest auf 0.2.1 angeglichen; Update-Entität berücksichtigt auch `entry.data`
- Nicht zulässiger Manifest-Schlüssel `keywords` entfernt; `hassfest` als zusätzlicher CI-Job

### Changed

- README und RELEASE_NOTES: Hinweis, dass MQTT-Host/-Port und Zugangsdaten nicht verwendet werden; veralteter 0.1.0-Block in den Release-Hinweisen auf eine historische Notiz reduziert

## [0.2.0] - 2026-11-22

### Added

- HACS-Repository `Ebenhoeh80/ha-tsun-inverter` mit `hacs.json`, CI und deutscher/englischer Übersetzung
- `DataUpdateCoordinator` mit Push-Updates über die Home-Assistant-MQTT-Integration (`tsun/#`)
- Reine Parserlogik für Topic-Formate, verschachtelte JSON-Payloads und Entitätszuordnung
- Echte Entitäts-Plattformen: Sensor, Binärsensor, Number, Select und Update; neue Knoten zur Laufzeit
- Konfigurationsdialog mit Unique-ID und Options-Ablauf, Diagnose mit Passwort-Redaktion
- 15 aussagekräftige Logiktests, Ruff- und MyPy-Prüfung, HACS-Validierung
- Mindestversion Home Assistant 2024.11.0 (`ConfigFlowResult`, Koordinator-Config-Entry)

### Changed

- Eigener MQTT-Client und State-Store-Manipulation durch HA-MQTT-Integration und echte Entitäten ersetzt
- Manifest auf HA-zulässige Schlüssel reduziert: `dependencies: ["mqtt"]`, `requirements: []`, `iot_class: local_push`
- Alte Platzhaltermodule (`mqtt_handler.py`, `*_setup.py`, `repair.py`) entfernt
- Dokumentation und Release-Notizen auf das neue HACS-Repo umgestellt
- Repo- und Anzeigename auf `ha-tsun-inverter` bzw. „TSUN Inverter" umgestellt (vom früheren Arbeitsnamen `ha-tsun-gen3-proxy`)

### Fixed

- MyPy-Fehler durch `ConfigFlowResult` in Home Assistant 2025.1 behoben
- HACS-Validierung durch Repository-Topics (`home-assistant`, `hacs`, `integration`, …) erfüllt
- Geräteidentifikatoren und eindeutige IDs sanitisiert, Config Entry im Koordinator übergeben

## [0.1.0] - 2026-11-21

> Historisch: v0.1.0 war ein Gerüst mit Platzhaltertests und nicht verdrahtetem MQTT-Handler. Die unten aufgeführten Funktionen wurden erst mit 0.2.0 tatsächlich umgesetzt.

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
