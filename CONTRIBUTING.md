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

### Windows test environment

On Windows, run Home Assistant and `pytest` tests inside **WSL2** (for example Debian or Ubuntu),
not with native Windows Python. The Home Assistant test plugin imports the standard-library module
`fcntl`, which is not available on Windows and otherwise produces:

```text
ModuleNotFoundError: No module named 'fcntl'
```

Use a Linux virtual environment in the WSL distribution:

```bash
cd /mnt/c/Users/<windows-user>/OneDrive/Coding/ha-tsun-inverter
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt  # if the repository provides it
python -m pytest custom_components/tsun/tests -q --tb=short
```

Do not reuse a virtual environment created by Windows Python. Run the complete pytest command
inside WSL; CI already uses Linux and provides the same `fcntl` runtime.

## Pull requests

- Describe the problem, the change, and the verification evidence.
- Do not include secrets, private device identifiers, or account data.
- For release-related changes, update `custom_components/tsun/manifest.json`, docs, and changelog notes as needed.
