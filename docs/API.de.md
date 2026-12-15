# TSUN-Smart-Cloud-API

Deutsch · [English](API.md)

## Zweck und Umfang

Diese Integration nutzt die lesende TSUN-Smart-App-API optional als Datenquelle. Es werden keine
Konfigurations-, Unlock-, Gerätesteuerungs- oder Wartungsbefehle gesendet. MQTT bleibt für bestehende
Installationen als Rückwärtskompatibilität erhalten.

## Live-Verifikation

Der folgende Vertrag wurde am 2026-12-15 rein lesend verifiziert:

- Benutzername/Passwort-Anmeldung erfolgreich;
- eine Anlage erkennbar;
- Y-Serie-Wechselrichter und Datenlogger erkennbar;
- aktueller Messfluss enthält PV-Leistung und Ertragsfelder;
- Batteriefelder können vorhanden sein.

Keine echten Kontodaten, Tokens oder Gerätekennungen stehen in diesem Repository.

## Endpunkte

| Vorgang | Methode | Pfad |
|---|---|---|
| OAuth-Anmeldung/Refresh | `POST` | `/oauth2-s/oauth/token` |
| Anlagenliste | `POST` | `/station-s/station/query/list?order.direction=ASC&order.property=name&page=1&size=9999` |
| Aktueller Anlagenfluss | `GET` | `/station-s/station/statistic/current/flow/{stationId}?year=...&month=...&day=...` |
| Geräteinventar | `GET` | `/station-s/{stationId}/device/common?page=1&size=200` |

Basis-URL: `https://pro.talent-monitoring.com`

## Anmeldung

Der Config Flow wandelt das App-Passwort vor dem API-Aufruf mit SHA-256 um. Der HA-Konfigurationseintrag
speichert Benutzername und Passwort-Hash, niemals das Klartextpasswort.

Parameter des OAuth-Password-Grants:

```text
grant_type=password
username=<App-Benutzername>
password=<sha256(App-Passwort)>
client_id=sdl_client
identity_type=2
system=TSUN
```

Die API liefert Access-/optional Refresh-Token und Ablaufdaten. Der Client erneuert oder meldet sich bei Bedarf
erneut an. Fehler werden als `TsunAuthError` beziehungsweise `TsunCloudError` behandelt.

## Anlagen-Erkennung

Die Anlagenliste erwartet Einträge unter `data[].station`. Relevante Felder:

- `id`: Anlagen-ID;
- `name`: Anzeigename;
- `networkStatus`: optionaler Anlagenstatus.

## Mapping des aktuellen Messflusses

Der Endpunkt liefert `stationCurrentDto`.

| Cloud-Feld | HA-Datenschlüssel | Einheit |
|---|---|---|
| `generationPower` | `pv_power` | W |
| `generationValue` | `pv_today` | kWh |
| `generationValueMonth` | `pv_month` | kWh |
| `generationValueYear` | `pv_year` | kWh |
| `generationUploadTotal` | `pv_total` | kWh |
| `batterySoc` | `battery_soc` | % |
| `batteryPower` | `battery_power` | W |
| `remainingCapacity` | `remaining_energy` | kWh |
| `usePower` | `use_power` | W |
| `wirePower` | `grid_power` | W |
| `networkStatus` | `online` | boolesch |

Zusätzliche API-Felder werden nicht automatisch als Entitäten veröffentlicht.

## Geräteerkennung

Das Geräteinventar liefert unter `data[]` Wechselrichter und Data Logger. Y-Seriennummern und
`deviceType == 15` werden als Wechselrichter kandidiert. `deviceType == 18` wird nicht als separate
PV-Datenquelle verwendet.

## Abfrage und Verfügbarkeit

- Standardintervall: 5 Minuten;
- erlaubtes Intervall: 5–60 Minuten;
- Anlagen-, Messfluss- und Geräteaufrufe sind read-only;
- erfolgreiche Abfrage aktualisiert `last_seen`;
- veraltete Knoten folgen dem vorhandenen Coordinator-Timeout;
- Authentifizierungsfehler lösen in HA Reauthentication aus.

## Fehlerbehandlung

- HTTP 400/401/403 bei Login/Refresh: Authentifizierungsfehler;
- unerwarteter Login-Inhalt oder anderer Status: Cloud-Fehler;
- 401 bei Authentifizierungsaufrufen: ein Refresh-/Retry-Versuch;
- Netzwerkfehler oder Timeout: Cloud-Fehler; Koordinator meldet `UpdateFailed`.

## Sicherheit

- kein Klartextpasswort;
- keine Access-/Refresh-Tokens im Konfigurationseintrag;
- keine Geheimnisse oder Gerätekennungen in Logs oder öffentlicher Dokumentation;
- Diagnoseausgabe redigiert Benutzername und Passwort-Hash;
- keine Schreibendpunkte werden aufgerufen.
