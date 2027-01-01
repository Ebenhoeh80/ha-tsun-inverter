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
- Batteriefelder können vorhanden sein;
- der Gerätebildschirm liefert am verifizierten Y-Serie-Wechselrichter Live-MPPT-Felder;
- Turbo meldet am Live-Konto `NOT_SUPPORT`; es wird kein Turbo-Start oder Schreibpfad verwendet.

Keine echten Kontodaten, Tokens oder Gerätekennungen stehen in diesem Repository.

### Live-HAOS-Verifikation am 2026-12-16

- HACS-Installation und Neustart von `v0.5.2` luden die Integration mit Manifest-Version `v0.5.2` und 29 zugeordneten Entitäten.
- Der post-patch `v0.5.3`-Readback lud das Y-Serie-Gerät erneut, behielt 29 Entitäten und meldete PV-Leistung `31,1 W`, AC-Ausgangsspannung `224,8 V` und Wechselrichterstatus `on`.
- Verbleibende Batterieenergie wird live mit `state_class=total` und kWh-Einheit gelesen.
- Die Post-Patch-Protokollsuche fand weder die State-Class-Warnung noch die `DeviceInfo.serial_number`-Mutationswarnung erneut.
- Der Live-Kontoweg blieb rein lesend; kein zusätzlicher Schreib- oder Unlock-Pfad wurde ausgelöst.

## Endpunkte

| Vorgang | Methode | Pfad |
|---|---|---|
| OAuth-Anmeldung/Refresh | `POST` | `/oauth2-s/oauth/token` |
| Anlagenliste | `POST` | `/station-s/station/query/list?order.direction=ASC&order.property=name&page=1&size=9999` |
| Aktueller Anlagenfluss | `GET` | `/station-s/station/statistic/current/flow/{stationId}?year=...&month=...&day=...` |
| Geräteinventar | `GET` | `/station-s/{stationId}/device/common?page=1&size=200` |
| Echtzeit-Gerätebildschirm | `POST` | `/device-s/device-monitor/current-data` |
| Turbo-Status (rein lesende Probe) | `GET` | `/station-s/station/{stationId}/refresh/status` |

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

- `id`: positive ganzzahlige Anlagen-ID;
- `name`: Anzeigename;
- `networkStatus`: optionaler Anlagenstatus.

Fehlstrukturierte Anlagenzeilen, fehlende IDs, nicht-positive IDs und nicht-Objekt-Einträge werden vor Einrichtung, Reconfigure und Polling ignoriert.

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
| `remainingCapacity` | `remaining_energy` | kWh; Energy-Sensor-State-Class `total` |
| `usePower` | `use_power` | W |
| `wirePower` | `grid_power` | W |
| `networkStatus` | `online` | boolesch oder `unknown` | Bekannte positive Werte gelten als online, `ALL_OFFLINE`/`OFFLINE`/`DISCONNECTED` als offline, unbekannte Zeichenketten bleiben unbekannt. |
| `DV1` | `pv1_voltage` | V |
| `DC1` | `pv1_current` | A |
| `DP1` | `pv1_power` | W |
| `D_P_G_Pv1` | `pv1_today` | kWh |
| `C_P_G_Pv1` | `pv1_total` | kWh |
| `DV2` | `pv2_voltage` | V |
| `DC2` | `pv2_current` | A |
| `DP2` | `pv2_power` | W |
| `D_P_G_Pv2` | `pv2_today` | kWh |
| `C_P_G_Pv2` | `pv2_total` | kWh |
| `TEMP_3` | `temperature` | °C |

Zusätzliche API-Felder werden nicht automatisch als Entitäten veröffentlicht.

## Geräteerkennung

Das Geräteinventar liefert unter `data[]` Wechselrichter und Data Logger. Y-Seriennummern und
`deviceType == 15` werden als Wechselrichter kandidiert. `deviceType == 18` wird nicht als separate
PV-Datenquelle verwendet.

## Abfrage und Verfügbarkeit

- Standardintervall: 60 Sekunden;
- erlaubtes Intervall: 10–180 Sekunden;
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
