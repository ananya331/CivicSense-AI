# M6B · Local browser accounts

**M6C–E update.** Follow [the current setup](local-platform.md) for offline password screening, TOTP enrollment and dashboards. The session now also expires after 30 minutes of API inactivity. Earlier interim workspace and MFA notes below describe M6B only.

Use synthetic data only. No email provider, unrestricted sign-up or production access. Administrative TOTP and role dashboards are available locally. Leaving the report page clears its draft without uploading.

## Start on Windows

Start Docker Desktop's Linux engine. With the repository's Python 3.12 environment and frontend dependencies installed, run these in separate PowerShell terminals from the root.

```powershell
.\.venv\Scripts\python.exe scripts/dev_db.py
```

```powershell
Set-Location frontend
npm.cmd run dev
```

Open http://127.0.0.1:5173/register using exactly this host. Use a fresh synthetic address such as a unique alias ending in @example.org. Enter a made-up name and a unique 15–128 character test passphrase in the verification form. Use the same mailbox procedure for recovery. In a third terminal read only your test code privately.

```powershell
$email = (Read-Host 'Synthetic email').Trim().ToLowerInvariant()
$purpose = 'verify' # change to 'reset' for recovery
$hash = [System.Security.Cryptography.SHA256]::Create()
$id = [BitConverter]::ToString($hash.ComputeHash([Text.Encoding]::UTF8.GetBytes($email))).Replace('-','').ToLowerInvariant()
$hash.Dispose()
Get-Content -LiteralPath (Join-Path $env:LOCALAPPDATA "CivicSense-AI\mail\$id-$purpose.txt")
```

The mailbox is a local simulation of delivery. Anyone able to read this Windows profile can read the delivered codes. Do not share terminal captures. Plaintext files persist until overwritten or removed by the operator. PostgreSQL stores only digests. Resending replaces the previous code. An ineligible request receives the same HTTP acknowledgement but no usable code. Only synthetic citizens can recover here. Use the restricted interactive command below for a separate administrator.

```powershell
.\.venv\Scripts\python.exe scripts/dev_db.py admin
```

Stop both servers with Ctrl+C. Stop PostgreSQL with `docker stop civic-dev-6b` to free memory. The launcher restarts it and rediscovers the loopback port. Re-launch the API after database restarts. Never remove the named volume or overwrite the configuration.

## Data and permissions

A pinned PostgreSQL 17 Alpine container uses one CPU and 384 MiB with volume civic-dev-6b-data. Connection settings come from a generated per-user file under %LOCALAPPDATA%\CivicSense-AI\database-6b.json outside the repository. Keep this plaintext local secret file private. Only the dedicated development cluster owner runs migrations, grants and admin provisioning. The API receives the restricted civic_api URL via its environment. Docker administrators and processes under your account are trusted locally. Use managed secrets and a dedicated non-superuser migration owner before production.

Migration 0002 adds challenges keyed by SHA-256 digest with unique mailbox and purpose plus expiry. Runtime can select, insert and delete challenges but cannot write account roles. Existing account, complaint and audit rows remain intact. Rollback removes pending challenges only. Test rollbacks on disposable infrastructure. Existing M5 accounts are not retroactively verified. Do not import them into public access.

## API contract

Vite proxies /api/auth/* to loopback FastAPI /auth/* during development and preview. Leave cross-origin access disabled. Every write requires an allowed Origin and X-Civic-Request header. Cross-site fetch metadata is rejected. See [OWASP CSRF guidance](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html). Do not deploy this proxy as a production edge.

| Method and route under /auth | Contract |
|---|---|
| POST register or forgot | Email only. Generic 202. Local code expires in 15 minutes. |
| POST verify | Name, code and password. Consume verification code and create citizen atomically. |
| POST reset | Code and password. Consume reset code and revoke all sessions in one transaction. |
| POST login | Email and password. Return profile and expiry. Rotate the presented session and set a host-only HttpOnly SameSite Strict cookie. Secure on HTTPS. |
| GET session | Identity and expiry or null. Restore on reload. |
| GET citizen or admin | Enforce matching role. Return only caller profile. |
| POST logout | Revoke session and expire cookie. |

The M5 bearer login and immediate registration contracts are available only in the explicitly injected legacy test harness. Profile, complaint and audit endpoints now read the browser cookie by default. A four-hour absolute lifetime is enforced server-side. Session secrets are random 32-byte values. Passwords use Argon2id. Failed authentication uses a generic response and dummy hash verification. Each process limits auth attempts to 12 per client per minute excluding logout, plus six logins and three requests per code purpose per email per minute. The proxy shares one loopback budget. The current API also expires sessions after 30 idle minutes. Distributed protection is pending.

React keeps identity in memory. The header reflects session state. A channel signals changes between tabs without transmitting secrets. Protected pages ask the API for role access. Return destinations are limited to the account's own workspace. A 401 means login is needed. A 403 means the account lacks access. Avoid private data in URLs, storage or service-worker caches.

## Verify with synthetic accounts

Stop the API before the persistence check. It creates a random fixture and restarts only the dedicated development container. Each run retains its synthetic account. The full PostgreSQL suite uses a different disposable cluster.

```powershell
.\.venv\Scripts\python.exe scripts/dev_db.py check
.\.venv\Scripts\python.exe scripts/test_windows.py
.\.venv\Scripts\python.exe scripts/test_postgres.py
```

Restart the API. From frontend run sequentially with local Chrome installed.

```powershell
npm.cmd run lint
npm.cmd test
npm.cmd run build
node tests/auth.mjs --screenshots
node tests/browser.mjs
npm.cmd audit
```

The auth suite creates a synthetic account and tests local recovery. Wait a minute between repeated login experiments if throttled. Captures use empty forms. [Desktop light](preview/login-light-1440.png) · [Desktop dark](preview/login-dark-1440.png) · [Phone light](preview/login-light-390.png) · [Phone dark](preview/login-dark-390.png).

Exercise — log in, refresh, then open /admin as a citizen. Explain why hiding that link cannot replace a server permission check. Compare browser expiry with server revocation after reset. Keep codes and cookie values out of screenshots.
