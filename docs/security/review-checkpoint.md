# Security verification | 2 January 2027

Latest maintenance run supersedes earlier counts below. Windows and PostgreSQL each passed 130 tests. Chrome simulations covered eight viewports, public and authenticated workflows, three languages, two themes, offline cache controls and both roles. Readiness passed 60/60 at 57.8 ms p95. The four-client mixed fixture passed 36/36 at 53.2 ms p95. Two scheduled tasks ran successfully on demand. A future scheduled trigger still depends on user login and available resources. A deployment decision requires independent testing beyond these checks.
Release decision **NO-GO**. Assessments use [OWASP ASVS 5.0.0](https://owasp.org/www-project-application-security-verification-standard/) as a review reference. A pass below applies only to the named check. No Level 2 certification or full control mapping.

| Area | Result | Evidence and next test |
| --- | --- | --- |
| Secret scanning | PASSED | Gitleaks found no matches over 22 reachable commits before this change. Continue staged and history scans. |
| Authentication and admin MFA | PARTIALLY IMPLEMENTED | Local synthetic recovery, idle expiry, logout and MFA tests. Production email, MFA recovery and revocation drills remain. |
| Account and object isolation | PARTIALLY IMPLEMENTED | API ownership and role tests, private cache checks. Complete independent endpoint and database-role review. |
| Form, API and image safety | PARTIALLY IMPLEMENTED | Origin, CSRF, size, evidence retry and malformed-value tests. Visible redaction requires human confirmation. |
| Abuse controls | PARTIALLY IMPLEMENTED | Single-process budgets and per-IP login checks. Shared limits and distributed abuse tests outstanding. |
| Paired annotation | PARTIALLY IMPLEMENTED | Existing journal read-only session checks, separate synthetic saves, revision conflicts and TLS denial for unlisted source. Actual device trust, Wi-Fi reachability and real saves pending. |
| Database | PASSED | Disposable PostgreSQL roles, migration reversal and 124 tests. Production transport and independent restoration still need review. |
| Dependencies | PARTIALLY IMPLEMENTED | Direct backend and tracking audit, npm audit and high-severity Bandit checks clean. [Pillow 13.1.0](https://github.com/python-pillow/Pillow/releases/tag/13.1.0) includes [10641](https://github.com/python-pillow/Pillow/pull/10641). Check full transitive dependencies, medium findings and unused assets before release. |
| Production configuration | FAILED | Development-only gate. No approved public TLS environment, hosted secrets, verified HSTS or complete release candidate. |
| Backup | PARTIALLY IMPLEMENTED | Local encrypted-volume rehearsal passed. Need independent encrypted copy, scheduled execution evidence and production grants/keys rehearsal. |
| Performance | PARTIALLY IMPLEMENTED | Results below. Authentication and upload scale and sustained database resource use unmeasured. |
| Privacy and logging | PARTIALLY IMPLEMENTED | Review logs suppress request details. Complete audit immutability, consent, retention and deletion assessment. |
| CI | PARTIALLY IMPLEMENTED | Prior PR #3 head passed both jobs. Daily schedule proposed for default branch. Container vulnerability scans and notification delivery need monitoring. |
| Hardware accessibility | NOT TESTED | Nine Chrome viewport simulations do not establish iPhone, Android or screen-reader support. |

## Repeatable local bursts
Set $env:CIVIC_SCALE='1' and run .\.venv\Scripts\python.exe scripts/test_postgres.py. Use only the disposable loopback server. The probe checks memory before each synchronized wave, stops on failures and measures successful readiness requests. The harness and Uvicorn share a process. CPU uses one logical processor as 100%. RSS is a sample after the burst. No browser or production user equivalence.

| Clients | OK | Mean ms | p95 ms | OK/s | CPU % | RSS MiB |
| --- | --- | --- | --- | --- | --- | --- |
|10|10|66.8|94.6|105.2|99.7|89.6|
|25|25|133.8|205.3|111.7|114.2|90.6|
|50|50|253.9|394.1|122.2|119.3|95.2|
|100|100|623.4|930.0|101.0|106.4|104.7|

The extra burst doubled latency beyond 50 with lower throughput. The three pooled connections plus one overflow, worker scheduling and the load generator need separate profiling. No proof of root cause for the earlier 503. Four-client mixed fixture passed 36/36 at 56.5 ms p95.

## Operator checks
Review Actions daily, enable personal workflow failure notifications, investigate failed steps privately and require successful reruns. The 01:23 UTC schedule runs only on the default branch once merged and enabled, subject to runner availability and budget. Weekly review denials, advisory updates, backup outcomes and least privilege. Monthly rehearse recovery and review log access. Use only isolated fixtures on authorized local targets. Stop on unexpected traffic, failures or memory pressure. Never send private data to public scanners.
