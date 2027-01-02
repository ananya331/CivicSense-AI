# CivicSense AI — Intelligent Civic Issue Reporting and Infrastructure Analytics for India

Before any supervised experiment, run `python -m ml.preflight` from the project environment. It checks development files and package pins without training. See the [experiment protocol](docs/vision/experiment.md) and [scheduled maintenance instructions](docs/BACKUP_AND_RECOVERY.md).

[Paired image review](docs/vision/mobile.md) · [Backup and recovery](docs/BACKUP_AND_RECOVERY.md) · [Security and performance evidence](docs/security/review-checkpoint.md)

[Independent setup and recovery](docs/HANDOFF.md) · [Study guide source](docs/study/README.md) · [PR audit notes](docs/pr-audit.md)

[CV wording and interview practice](docs/portfolio.md) · [Device QA checklist](docs/portfolio.md#physical-qa-handoff) · [Indian dataset review](docs/datasets/readiness-update.md) · [Privacy operations](docs/security/local-operations.md)

Kolkata residents can document a street issue, keep evidence private, prepare a municipal complaint and follow up. Reviewers can compare possible duplicates and inspect broad patterns without publishing individual locations. This is a local student demonstration with synthetic accounts.

[Walkthrough and architecture diagrams](docs/review-guide.md) · [Privacy-safe screenshots](docs/preview/README.md) · [ML experiment card](docs/vision/experiment.md) · [Testing and deployment gates](deploy/README.md)

The application uses multilingual lexical ranking and density grouping of protected grid cells. The image classifier is awaiting human review and approval. No trained model is serving predictions.

**Current local app · Stages 6C–6E.** [Start the citizen platform, enroll an administrator and verify the PWA](docs/local-platform.md). Use synthetic data only. Older milestone notes describe the earlier state. No public deployment or municipal integration.

**Stage 6B · Local authentication.** Start the isolated PostgreSQL database, API and frontend with the [account guide](docs/authentication.md). Use synthetic accounts only. Public registration, real email and deployment remain blocked.

Submission does not contact KMC or any government agency.

**Milestone 3** includes [geospatial analysis and separate benchmark reports](docs/analysis/README.md), [Kolkata notebook](notebooks/01_kolkata.ipynb) and [NYC notebook](notebooks/02_nyc_benchmark.ipynb). The [historical Kolkata reference](docs/datasets/india.md) lacks wards 142–144. No current routing, Indian complaint statistics, fitted model or deployment is claimed. Map credit DataMeet Trust, Pune chapter, [CC BY-SA 2.5 India](https://creativecommons.org/licenses/by-sa/2.5/in/).

The [NYC 311 register](docs/datasets/README.md) covers 8,372 records retained only for international benchmarking and engineering validation. Its separate command remains `.\.venv\Scripts\python.exe -m ml.acquire`. See the [data dictionary](docs/datasets/dictionary.md). Keep local snapshots outside Git and OneDrive.

**Milestone 10A** prepared a [600-image Indian RDD2022 subset](docs/vision/README.md) for local annotation research. See the [vision notebook](notebooks/03_india_road_audit.ipynb) and [aggregate chart](docs/vision/road_audit.png). The acquisition command downloads only selected ranges. There is no verified normal-road class, Kolkata-specific validation or trained model. Keep images, annotations and private previews outside Git and OneDrive.

**Milestone 10B · Stage 1 approved.** Follow the [private review guide](docs/vision/review.md). From PowerShell run `.\.venv\Scripts\python.exe -m ml.review --reviewer reviewer01` using a consistent local alias. Training, large installs and transfers remain on hold. The [training pins](requirements-training.txt) are a proposal only.

## Milestone 6A · Public website

[Review all public screens](docs/preview/README.md) · [Routes and architecture](docs/frontend.md) · [Contributor workflow](CONTRIBUTING.md)

From the project root use `Set-Location frontend`, then `npm.cmd ci` for a fresh checkout and `npm.cmd run dev`. Open [the local preview](http://127.0.0.1:5173/). Read the [design walkthrough, test commands and screenshots](docs/frontend.md). Use `/report` to prepare a local photo draft or `/guide` for advice. Stage A never sends the draft, connects to PostgreSQL or accesses private annotation.

## Milestone 5 · Citizen API

The [local backend guide](docs/backend.md) covers PostgreSQL setup, accounts, reports, uploads, API documentation and exercises. Run `.\.venv\Scripts\python.exe scripts/test_postgres.py` with Docker Desktop for a disposable integration run. The Windows launcher below runs the same suite with in-memory backend fixtures. Both are independent of private annotation. M6 remains subject to approval.

## Private browser review

See the [design system](docs/design-system.md), [UI review checklist](docs/ui-ux-guidelines.md) and synthetic [phone](docs/vision/fixture-phone.png) and [desktop](docs/vision/fixture-desktop.png) previews.

Mobile review is approved and human verification continues independently. Training remains paused. The laptop-only command is `.\.venv\Scripts\python.exe -m ml.review_web --reviewer reviewer01` (use your existing alias). See the [phone connection and testing guide](docs/vision/mobile.md) before enabling Wi-Fi. Never share the terminal code.

The separate [citizen PWA](docs/architecture.md) is planned for Kolkata first, with a responsive React interface and FastAPI backend.

## Run the checks on Windows

From the repository root in PowerShell, use the existing environment.

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts/test_windows.py
```

For a fresh clone, install Git and 64-bit Python 3.12 (tested with CPython 3.12.10), then run these commands before the checks.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-analysis.txt -r requirements-backend.txt
```

If the Windows Python alias fails, substitute the installed interpreter's full path. On this development machine the creation command was

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe" -m venv .venv
```

The Windows Python 3.12 analysis snapshot includes pytest, Jupyter and the scientific stack. The earlier requirements-dev.txt alone covers M1 tests only. The test runner isolates temporary files and disables pytest's cache for this invocation. See [Windows troubleshooting and snapshot prerequisites](docs/analysis/README.md#running-on-windows) before running `.\.venv\Scripts\python.exe -m ml.analyse`. Opening a notebook in VS Code requires selecting the project .venv kernel. Keep saved notebook outputs clear of individual records.

## VS Code and Ruff

Open the repository root with the Python and Ruff extensions enabled. The local workspace settings are ignored by Git. On a fresh clone, use **Python: Select Interpreter** and choose `.venv\Scripts\python.exe`. If an existing window shows a stale version, reload the window and check the interpreter in a new terminal.

Ruff uses the Python 3.12 rules in `pyproject.toml`. The local editor formats Python on save and organizes imports on explicit saves. Run read-only checks with the extension's bundled executable on Windows.

```powershell
$ruff = (Get-ChildItem "$HOME\.vscode\extensions\charliermarsh.ruff*\bundled\libs\bin\ruff.exe" | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
& $ruff check backend ml tests scripts notebooks
& $ruff format --check backend ml tests scripts notebooks
```

Linting flags mistakes such as unused imports. The formatting check reports inconsistent layout without rewriting files.

## Configuration

The default tests need no secrets or running services. The API needs an explicit local PostgreSQL URL. `.env.example` documents the optional setting. Python reads the process environment directly, so copying a file to `.env` alone has no effect.

```powershell
$env:CIVICSENSE_ENV = "test"
.\.venv\Scripts\python.exe -c "from backend.config import get_environment; print(get_environment())"
Remove-Item Env:CIVICSENSE_ENV
```

Use a fresh terminal for this exercise. The default is development. Unknown settings raise an error to catch typos early. Never commit secrets or citizen data. Git ignore rules do not prevent cloud sync, so keep private inputs outside synced folders.

## Repository guide

- `backend/` contains the FastAPI application, database schema and Alembic migrations.
- `ml/acquire_india.py` saves Kolkata geography. `ml/acquire.py` preserves the NYC benchmark.
- `ml/road_source.py`, `ml/road_audit.py` and `ml/road_figures.py` acquire and inspect Indian imagery. Notebooks explain the analysis. The public React interface lives in `frontend/`.
- `tests/` covers configuration, data, annotation and citizen API behaviour.
- [Architecture](docs/architecture.md) explains the proposed design.
- [Roadmap](ROADMAP.md) tracks milestones against the [original specification](PROJECT_SPEC.md).
- [Contributor instructions](AGENTS.md) describe scope and review rules.
