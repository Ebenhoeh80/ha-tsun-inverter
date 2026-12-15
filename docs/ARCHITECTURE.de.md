# Architektur

Deutsch · [English](ARCHITECTURE.md)

## Ziel

Die Integration stellt TSUN-Wechselrichterdaten als native Home-Assistant-Entitäten bereit. Sie unterstützt
eine lokale MQTT-Push-Datenquelle und optional eine rein lesende Cloud-Datenquelle. Der neue Schwerpunkt
liegt auf dem Cloud-Login.

## Repository-Struktur

```text
custom_components/tsun/
  cloud.py          # Rein lesender Cloud-Client und Fehlermodell
  config_flow.py    # Datenquelle, Login, Anlagenauswahl und Reauth
  coordinator.py    # MQTT-Push und Cloud-Polling
  parser.py         # Topic- und Entitätsmapping
  sensor.py         # Sensorplattform
  binary_sensor.py  # Konnektivitätsplattform
  entity.py         # Gemeinsames Geräte- und Verfügbarkeitsmodell
  diagnostics.py    # Redigierte Diagnosedaten
  tests/            # Unit- und HA-Test-Suite
```

## Datenquellen

### TSUN-Smart-Cloud

1. Der Config Flow erhält App-Benutzername und Passwort.
2. Das Passwort wird mit SHA-256 verarbeitet.
3. `TsunCloudApi.login()` beschafft Access- und optional Refresh-Tokens.
4. Die Anlagenliste identifiziert die gewählte Anlage.
5. Der Koordinator fragt alle 10–180 Sekunden Messfluss und Geräteinventar ab.
6. Verifizierte Y-Serie-Gerätebildschirm-Felder werden nur übernommen, wenn `device-monitor/current-data` sie liefert. Das Logger-Signal wird separat geladen und gecacht.
6. Y-Seriennummern oder `deviceType == 15` identifizieren den Wechselrichter.
7. `TsunCoordinator` erstellt eine normalisierte Knotendatenstruktur.

Der Passwort-Hash wird im Konfigurationseintrag gespeichert. Klartextpasswort und OAuth-Tokens werden nicht persistiert.

### MQTT-Proxy

Die bestehende Datenquelle bleibt aus Kompatibilitätsgründen erhalten:

1. Warten auf den Home-Assistant-MQTT-Client.
2. Abonnement von `tsun/#`.
3. Parsen von Topic und Payload-Gruppen.
4. Normierung bekannter Werte nach Entitätsspezifikation.
5. Aktualisierung der Listener bei Push-Ereignissen.

## Entitätsmodell

Cloud-Werte werden in stabile Schlüssel normalisiert:

- `pv_power`, `pv_today`, `pv_month`, `pv_year`, `pv_total`;
- `battery_soc`, `battery_power`, `remaining_energy`;
- `use_power`, `grid_power`;
- `online`.

Die Entitätsspezifikationen in `parser.py` definieren Einheiten, Device-Classes und State-Classes. Sensor-
und Binärsensorplattformen erzeugen Entitäten nur für erkannte oder initialisierte Knoten.

## Verfügbarkeit und veraltete Daten

Jeder erfolgreiche Cloud-Poll aktualisiert `last_seen` für den Wechselrichterknoten. `TsunEntity.available`
verbindet Coordinator-Erfolg und Knotenerneuerung. MQTT-Heartbeat und Cloud-Polling nutzen damit denselben
Verfügbarkeitsvertrag.

## Sicherheitsgrenzen

- Cloud-Vorgänge sind rein lesend.
- Keine Unlock-, Write- oder Gerätekonfigurations-API ist implementiert.
- Config-Flow-Zugangsdaten werden in der Diagnoseausgabe redigiert.
- Unit-Tests verwenden ausschließlich synthetische Kennungen.
- Live-Proben geben nur Zähler und Feldpräsenz aus, niemals Secrets oder Seriennummern.

## Fehlerbehandlung

- Ungültige Anmeldung: Reauthentication in HA oder Config-Flow-Authentifizierungsfehler.
- Cloud nicht erreichbar: Coordinator `UpdateFailed` und HA-Retry-Verhalten.
- Anlage fehlt: Setup-Retry oder Konfigurationsfehler.
- MQTT nicht erreichbar: `ConfigEntryNotReady`, bis der HA-MQTT-Client bereit ist.
- 401-Antwort der Cloud: Refresh/Relogin und ein Retry.

## Verifikation

- `ruff`-Lint und Format;
- `mypy`-Typprüfung;
- `pytest-homeassistant`-Unit- und Integrationstests;
- rein lesende Live-Cloud-Probe;
- HACS- und Hassfest-Prüfung in CI;
- Secret-/Kennungsprüfung vor öffentlicher Veröffentlichung.
