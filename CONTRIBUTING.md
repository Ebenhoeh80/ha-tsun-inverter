# Contributing

Thanks for contributing to `ha-tsun-inverter`.

## Before opening a pull request

- Keep changes focused and aligned with existing code style.
- Add or update tests for behavior changes.
- Run local checks before opening a PR:

```bash
python -m ruff check custom_components/tsun
python -m ruff format --check custom_components/tsun
python -m mypy custom_components/tsun --ignore-missing-imports --explicit-package-bases
python -m pytest custom_components/tsun/tests -q --tb=short
```

## Pull requests

- Describe the problem, the change, and the verification evidence.
- Do not include secrets, private device identifiers, or account data.
- For release-related changes, update `custom_components/tsun/manifest.json`, docs, and changelog notes as needed.
