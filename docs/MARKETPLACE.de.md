# Home Assistant Marketplace und HACS

Deutsch · [English](MARKETPLACE.md)

## Zweck

Dieses Repository ist als ein Integrationsrepository aufgebaut und kann als benutzerdefiniertes Repository in
HACS oder dem Home Assistant Marketplace verwendet werden. Die Aufnahme in den Standardkatalog erfolgt
getrennt im Repository [`hacs/default`](https://github.com/hacs/default).

## Repository-Anforderungen

- Öffentliches GitHub-Repository.
- Genau eine Integration unter `custom_components/tsun/`.
- `hacs.json` im Root mit Anzeigenamen.
- Englische README als HACS/Hauptfassung und vollständige deutsche Gegenfassung.
- Gültige `manifest.json` mit Version, Dokumentation, Issue-Tracker, Codeowners, Kategorie und Connectivity.
- Gültige PNG-Brand-Assets in `custom_components/tsun/brand/` und auf Repository-Ebene.
- Erfolgreiche GitHub-Actions `test`, `hacs` und `hassfest`.
- Vollständiges GitHub-Release für jede katalogsichtbare Version.
- Aktivierte Issues und konfigurierte Repository-Topics.

## Brand-Assets

Das Repository enthält:

- `custom_components/tsun/brand/icon.png` — 256 × 256 PNG;
- `custom_components/tsun/brand/icon@2x.png` — 512 × 512 PNG;
- Repository-weite Spiegelungen unter `brand/icon.png` und `brand/icon@2x.png`.

## Manifest-Metadaten

Marketplace und HACS verwenden:

- Kategorie: `energy.solar_batteries`;
- Connectivity: `cloud` und `mqtt`;
- IoT-Klasse: `cloud_polling`;
- Mindestversion: Home Assistant 2024.11.0;
- Release-Version identisch mit Manifest und Git-Tag.

Der MQTT-Pfad bleibt rückwärtskompatibel. Zweck des Katalog-/Marketplace-Releases ist der rein lesende Cloud-Pfad.

## My-Home-Assistant-Link

Benutzer können das Repository direkt öffnen:

```text
https://my.home-assistant.io/redirect/marketplace_repository/?owner=Ebenhoeh80&repository=ha-tsun-inverter&category=integration
```

Ab Home Assistant 2026.11 öffnet der Link die Marketplace-Repositorieseite. Der ältere
`hacs_repository`-Redirect bleibt für ältere HACS-Installationen kompatibel.

## Katalog-Aufnahme

Die Katalogaufnahme benötigt einen Pull Request in `hacs/default/integration`, von einem Branch eines persönlichen Forks.
Der PR muss HACS-Action, Hassfest, Brand-, Manifest-, Release- und Repository-Prüfungen bestehen.

Ein Katalog-PR ist eine getrennte öffentliche Aktion. Er wird nicht aus einer Annahme heraus eröffnet; Zielversion,
CI und Brand-Assets müssen auf `main` stehen.

## Release-Sequenz

1. Code- und Dokumentationsänderungen auf `main` übernehmen.
2. Lokale Ruff-, Format-, MyPy- und Pytest-Prüfungen ausführen.
3. GitHub `test`, `hacs` und `hassfest` auf Grün prüfen.
4. Rein lesenden Live-Cloud- und HAOS-Nachweis durchführen, soweit verfügbar.
5. Annotiertes Tag erstellen. `.github/workflows/release.yml` prüft Manifest/Tag, baut `tsun.zip` und veröffentlicht oder aktualisiert das GitHub-Release-Asset.
6. `tsun.zip`, Digest, Manifest und sichtbaren GitHub-Download-Zähler vor der Katalogveröffentlichung verifizieren.
7. PR in `hacs/default/integration` eröffnen.
8. HACS-Review und Readback abwarten.
