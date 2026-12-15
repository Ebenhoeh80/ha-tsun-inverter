# Home Assistant Marketplace and HACS

English · [Deutsch](MARKETPLACE.de.md)

## Purpose

This repository is structured as one integration repository and can be used as a custom repository in HACS or
the Home Assistant Marketplace. Default-catalog inclusion is handled separately in the
[`hacs/default`](https://github.com/hacs/default) repository.

## Repository requirements

- Public GitHub repository.
- Exactly one integration under `custom_components/tsun/`.
- Root `hacs.json` with a display name.
- Root English README because `hacs.json` sets `render_readme: true`.
- Complete German counterpart for public documentation.
- Valid `manifest.json` with `version`, `documentation`, `issue_tracker`, `codeowners`, category and connectivity.
- Valid PNG brand assets in `custom_components/tsun/brand/` and repository-level `brand/` assets.
- Passing `test`, `hacs` and `hassfest` GitHub Actions.
- A full GitHub release for every catalog-visible version.
- Issues enabled and repository topics configured.

## Brand assets

The integration provides:

- `custom_components/tsun/brand/icon.png` — 256 × 256 PNG;
- `custom_components/tsun/brand/icon@2x.png` — 512 × 512 PNG;
- repository-level `brand/icon.png` and `brand/icon@2x.png` mirrors.

## Manifest metadata

Marketplace and HACS filter and display these values:

- category: `energy.solar_batteries`;
- connectivity: `cloud` and `mqtt`;
- IoT class: `cloud_polling`;
- minimum Home Assistant version: 2024.11.0;
- full release version matching the manifest and Git tag.

The MQTT path remains backward-compatible. The Marketplace and release purpose is the read-only cloud path.

## My Home Assistant link

Users can open the repository through My Home Assistant:

```text
https://my.home-assistant.io/redirect/marketplace_repository/?owner=Ebenhoeh80&repository=ha-tsun-inverter&category=integration
```

On Home Assistant 2026.11 and newer this opens the Marketplace repository page. The legacy
`hacs_repository` redirect remains compatible with older HACS installations.

## Catalog submission

Catalog submission requires a pull request to `hacs/default/integration`, from a branch in a personal fork.
The PR has to pass the HACS action, hassfest, brand, manifest, release and repository checks.

A catalog PR is a separate public action. It must not be opened as an assumption or until the target release,
CI and Brand assets are on `main`.

## Release sequence

1. Merge code and documentation changes to `main`.
2. Run local Ruff, format, MyPy and pytest checks.
3. Verify GitHub `test`, `hacs` and `hassfest` checks.
4. Perform read-only live cloud and HAOS verification where available.
5. Create an annotated tag. `.github/workflows/release.yml` verifies the manifest/tag match, builds `tsun.zip` and publishes or updates the GitHub release asset.
6. Verify the `tsun.zip` asset, digest, manifest and visible GitHub download counter before catalog publication.
7. Open the `hacs/default/integration` catalog PR.
8. Wait for HACS review and readback.
