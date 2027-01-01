"""Prüft, dass das Manifest von Home Assistant und HACS akzeptiert werden kann."""

import json
from pathlib import Path

from custom_components.tsun.const import VERSION

_MANIFEST = Path(__file__).resolve().parents[1] / "manifest.json"
# Lokale Kopie der erlaubten Manifest-Schlüssel (Stand 2026-11-22, ohne
# `keywords`). Verbindlich prüft der `hassfest`-Job in `.github/workflows/ci.yml`.
_ALLOWED_KEYS = {
    "domain",
    "name",
    "codeowners",
    "config_flow",
    "documentation",
    "integration_type",
    "iot_class",
    "issue_tracker",
    "version",
    "requirements",
    "dependencies",
    "after_dependencies",
    "categories",
    "connectivity",
    "quality_scale",
    "loggers",
}


def test_manifest_enthält_nur_zulässige_schlüssel():
    """Ungültige Schlüssel lässt HA beim Laden der Integration weg."""
    data = json.loads(_MANIFEST.read_text(encoding="utf-8"))
    assert set(data) <= _ALLOWED_KEYS


def test_manifest_nutzt_ha_mqtt_integration():
    """Der MQTT-Client kommt aus Home Assistant, nicht aus pip."""
    data = json.loads(_MANIFEST.read_text(encoding="utf-8"))
    assert "mqtt" in data["after_dependencies"]
    assert data["requirements"] == []


def test_manifest_marktplatz_kategorien_und_connectivity():
    """Marketplace und HACS erhalten klare Energy-/Cloud-/MQTT-Kategorien."""
    data = json.loads(_MANIFEST.read_text(encoding="utf-8"))
    assert data["categories"] == ["energy.solar_batteries"]
    assert set(data["connectivity"]) == {"cloud", "mqtt"}


def test_manifest_version_und_codeowners():
    """Version und Codeowner müssen gesetzt sein."""
    data = json.loads(_MANIFEST.read_text(encoding="utf-8"))
    assert data["version"].count(".") == 2
    assert data["version"] == VERSION
    assert data["codeowners"] and all(
        owner.startswith("@") for owner in data["codeowners"]
    )


def test_hacs_release_asset_ist_aktiviert():
    """Die neue Release-ZIP erzeugt HACS-Installation und Download-Zählerpfad."""
    root = Path(__file__).resolve().parents[3]
    hacs = json.loads((root / "hacs.json").read_text(encoding="utf-8"))
    assert hacs["zip_release"] is True
    assert hacs["filename"] == "tsun.zip"
    assert hacs["hide_default_branch"] is True


def test_release_workflow_baut_asset():
    """Der nächste Tag erzeugt prüfbar das Release-Asset und liest die Release-Notes."""
    root = Path(__file__).resolve().parents[3]
    workflow = (root / ".github" / "workflows" / "release.yml").read_text(
        encoding="utf-8"
    )
    assert "tsun.zip" in workflow
    assert "manifest.json" in workflow
    assert "rm -rf dist/tests" in workflow
    assert "sha256sum tsun.zip" in workflow
    assert "tsun.zip.sha256" in workflow
    assert "gh release upload" in workflow


def test_download_badges_in_all_readmes():
    """Die vier öffentlichen README-Fassungen zeigen den Release-Download-Zähler."""
    root = Path(__file__).resolve().parents[3]
    for name in ("README.md", "README.de.md", "README.fr.md", "README.es.md"):
        text = (root / name).read_text(encoding="utf-8")
        assert "github/downloads/Ebenhoeh80/ha-tsun-inverter/total" in text


def test_quality_scale_metadata_and_gold_gap_file():
    """Manifest and quality-scale file state an honest Bronze/Gold gap."""
    data = json.loads(_MANIFEST.read_text(encoding="utf-8"))
    assert data["quality_scale"] == "bronze"
    root = Path(__file__).resolve().parents[3]
    quality = (root / "custom_components" / "tsun" / "quality_scale.yaml").read_text(
        encoding="utf-8"
    )
    assert "test-coverage:" in quality
    assert "strict-typing:" in quality
    assert "todo" in quality
