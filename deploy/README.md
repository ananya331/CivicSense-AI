# Local verification and deployment boundaries

No deployed environment. Development uses [the local platform](../docs/local-platform.md). Test uses discarded PostgreSQL and synthetic data. Staging and production are deliberately disabled by the environment check. Neither CI nor these images can authorize deployment.

## Reproduce on Windows

From the checkout with Python 3.12, Chrome, installed frontend dependencies and Docker Desktop. Leave ports 4317 and 8000 free. Do not use a live database.

```powershell
$p = '.\.venv\Scripts\python.exe'
& $p -m pip check
& $p -m ml.readiness
& $p scripts/test_windows.py
Push-Location frontend
npm.cmd run lint
npm.cmd test
npm.cmd run build
Pop-Location
$env:CIVIC_BROWSER = '1'
$env:CIVIC_PUBLIC_QA = '1'
try { & $p scripts/test_postgres.py }
finally { Remove-Item Env:CIVIC_BROWSER, Env:CIVIC_PUBLIC_QA }
docker build -f deploy/api.Dockerfile -t civicsense-api:local-check .
docker build -f deploy/web.Dockerfile -t civicsense-web:local-check .
```

The readiness command needs the private local snapshot, unlike CI. Leave CIVIC_PREVIEWS unset. The integrated script runs public, PWA and private browser checks against the same temporary instance, checks the restricted role, restores a custom-format dump into another database in the same temporary container, compares revision and account count, then exercises migration reversal. This does not establish disaster recovery across hosts. Measure restore time, data loss, attachment integrity and key recovery with encrypted backups before launch.

The optional Compose database is a separate, empty sandbox bound to a random loopback port and backed by memory. Set CIVIC_SANDBOX_PASSWORD to a unique random value in the session only. Run `docker compose config --quiet`, `docker compose up -d --wait`, then `docker compose port database 5432`. Stopping destroys the sandbox data. Never point development or production at it.

## Promotion design

The API image runs unprivileged and loopback-only. The web image exports static files and licence notices. Neither is a public server. Pin reviewed base digests and scan each rebuilt artifact. Use distinct networks, domains, credentials, encryption keys, databases and logs for each environment. A future same-origin TLS gateway must redirect HTTP, enforce upload size and rate limits, limit forwarded headers to trusted proxies, prevent API caching, redact paths and avoid serving the SPA for API failures. Validate Secure cookies, host and origin allowlists, certificate renewal and protected admin access before any external traffic. Never relax the current loopback guards to make a deployment work.

CI verifies Windows tests and frontend builds. The dependency gate is expected to block while Pillow is vulnerable. Before promotion require owner review, signed image digests, separate migrator and runtime roles, backup and restoration proof, compatible expand-first migrations, synthetic staging tests and the [release checklist](../docs/security/deployment-checklist.md). Monitor readiness, pool waits, SQLSTATE categories, HTTP status counts, latency, memory and disk without raw URLs or identifiers. Stop writes during recovery. Roll back the application digest against a compatible schema. Restore to an isolated database and reconcile writes before cutover if migration data was lost. Do not automatically downgrade live tables.

## Student budget comparison · January 2027

- Local demonstration has zero hosting subscription cost. This is the recommended current path.
- [Render Free](https://render.com/docs/free) can host a disposable synthetic preview at USD 0 within quota. Sleep and ephemeral files affect availability. Free PostgreSQL expires after 30 days. Do not store evidence there.
- [Neon Free](https://neon.com/pricing) lists 100 CU-hours monthly, 1 GB storage and 5 GB egress per project for USD 0. This only addresses the database. A dedicated API, private evidence storage, region selection, recovery and monitoring still need approval. A 1 GB ceiling leaves little room for photographs, indexes and audit history.

Neither option has passed residency, recovery, legal or cost review. Obtain a fresh workload-based quote including taxes, backups and egress before selecting a host.

## Privacy review limits

The [Indian commencement notification](https://www.meity.gov.in/static/uploads/2025/11/c56ceae6c383460ca69577428d36828b.pdf) phases commencement. Have qualified Indian counsel verify applicable dates, roles, exemptions, children’s data, notices, consent and withdrawal, access and correction, grievance handling, retention and erasure, breach notifications and processor or cross-border terms before collecting real data. Plan separate, optional consent for ML. Production use remains blocked. This is an engineering checklist, not a legal determination.
