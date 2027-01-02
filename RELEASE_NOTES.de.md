# TSUN Inverter - Release-Hinweise

## 0.5.7 - 02.01.2027

- **Version:** 0.5.7
- **Hauptänderungen:** begrenzte MQTT-Payload-/Heartbeat-Speichernutzung, transiente Cloud-Retrys, Reauth-Weiterleitung aus Detailabfragen, separate Cloud-Wechselrichterknoten, eintragsbezogene Diagnostics-Pseudonyme und strengere numerische Prüfung.
- **Security:** keine Geräteschreib- oder MQTT-Publish-Pfade; Stale-Logs verwenden Pseudonyme und Cloud-Knotenwachstum ist auf 16 begrenzt.
- **Verifikation:** 111 Tests lokal bestanden; Coverage 71 %; Ruff, Ruff-Format und MyPy grün.
- **Live-HAOS-Gate:** Snapshot `0694edd3` erfolgreich; Manifest-Readback `0.5.7`; Config Entry `loaded`; Config Check gültig; 18/18 Text-Laufzeitdateien stimmen mit dem Repository überein; PV `9,1 W`, MPPT 1 `3,2 W`, MPPT 2 `8,0 W`, AC-Spannung `219,0 V`, Nennleistung `800 W` und Online-Status `on` gelesen. Kein TSUN-Runtimefehler erneut aufgetreten.
- **Release-Gremium:** Integration/Architektur GO; Live/HAOS GO für Readback und Rollback; Security/API-GO für priorisierte Blocker; Gesamtstatus GO für v0.5.7 als rein lesende Härtungsrelease.

## 0.5.6 - 02.01.2027

- **Version:** 0.5.6
- **Hauptänderungen:** gehärtete Cloud-Anlagenprüfung, sichere Reconfigure-Intervalle, Legacy-Latest-Version-Fallback über Migration, Update-Plattform auch für Cloud-Einträge, finite MQTT-Werte und stale-Device-Schutz.
- **Security:** keine Geräteschreib- oder MQTT-Publish-Pfade, kein Klartext-Passwortspeicher; SHA-256 bleibt ein vom Anbieter gefordertes API-Protokollfeld.
- **Verifikation:** lokal Ruff, Format, MyPy und 97 Tests grün; Coverage 69 %.

## 0.5.5 - 2026-12-31

- **Version:** 0.5.5
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter

### Hauptänderungen

- Cloud-Reconfigure bricht bei fehlgeschlagener Anlagenerkennung mit `invalid_auth`, `cannot_connect` oder `no_stations` ab und wiederholt die Anlagensuche, statt bei einem ohne Anlage übermittelten Formular einen `KeyError` auszulösen.
- Nennleistungs-Sensor für MQTT-Proxy-Daten wiederhergestellt und für Cloud-Daten beibehalten.
- Mindestversion Home Assistant auf 2026.6.0 angehoben (`RepairsFlowResult`) und Cloud-Login-Troubleshooting ausschließlich auf den Reauthentifizierungsablauf verwiesen.

### Live-HAOS-Gate

- Kandidat `50fb410` auf Home Assistant OS 18.4 / Core 2026.12.4 nach Vollbackup `48f11109` deployt; alle 18 Dateien stimmten nach dem Neustart im Readback exakt überein.
- Config Entry blieb `loaded` mit Reconfigure-Unterstützung, die Diagnose meldete keine Issues, das Fehlerlog keine TSUN-Fehler, und der Nennleistungs-Sensor (`800 W`) war wieder vorhanden.

### Verifikation

- Lokale Gates auf dem Release-Kandidaten: 90 Tests bestanden; Ruff, Ruff-Format und MyPy grün; Coverage 71 Prozent.

## 0.5.4 - 2026-12-30

- **Version:** 0.5.4
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter

### Hauptänderungen

- Passwortfelder für Cloud-Einrichtung und erneute Anmeldung als Password-Selector ergänzt.
- Behebbares Reparatur-Issue für abgelehnte TSUN-Smart-Cloud-Zugangsdaten und dokumentierten Reauth-/Entfernungs-Lebenszyklus ergänzt.
- Unbestätigte AT-Befehlsrate-/Zugriffsmodus-Entitäten und -Optionen entfernt; verwaiste Entity-Registry-Einträge müssen nach dem Upgrade manuell gelöscht werden.
- Enge CodeQL-Protokollausnahme für den vom Anbieter geforderten SHA-256-Anmeldedigest ergänzt (nicht für Passwortspeicherung oder Credential-Härtung).

### Live-HAOS-Gate

- Kandidaten-Readback auf dem Release-Kandidaten ausstehend.

### Verifikation

- Lokale Gates auf dem Release-Kandidaten: ausstehend.

## 0.5.3 - 2026-12-16

- **Version:** 0.5.3
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter

### Hauptänderungen

- State-Class der verbleibenden Batterieenergie korrigiert.
- `serial_number` über das `DeviceInfo`-Dataclass-Feld gesetzt.
- Regressionstests für beide Warnungen ergänzt.

### Live-HAOS-Gate

- v0.5.2-Nachweis: 29 Entitäten, Wechselrichter online, PV `8.5 W`, AC-Spannung `221.6 V`.
- Post-Patch-v0.5.3-Readback behielt 29 Entitäten, PV `31,1 W`, AC-Spannung `224,8 V` und Wechselrichterstatus `on`.
- Keine der beiden Warnungen trat in der Post-Patch-Protokollsuche erneut auf.

### Verifikation

- 84 Tests, Ruff, Format und MyPy lokal grün; Coverage bleibt 66 Prozent.

[English](RELEASE_NOTES.md) · [Deutsch](RELEASE_NOTES.de.md)

## 0.5.2 - 2026-12-16

- **Version:** 0.5.2
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter

### Hauptänderungen

- Home-Assistant-Bronze-Qualitätsmetadaten und vollständige Gold-Reifeanalyse ergänzt.
- HACS-/Marketplace-Release-ZIP und sichtbaren Download-Zähler ergänzt.
- Coverage-Grenze bei 65 Prozent ergänzt.
- Use-Cases, Automationsbeispiel, Troubleshooting und Deinstallation dokumentiert.

### Release-Gremium

- Integration/API: **Gelb** — Gold-Lücken sind explizit; 80 Tests bestehen und die Implementierung bleibt read-only.
- Live/HAOS: **Gelb** — Live-Nachweis für 0.5.0 existiert; kein Live-Deployment von 0.5.2 dokumentiert.
- Security/API: **Gelb** — Zugangsdaten werden gehasht und kein Schreib-Endpunkt implementiert; offene Steuer-Payload-Grenzen bleiben dokumentiert.
- Gesamtrisiko: **bedingtes GO** — Release-ZIP, Badges und Qualitätsmetadaten sind Packaging-/Doku-Quickwins; darüber hinaus keine 0.5.2-Verhaltensbehauptung.

### Verifikation

- 80 Tests in der HAOS-kompatiblen Linux-Umgebung bestanden.
- Integration-Coverage vorher bei 66 Prozent gemessen.
- Gold wird nicht beansprucht: Silver-Test-Coverage und Platinum-strikte Typisierung bleiben offen.

## 0.5.1 - 2026-12-15

- **Version:** 0.5.1
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter

### Hauptänderungen

- Marketplace-/HACS-Aufnahmemetadaten, Kategorien und Connectivity ergänzt.
- My-Home-Assistant-Link und vollständige DE-/EN-Dokumentation.
- Katalog-Aufnahme- und Brand-Dokumentation ergänzt.
- Kein Verhalten des Cloud-/MQTT-Datenpfads geändert.

### Verifikation

- 77 lokale Tests sowie Ruff, Format und MyPy grün.
- HACS, Hassfest und CodeQL für das Repository grün.

### English summary

- Adds catalog readiness metadata and brand documentation without changing runtime behavior.

## 0.5.0 - 2026-12-15

- **Version:** 0.5.0
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter

### Hauptänderungen

- Abfrage von 10 bis 180 Sekunden, Standard 60 Sekunden.
- Reconfigure für Anlage und Abfrageintervall.
- Live-MPPT-1/2-Leistung, -Spannung, -Strom und Tages-/Gesamtertrag.
- Dynamische Batterie-, Zähler- und MPPT-Entitäten nach Feldpräsenz.
- Geräteinventar und Loggerdaten werden zur API-Lastbegrenzung gecacht.
- Gültige HACS-/Integrationsicons ergänzt.

### Verifikation

- 77 Tests lokal bestanden.
- Rein lesende Live-Probe für PV, MPPT, Temperatur und Ertrag erfolgreich.
- Ruff, Format und MyPy grün; GitHub-CI und HACS/Hassfest auf dem finalen Main-Commit erfolgreich.
- Kein Turbo-Start oder Schreibpfad.

### Release-Gremium

Vierperspektivenprüfung abgeschlossen: Integration/API, Live-/HAOS-Nachweis, Security/API und Gesamtrisiko. Empfehlung: **bedingtes GO**, begrenzt auf rein lesende Cloud-Bedienung. Live-Proben bestätigten PV-/MPPT-Felder und Turbo `NOT_SUPPORT`; kein Live-Code-Deployment und kein Write-/Unlock-Nachweis. Das abschließende Review korrigierte Intervallbegrenzung und ungültige Brand-Icons.

### English summary

- Stable cloud release with 10–180-second polling, reconfigure, dynamic entities and live MPPT mappings.
- 75 local tests, Ruff/format/MyPy green, no read/write Turbo path.

## 0.4.0-rc1 - 2026-12-15

- **Version:** 0.4.0
- **Prerelease-Tag:** v0.4.0-rc1
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter

### Hauptänderungen

- Optionale rein lesende Anmeldung an der TSUN-Smart-Cloud.
- Anlagenauswahl, Abfrage alle 10–180 Sekunden und Reauthentication.
- Y-Serie-Wechselrichtererkennung sowie Cloud-Sensoren für PV, Ertrag, Batterie, Verbrauch und Netz.
- Öffentliche API- und Architektur-Dokumentation.
- Bestehende MQTT-Proxy-Datenquelle bleibt aus Kompatibilitätsgründen erhalten; diese Release-Arbeit optimiert sie nicht.

### Sicherheit und Umfang

- Passwort wird vor dem Speichern als SHA-256-Hash verarbeitet; Klartextpasswort und OAuth-Tokens werden nicht persistiert.
- Cloud-Aufrufe sind read-only. Kein Unlock- oder Schreibpfad ist implementiert.
- Öffentliche Tests und Dokumentation verwenden ausschließlich synthetische Kennungen.

### Verifikation

- Rein lesende Live-Cloud-Probe am 2026-12-15: Anmeldung, Anlage, Y-Gerät sowie PV-Leistung und Ertragsfelder verifiziert.
- Lokal 71 Tests bestanden; Ruff, Ruff-Format und MyPy bestanden.
- Vollständige GitHub-CI sowie HACS-/Hassfest-Ergebnis folgen noch für den Release-Commit.

### Installation

1. Benutzerdefiniertes HACS-Repository bei Bedarf hinzufügen.
2. Prerelease `v0.4.0-rc1` installieren.
3. Im Einrichtungsdialog **TSUN-Smart-Cloud** wählen und App-Zugangsdaten eingeben.

## 0.3.1 - 2026-11-29

- **Version:** 0.3.1
- **Datum:** 2026-11-29
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter
- **Manifest-Version:** 0.3.1

### Hauptänderungen

- Der CI-Testjob war seit dem 28.11.2026 rot: `RuntimeError: httpx was already imported; call alias_httpx() before any import httpx`. Das automatisch geladene `respx`-Pytest-Plugin importierte `httpx` vor dem `httpx2`-Alias von Home Assistant – noch bevor `conftest.py` geladen wurde. Kein Fehler im Integrationscode und kein Problem der `httpx2`-Version.
- Fix: `addopts = "-p no:respx"` in `pyproject.toml`. Damit wird nur das automatisch geladene Plugin deaktiviert; die HTTP-Mocks von `pytest-homeassistant` verwenden `respx` weiterhin direkt.
- Keine Änderung an Entitäten, MQTT-Verhalten oder Einrichtung. Bestehende Installationen brauchen keinen erneuten Einrichtungsdialog.

### Prüfstand / Verifikation

Grün: CI-Lauf `46257850276` für den PR-Stand und anschließend der Main-Lauf nach dem Merge – `test` mit 61 bestandenen Tests und 76 % Coverage, dazu `hacs`, `hassfest` und CodeQL (`Analyze (python)`, `Analyze (actions)`). Lokal unter Windows sind Ruff, Ruff-Format und MyPy grün; der pytest-Lauf scheitert dort an fehlendem `fcntl` im HA-Runner und ist daher nur über CI (Ubuntu) belegt.

### Installation und Upgrade

1. `https://github.com/Ebenhoeh80/ha-tsun-inverter` in HACS unter **Integrationen → Benutzerdefinierte Repositories** hinzufügen (falls noch nicht geschehen).
2. „TSUN Inverter" auf Version 0.3.1 aktualisieren und Home Assistant neu starten.
3. Bei bestehender Installation ist kein erneuter Einrichtungsdialog nötig.

### English summary

CI-only patch: the auto-loaded `respx` pytest plugin imported `httpx` before Home Assistant installed its `httpx2` alias. `addopts = "-p no:respx"` disables only that plugin; the integration is unchanged. CI run `46257850276` green with 61 tests and 76 % coverage; Ruff, format and MyPy green locally.

## 0.3.0 - 2026-11-22

- **Version:** 0.3.0
- **Datum:** 2026-11-22
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter
- **Manifest-Version:** 0.3.0

### Hauptänderungen

- Options-Default `latest_version` entfernt; die GitHub-Abfrage liefert den aktuellen Release-Stand. Ein Legacy-Wert aus einem alten Config Entry bleibt als Ausweichwert, `DEFAULT_VERSION` ist nur der Startwert bis zur ersten Abfrage.
- Koordinator mit `PARALLEL_UPDATES` und Laufzeitdaten über `entry.runtime_data` statt `hass.data`.
- Device-Remove-Hook ergänzt, damit entfernte Geräte auch aus der Registrierung verschwinden.
- Numerische Sensoren liefern echte Zahlen statt formatierter Strings; Leistungswerte nutzen die Device-Class `power`, die Update-Entität `firmware`.
- Icons und Entity-Namen kommen aus den Translation-Dateien.
- Diagnostics enthalten `last_seen` je Knoten und redigieren sensible Werte weiterhin zuverlässig.
- Availability wird pro Knoten berechnet; Knoten-Obergrenze und Payload-Tiefenlimit begrenzen Registry- und Speicherwachstum.
- Tests importieren echte Home-Assistant-Klassen mit `pytest-homeassistant`; globale Fake-Module in `sys.modules` wurden entfernt.
- CI: Root-`pyproject.toml` für Ruff, zusätzlicher `ruff format --check`, exakt gepinnte Python-Pakete, gepinnte HACS-/Hassfest-Refs, `permissions: contents: read` und Timeouts.
- Dokumentationskorrektur: widersprüchliche Altaussagen aus 0.2.x wurden mit Datum und Grund durchgestrichen, nicht gelöscht.

### Prüfstand / Verifikation

Lokal grün: 61 Tests, Ruff-Lint, Ruff-Format, MyPy und Coverage (76 % der Integrationsdateien). CI-Lauf `45051181152` für Commit `2e721df` nach dem Push grün (Jobs `test`, `hacs`, `hassfest`); nur nicht-blockierende Hinweise zu Manifest-Kategorien und Node-20-Actions. (bestätigt 22.11.2026)

### Installation und Upgrade

1. `https://github.com/Ebenhoeh80/ha-tsun-inverter` in HACS unter **Integrationen → Benutzerdefinierte Repositories** hinzufügen (falls noch nicht geschehen).
2. „TSUN Inverter" auf Version 0.3.0 aktualisieren und Home Assistant neu starten.
3. Bei bestehender Installation ist kein erneuter Einrichtungsdialog nötig.

## 0.2.4 - 2026-11-22

### Release-Informationen

- **Version:** 0.2.4
- **Datum:** 2026-11-22
- **Repository:** https://github.com/Ebenhoeh80/ha-tsun-inverter
- **Voraussetzung:** Home Assistant 2024.11.0 oder neuer, konfigurierte MQTT-Integration

### Hauptänderungen

Diese Version verbessert ~~zwei Punkte~~ (korrigiert 22.11.2026: es sind drei Punkte) nach Home-Assistant-Best-Practices:

- **AT-Befehlsrate und Zugriffsmodus:** `at_rate_limit` nutzt jetzt `RestoreNumber`, `acl_mode` kombiniert `SelectEntity` und `RestoreEntity`. Ein gesetzter Wert bleibt nach einem HA-Neustart erhalten; unplausible gespeicherte Werte werden verworfen. ~~Die erste Fassung dieser Hinweise nannte `RestoreSelect`.~~ (korrigiert 22.11.2026: `RestoreSelect` existiert in Home Assistant nicht; maßgeblich sind `RestoreNumber` sowie `SelectEntity` + `RestoreEntity`.)
- **Neueste Version:** Die Update-Entität fragt das aktuelle GitHub-Release ab (bei Start und alle 6 Stunden) und zeigt Version, Release-Seite und Beschreibung an. ~~Ein manuell gesetzter Wert in den Optionen bleibt als Offline-Fallback erhalten.~~ (korrigiert 22.11.2026: mit 0.3.0 wurde der Options-Wert `latest_version` entfernt; nur ein Legacy-Wert aus einem alten Config Entry bleibt als Ausweichwert.)
- **Steuer-Kommandos:** MQTT-Befehle werden mit `retain=false` gesendet, damit ein alter Befehl nach einem Proxy-Neustart nicht erneut wirksam wird.

Die Änderungen aus 0.2.2 und 0.2.3 bleiben unverändert gültig.

### Installation und Upgrade

1. `https://github.com/Ebenhoeh80/ha-tsun-inverter` in HACS unter **Integrationen → Benutzerdefinierte Repositories** hinzufügen (falls noch nicht geschehen).
2. "TSUN Inverter" auf Version 0.2.4 aktualisieren und Home Assistant neu starten.
3. Bei bestehender Installation ist kein erneuter Einrichtungsdialog nötig.

**Upgrade-Hinweis:** Wer 0.2.1 mit dem alten Standardknoten `inverter` nutzte, sieht danach die alte Update-Entität samt zugehörigem Gerät als "nicht verfügbar" in der HA-Entity-Registry. Der Platzhalter wird jetzt ignoriert und die Update-Entität hat eine knotunabhängige Unique-ID. Die verwaisten Einträge können manuell unter **Einstellungen → Geräte & Dienste → Entitäten/Geräte** entfernt werden; eine automatische Bereinigung ist in dieser Version nicht enthalten.

Für eine neue Installation: **Einstellungen → Geräte & Dienste → Integration hinzufügen** → "TSUN Inverter" auswählen und die Einrichtung bestätigen. Host, Port und Zugangsdaten sind nicht nötig.

### Prüfstand

~~43/43 pytest-Tests, ruff, mypy (20 Dateien) und compileall lokal grün. GitHub-CI `test`, `hacs` und `hassfest` für den Release-Commit grün.~~ (korrigiert 22.11.2026: die Zahlen und der grüne CI-Status konnten für 0.2.4 nicht verifiziert werden; für diesen Stand liegt kein bestätigter CI-Lauf vor.)

### Hinweise

- Das Repository hieß während der Entwicklung `ha-tsun-gen3-proxy` und wurde vor Veröffentlichung in `ha-tsun-inverter` umbenannt; HACS-Einträge mit der alten URL bitte erneuern.
- Veröffentlicht der Proxy selbst MQTT-Discovery, können doppelte Entitäten entstehen. Discovery im Proxy deaktivieren oder die automatisch erzeugten MQTT-Entitäten ignorieren.
- `at_rate_limit` und `acl_mode` senden MQTT-Kommandos, für die der Upstream-Proxy derzeit keine passenden Topics definiert. Die Befehle sind daher wirkungslos, werden aber nicht mehr retainiert.
- Beim HA-Live-Check 22.11.2026 war die Integration geladen, es kamen jedoch keine `tsun/#`-Daten an. Ohne Datenstrom entstehen keine Sensoren oder Geräte – das ist erwartungskonform. Die Update-Entität in der Installation stammt von HACS (Marketplace-Plattform), nicht von dieser Integration.

### Ältere Versionen

- **0.2.3** (2026-11-22): Bezeichnung im Einrichtungsdialog auf "TSUN Inverter" korrigiert.
- **0.2.2** (2026-11-22): Lizenz-, UX- und MQTT-Verfägbarkeits-Fixes als HACS-Release verfügbar gemacht.
- **0.2.1** (2026-11-22): Korrektur der PV-Werte aus `tsun/<knoten>/input`, Versionsanzeige und Manifest.
- **0.2.0** (2026-11-22): erste stabile HACS-Version mit echten Entitäten und CI. Prerelease `v0.2.0-rc1` war zwischenzeitlich rot (MyPy `ConfigFlowResult`, fehlende HACS-Topics) und ist ersetzt.
- **0.1.0** (2026-11-21): veröffentlicht im Fork `Ebenhoeh80/tsun-gen3-proxy`, aber funktional nur ein Gerüst mit Platzhaltertests und nicht verdrahtetem MQTT-Handler. Der damalige Release-Text beschrieb Funktionen (aiomqtt, MQTT-Discovery, Repair-Flow), die so nie existierten. Originaltext unverändert erhalten in `raw/projekte/tsun/RELEASE_NOTES.md` und in der Git-Historie des Forks.
