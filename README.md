# CivicSense AI

A software-only student project for reporting civic problems and studying patterns in public service requests. The planned MVP lets a resident submit a complaint and an optional image, inspect a category suggestion, and track a reviewer's updates.

**Milestone 2** provides a reproducible, local NYC 311 sample of 8,372 requests for structured analysis. No verified citizen narratives are included. No model has been trained or application deployed.

Read the [dataset register and acquisition instructions](docs/datasets/README.md) and [data dictionary](docs/datasets/dictionary.md). To fetch a fresh snapshot outside OneDrive on Windows, run `.\.venv\Scripts\python.exe -m ml.acquire` from the repository root after setup. The standard library handles acquisition. Keep the resulting CSV and manifest private.

## Run the checks on Windows

From the repository root in PowerShell, use the existing environment.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m pytest -q
```

For a fresh clone, install Git and 64-bit Python 3.12 (tested with CPython 3.12.10), then run these commands before the checks.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

If the Windows Python alias fails, substitute the installed interpreter's full path. On this development machine the creation command was

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" -m venv .venv
```

The virtual environment isolates packages. Calling its Python directly avoids activation and shell policy changes. The requirements file pins pytest and its dependencies. A Windows Python 3.12 package index check found compatible distributions for the planned ML tools. Verify joint dependency resolution and run import tests as each milestone adds libraries.

## VS Code and Ruff

Open the repository root with the Python and Ruff extensions enabled. The local workspace settings are ignored by Git. On a fresh clone, use **Python: Select Interpreter** and choose `.venv\Scripts\python.exe`. If an existing window shows a stale version, reload the window and check the interpreter in a new terminal.

Ruff uses the Python 3.12 rules in `pyproject.toml`. The local editor formats Python on save and organizes imports on explicit saves. Run read-only checks with the extension's bundled executable on Windows.

```powershell
$ruff = (Get-ChildItem "$HOME\.vscode\extensions\charliermarsh.ruff*\bundled\libs\bin\ruff.exe" | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
& $ruff check backend ml tests
& $ruff format --check backend ml tests
```

Linting flags mistakes such as unused imports. The formatting check reports inconsistent layout without rewriting files.

## Configuration

No secrets or services are needed. `.env.example` documents the optional setting. Python reads the process environment directly, so copying a file to `.env` alone has no effect.

```powershell
$env:CIVICSENSE_ENV = "test"
.\.venv\Scripts\python.exe -c "from backend.config import get_environment; print(get_environment())"
Remove-Item Env:CIVICSENSE_ENV
```

Use a fresh terminal for this exercise. The default is development. Unknown settings raise an error to catch typos early. Never commit secrets or citizen data. Git ignore rules do not prevent cloud sync, so keep private inputs outside synced folders.

## Repository guide

- `backend/` contains configuration and will house FastAPI.
- `ml/acquire.py` validates and stores a bounded public dataset snapshot.
- `frontend/` and `notebooks/` reserve space for React and experiments.
- `tests/` verifies configuration and acquisition offline.
- [Architecture](docs/architecture.md) explains the proposed design.
- [Roadmap](ROADMAP.md) tracks milestones against the [original specification](PROJECT_SPEC.md).
- [Contributor instructions](AGENTS.md) describe scope and review rules.
