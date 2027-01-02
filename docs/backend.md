# M5 · Independent citizen reporting API

**Historical M5 guide.** Use the [M6B contract and startup guide](authentication.md) for current development. The bearer examples below apply only to legacy fixtures.

The laptop hosts a local learning application for Kolkata. Submitting a report changes this platform only. No authority is contacted. Human image verification can continue in another terminal. No part of the server needs the review data, a GPU or a trained model.

## Try it without keeping any citizen data

From the repository root in PowerShell with Python 3.12, run the following. Installation is only necessary on a fresh environment. Use the existing Docker Desktop Linux engine for the second test run.

```
.\.venv\Scripts\python.exe -m pip install -r requirements-analysis.txt -r requirements-backend.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts/test_windows.py
.\.venv\Scripts\python.exe scripts/test_postgres.py
```

The ordinary launcher gives the API fresh in-memory SQLite fixtures and uses isolated Windows scratch space. The second command for tests runs the suite against PostgreSQL with a unique test container, temporary database storage, random credentials, a random loopback port and synthetic inputs. It also checks the migration against metadata, restricted permissions, Uvicorn HTTP responses, a concurrent transition and downgrade/upgrade. It stops only its own container. The migration downgrade drops tables. Never run it against a populated development database. The fixture role changes and session expiration simulations require owner access only inside this disposable test.

## Optional persistent development database

Use this only when you want to keep local development accounts between sessions. Docker Desktop is already available on this laptop. One small Alpine container avoids another installed service. Its memory limit excludes the Docker VM. On an 8 GB laptop close unused containers and notebooks and stop this database when idle. Do not enable LAN access. Check that Docker stores its volumes outside synced folders. Docker administrators can inspect container variables and read the volume. Use independent local-only passwords, never production credentials. Store both secrets in a password manager.

### First setup

Open a new PowerShell terminal. Run these helper definitions again in each new terminal. They prompt without including passwords in shell history. Use separate randomly generated passwords of at least 24 ASCII letters and digits.

```powershell
$py = ".\.venv\Scripts\python.exe"
function Read-CivicDbSecret([string]$Label) {
    $secret = Read-Host $Label -AsSecureString
    $value = [System.Net.NetworkCredential]::new("", $secret).Password
    if ($value -cnotmatch '^[A-Za-z0-9]{24,128}$') { throw "Use 24 to 128 letters and digits" }
    return $value
}
function Set-CivicApiLogin {
    $runtime = Read-CivicDbSecret "Restricted API database password"
    $env:CIVICSENSE_DATABASE_URL = "postgresql+psycopg://civic_api:$runtime@127.0.0.1:55432/civic_dev"
}
```

Use a new container and a new named volume dedicated to this project. Stop if either name already belongs to a different resource. Docker initializes the owner password only for an empty volume.

```powershell
$env:POSTGRES_PASSWORD = Read-CivicDbSecret "New database owner password"
$image = "postgres:17-alpine@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325"
docker run --name civicsense-m5 --memory=384m -d -p 127.0.0.1:55432:5432 -e POSTGRES_PASSWORD -e POSTGRES_DB=civic_dev -v civicsense-m5-data:/var/lib/postgresql/data $image
docker exec civicsense-m5 pg_isready -h 127.0.0.1 -U postgres -d civic_dev
```

Repeat the readiness command until it reports accepting connections. If the port is occupied, choose another unused loopback port and update **both** URLs. Do not start a second copy on the same volume. Run each next step only after the previous one succeeds.

```powershell
$env:CIVICSENSE_DATABASE_URL = "postgresql+psycopg://postgres:$($env:POSTGRES_PASSWORD)@127.0.0.1:55432/civic_dev"
Remove-Item Env:POSTGRES_PASSWORD
& $py -m alembic upgrade head
& $py -m alembic check
$env:CIVICSENSE_RUNTIME_PASSWORD = Read-CivicDbSecret "New restricted API database password"
& $py -m backend.provision
Remove-Item Env:CIVICSENSE_RUNTIME_PASSWORD
& $py -m backend.admin
Remove-Item Env:CIVICSENSE_DATABASE_URL
```

Alembic creates the tables. Provision creates the restricted database login once. The optional admin command creates a new application administrator with a separate email and password, using the owner connection. It cannot promote an existing public account. Never start Uvicorn under the owner login.

### Start the API

If the database was stopped, run `docker start civicsense-m5` first. Use the helper definitions above and enter the restricted password.

```powershell
Set-CivicApiLogin
& $py -m uvicorn backend.main:create_app --factory --host 127.0.0.1 --port 8000 --no-proxy-headers --no-access-log
```

The factory reads the process environment. No .env file is read. Keep credentials out of files and screenshots. In a second terminal check the database connection and OpenAPI contract.

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health/ready
(Invoke-RestMethod http://127.0.0.1:8000/openapi.json).paths
```

Open [Swagger UI](http://127.0.0.1:8000/docs) for interactive API documentation. Its default browser assets can require internet access. Use only throwaway development credentials and synthetic content there. The JSON contract is local. Stop Uvicorn with Ctrl+C, clear the URL and stop the database to release resources.

```powershell
Remove-Item Env:CIVICSENSE_DATABASE_URL
docker stop civicsense-m5
```

## API walkthrough

Register with `name`, `email` and a unique password of 15–128 characters. Login takes email and password. Use the returned `access_token` in the Swagger Authorize dialog or send `Authorization: Bearer <token>`. Never put it in a URL, persistent browser storage or a log. Logout invalidates this token. Other sessions have their own expiry.

| Method and path | Purpose |
|---|---|
| GET /health/live and /health/ready | Process response and access to the six tables |
| POST /auth/register, /auth/login, /auth/logout | Create a citizen, issue or revoke a session |
| GET and PATCH /me | Read the profile or edit the display name |
| GET /categories | List supported manual categories |
| GET /reports/suggestion | Authenticated citizen capability check. Disabled by default. |
| POST /reports/suggestion | Explicit opt-in draft guidance using description, interface language and optional image. Returns a category, explanation, model version and limitations, or null when unsupported, uncertain or unavailable. Does not create a complaint. |
| POST /complaints | M5 injected fixture only. The browser app creates reports through POST /reports with a stable submission UUID and optional photo. |
| GET /complaints | Own reports, or all reports for an administrator. Filter by status, category, city and ward. Use limit 1–50 and offset 0–100000 |
| GET /complaints/{case_id} and /complaints/{case_id}/history | Details and chronological changes visible to the owner or admin |
| PATCH /complaints/{case_id}/status | Admin changes status with an optional public note. Rejection requires a note |
| GET /complaints/{case_id}/photo | Owner or admin retrieves JPEG. Standalone POST is confined to the M5 fixture. |
| GET /admin/audit | Admin-only events with limit and offset |

For browser reports and follow-ups, retry the original identifier only with the same fields and evidence. The server compares sanitized JPEG bytes, including absence. Metadata removed during processing does not distinguish requests. A different encoder version may produce a conservative conflict. On HTTP 409 inspect the saved record before starting a new submission. No original image or extra digest is retained.

Minimal synthetic example for the disposable learning workflow, never a real municipal report.

```json
{"category":"pothole","description":"Test only · सड़क · রাস্তা · sadak","locality":"Test locality","ward":"144"}
```

The API defaults to Kolkata Municipal Corporation, Kolkata, West Bengal, state. Outside that default explicitly provide `municipality`, `city`, `region` and `region_type` (state or union_territory). Ward is optional free text. PIN is a six-digit string with a nonzero first digit. Supply latitude and longitude together or omit both. Coordinates are range-checked. No address, ward, PIN assignment or GPS accuracy is certified. The historical map covers only 141 wards. Wards 142–144 can be entered manually without inventing boundaries. Unicode text supports English, Hindi, Bengali and Hinglish. There is no automatic translation. Instants are stored as timezone-aware timestamps and displayed with the Asia/Kolkata offset +05:30.

`submitted → in_review → resolved` is the normal workflow. Rejection is possible from either open stage. Terminal records cannot be reopened in this version. An admin sends `{"status":"in_review"}`. Changes are independent platform actions and do not establish municipal repairs.

For a synthetic photo in PowerShell, after setting `$token` and `$caseId` privately from login and submission, use the test fixture below. Do not use a private review photograph.

```powershell
$headers = @{Authorization = "Bearer $token"}
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/complaints/$caseId/photo" -Headers $headers -ContentType "image/png" -InFile ".\docs\vision\fixture-phone.png"
```

Structured API errors include `error.status`, `error.message` and `error.fields`. Check 401 for authentication, 403 for role, 404 for absent or inaccessible records, 409 for conflicting changes, 413 for size, 415 for format, 422 for validation, 429 for throttling and 503 for database readiness. For a 503 check the container, migration and runtime grants before retrying. Never paste secret connection strings into bug reports.

## How to explain the engineering

- A primary key identifies one row. Foreign keys link the report to its owner, history, audit events and optional photo. See the [relationship diagram](architecture.md). Separate SQLAlchemy models and Pydantic contracts prevent internal fields from becoming public by accident.
- The API fetches a citizen's record through an ownership filter. An ID alone grants nothing. PostgreSQL row locks serialize competing changes. The new status, history and audit event commit together. A failed transaction rolls back on session close.
- Passwords use salted Argon2id with 32 MiB, three passes and one lane. A separate random 32-byte session secret expires in four hours. Only its SHA-256 digest is stored. The runtime database login cannot write account roles or modify existing audit/history rows. The application administrator is an account role and never receives database credentials. See [OWASP password storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html).
- Authentication endpoints share 12 attempts per minute per client address per process. JSON writes are capped at 32 KiB. Raw photos are limited to 4 MiB and 8 million pixels. Pillow checks format, decodes a still, applies orientation and emits a fresh JPEG up to 2048 px per side. This strips metadata but does not anonymize visible faces or plates. Keep uploads private. See [OWASP upload guidance](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html).
- Audit records capture registration, login attempts reaching password verification, logout, profile changes, complaint transitions and photo access without copying email, passwords, descriptions or coordinates. They are not a tamper-proof external log.
- Before any public release address email verification and recovery, abuse prevention across workers, TLS, browser session protections, user consent, deletion and retention, storage encryption, tested backups, media review, monitoring and independent security testing. The role provisioning command is for a fresh dedicated cluster. Review grants whenever migrations add objects.

## Practice and interview questions

1. With a local test account submit the example. Compare `GET /complaints?ward=144&limit=1` with a second account. Explain why the totals differ. Log out and retry the old token.
2. With an administrator move the synthetic case into review. Attempt the same transition again and verify that history gained only one entry.
3. Inspect `tests/test_backend.py` and add a negative test for an invalid PIN. Run both suites.

**Why run PostgreSQL tests if SQLite passes?** SQLite fixtures make quick checks cheap. PostgreSQL exercises database permissions, migrations, real row locking and timezone behaviour.

**Why save a complaint before attaching a photo?** An upload can fail on a slow phone. Independent submission gives the user a durable case ID and a chance to retry.

**What stops an AI outage from blocking submissions?** Manual categories are required and the submission path has no dependency on the optional prediction interfaces.
