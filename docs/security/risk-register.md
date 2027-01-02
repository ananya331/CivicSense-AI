# Security risk register

2 January maintenance evidence. Both Windows jobs returned exit code zero on demand. Daily execution and failure notifications still need observation over time. SQLite tracker snapshots include committed WAL pages. Each database suite passed 130 tests. Bounded windows, early denial headers, concurrent updates, missing training pins and pre-approval export denial have synthetic coverage. Training-only Torch 2.9.1 returned five advisory matches and was replaced in the proposal with 2.13.0 plus torchvision 0.28.0. Direct audit passed, runtime untested. Automated container checks must fail on high or critical matches. Retain release hold.

Latest storage evidence supersedes the earlier hold on copying. Owner confirmed BitLocker protection on C:. The restricted destination is outside the detected OneDrive root. Local restore verified the source, both guides, all journal events and PostgreSQL revision and table counts. Same-device failure remains possible. Shared-source phone sessions lose per-device network distinction. Require separate codes and browsers. A root certificate adds temporary device trust and must be removed after review.

Paired reviewer checkpoint. 124 tests per database passed. Synthetic paired sessions isolated views, rejected unauthorized addresses and saved to a reopened SQLite journal. Concurrent separate writers committed successfully. A real phone TLS and firewall rehearsal is still required. No live write test without genuine reviewer action. See [current assessment](review-checkpoint.md).

Recovery update, 2 January 2027. Both isolated suites passed 120 tests including a synthetic SQLite WAL restore, missing input and overwrite refusal. A restored source bundle passed Git integrity checks. Private destination encryption could not be verified. No private backup or real recovery claim. Require confirmed encryption, an off-device copy, restricted access, recovery key custody and an isolated full restore. Latest loopback probe passed 60/60 readiness and 36/36 mixed requests, p95 179.5 and 125.1 ms respectively. Earlier measurements below are historical.

Image processing boundary (2 January 2027). Both Python environments pin Pillow 13.1.0. No direct ImageMath use found. The direct backend audit reported no matches and 86 Windows tests passed on the correction branch. Confirm CVE-2026-137940 remediation against upstream before release. A clean audit alone cannot establish that the underlying issue was fixed.

## Local checkpoint · 2027-01-02

After adding narrative validation, Windows SQLite and PostgreSQL each passed 108 tests. The repeat readiness probe passed 60/60 with p95 56.2 ms. [Hosted verification of 4781765](https://github.com/ananya331/CivicSense-AI/actions/runs/53265553194) passed packaging and Windows tests, then correctly blocked on CVE-2026-137940. Do not waive the dependency check.

Release remains blocked. Scope and limitations supersede older evidence below.

- **R4/R5.** Synthetic Chrome tests verified an opaque cover on an exported JPEG and disabled submission during editing. The tool depends on human selection. Uncovered details, shared devices, printing, browser-generated headers, retention and deletion remain risks. Both trend and map groups require five distinct users. Time differencing and multiple accounts remain possible.
- **R6.** PostgreSQL 17.12, 100 tests passed, restricted runtime checks and migration round trip passed. With six clients 60 of 60 readiness requests succeeded, p95 55.1 ms in the final integrated run. The earlier 503 was not reproduced. No sustained write-load conclusion. Disposable pg_dump and pg_restore matched revision and account count only. Production recovery and key restoration remain open.
- **R7.** Gitleaks 8.30.1 reported no matches across 12 previously reachable commits. New changes scanned separately. Bandit 1.9.4 reported five medium URL-opening findings and low tooling findings in backend, ml and scripts, no high findings. Review redirects, provenance, subprocess paths and assertions before release. Frontend npm audit reported zero findings. Direct pinned backend audit is not transitive coverage.
- **R11.** The January 2 pip-audit result includes CVE-2026-137940 in Pillow 13.0.0. No fixed release was listed. Do not enable ImageMath evaluation. Recheck upstream, then retest image handling. Trivy 0.77.0 found 54 high findings across 17 distinct vulnerabilities in the original slim API build. A pinned Alpine build with updated busybox, ssl_client and sqlite-libs packages and the final static web image returned no HIGH or CRITICAL matches in the local rescan. This does not close the Pillow finding or establish runtime security.
- Authentication secrets, delivery and recovery remain development-only. No hosted environment, production identity provider, TLS, legally approved retention schedule or public release. See [release boundaries](../../deploy/README.md).

Baseline 2027-01-01 · M6A working tree. All rows open. Severity estimates potential impact and exposure if the feature goes live without controls. These are planning risks, not confirmed exploits. Critical means potential system-wide compromise. High includes serious private data or account exposure. Medium includes limited disruption. Low covers minor residual impact. Critical and high findings block launch pending remediation and retest.

| ID | Severity and risk | Owner and mitigation | Evidence available | Unresolved verification |
|---|---|---|---|---|
| R1 | Medium · local draft disclosure or memory pressure | M6A frontend author · transient state, image limits, URL release | frontend/tests/photo.test.mjs and prior M6A browser runs at eight sizes in frontend/tests/report.mjs | Physical Android and iPhone memory, camera and history behaviour |
| R2 | High · session theft or takeover | M6B identity author · rotation, CSRF, throttling, recovery and MFA | tests/test_backend.py profile logout and expiry tests passed | Browser cookie integration, fixation, enumeration, email and MFA checks |
| R3 | High · unauthorized records or privilege changes | M6B–D API author · scope reads and writes | Backend private scope and workflow tests passed | Full two-user and administrator integration matrix |
| R4 | High · unsafe upload or identity disclosure | M6C upload author · sanitize, isolate and limit storage | Backend upload and invalid content tests passed | End-to-end quotas, retrieval, scanner assessment and visible identifiers |
| R5 | High · citizen re-identification or excessive retention | M6C–E privacy reviewer · minimize, redact, expire | Local-only M6A flow documented in [frontend guide](../frontend.md) | Retention decisions, deletion drill, cache isolation, legal review |
| R6 | High · database compromise or loss | Database maintainer · restrict roles and restore backups | [Database design](../backend.md) only for this review | Live grants, network isolation, backup and restore evidence |
| R7 | Critical · compromised release credentials or build | Repository maintainers · pin, review and scan | pip check passed for dependency consistency only | History, advisory, CI permission and repository settings reviews |
| R8 | High · public exposure of private services | Release owner · isolate networks and restrict routing | No staging verification | Hosting, TLS, headers, rollback and monitoring rehearsal |
| R9 | High · malicious model or data leakage | ML author · reviewed inputs, safe loading and fallback | No citizen inference enabled in Stage A | Artifact rejection, consent and leakage tests before integration |
| R10 | High · API resource abuse or injection | API author · strict schemas, limits and egress controls | Backend no-leak-or-flood and boundary tests passed | Production limits, timeouts, distributed abuse and error review |

Baseline local checks passed for 77 Python tests, 5 frontend unit tests, Ruff lint and format, TypeScript and ESLint. Browser evidence is from the preceding Stage 6A run. No security scanner results were collected in this documentation pass.

For each change append date, affected revision, named assignee, severity rationale, status, mitigation, evidence location, residual limitation, due milestone and reviewer. Keep sensitive details private. Close only after a linked retest. Reopen on regression. For lower risks record explicit owner acceptance and review date. Mark inapplicable features with evidence of isolation and revisit before enabling them.

## M6B · Local authentication review

Open risks from the M6A baseline remain release blockers. Evidence below supersedes earlier gaps only for the local configuration. Review by the second contributor is pending.

| Risk and owner | Control and local evidence | Remaining work |
|---|---|---|
| R2 high · identity author | tests/test_browser_auth.py covers Argon2id, two cookie modes, CSRF rejection, rotation, expiry, account and client throttles, recovery, replay and revocation. frontend/tests/auth.mjs checks the integrated flow. | Synthetic addresses only. Plaintext delivered codes persist in the local mailbox. Verify provider, secure mailbox lifecycle, enumeration timing, breached-password checks, idle expiry, proxy trust, cross-worker limits and MFA before public use. |
| R3 high · API author | Direct citizen and admin access denial and extra role fields tested. Browser return paths restricted by role. | Full cross-account resource matrix and admin MFA remain gated. |
| R6 high · database maintainer | 0002 and restricted grant checks in scripts/test_postgres.py. Missing SELECT grant fixed. scripts/dev_db.py check verified login after restart and port rediscovery. | Local owner used for migrations. Protect plaintext user-profile configuration. Review production grants, backup, restore and readiness under load. |
| R7 critical · maintainers | npm audit returned zero findings. Selected working-tree key and token patterns checked without printing values. | No Gitleaks history scan or complete transitive Python assessment. CI and branch settings still unverified. |
| R11 moderate · dependency maintainer | [Pillow ImageMath advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) returned for Pillow 13.0.0 among 12 direct backend pins. No ImageMath references found in project Python. Upload processing allowlists JPEG and PNG. | No patched release listed at review. Avoid affected operations, track upstream, update both requirement snapshots when available and retest upload and image workflows. Keep open for review. |

M6B verification on feature/secure-browser-auth before commit — 85 tests passed locally and against disposable PostgreSQL 17.12, including runtime restrictions and migration round trip. Five frontend unit tests, type check, lint, production build and both Chrome suites passed. Seven widths in two themes covered five account pages. Earlier navigation timeouts prompted explicit route waits and a 15-second browser test timeout. One registration returned 503 during concurrent checks. Readiness later returned 200 and a fresh full browser run passed. Cause unconfirmed. Investigate reliability before launch. R6 remains open. Physical devices, assistive technology, password-manager autofill and production HTTPS remain unverified.

## M6C–E · Local verification, 2027-01-01

Working tree after 6B. Local tests passed. Public launch remains blocked. Assign independent reviewers before release.

| Risk and owner | Evidence and resolution | Remaining limits |
|---|---|---|
| R2 high · identity | 30-minute idle and four-hour absolute session limits, MFA role proof, incorrect or missing factor denial and replay checks. A local hash filter built from 19,640 Django validator entries supplements the strength rules. | Common-password screening is not comprehensive breached-password coverage. Windows-profile plaintext seeds, secure recovery and rotation, managed keys, real delivery and multi-instance throttling remain open. |
| R3 high · API | Citizen-only evidence writes and scoped reads tested with separate accounts. Admin fixture login, staff actions, status changes and citizen denial exercised. | Platform-wide admin scope requires jurisdiction policy before expansion. |
| R4/R5 high · privacy | Atomic photo intake, malformed photo rollback, two-account denial, linked records, manual GPS fallback and cache isolation exercised. Dashboard totals use actual records. Fixed cells require five distinct accounts. | Visible identifying details, retention, deletion, aggregate differencing, malware review, cross-route quotas and shared-device files still need review. |
| R6 high · database | Added class and SQLSTATE-only diagnostics, six-second connection budget and five-second pool wait. Isolated SQLSTATE 42501 during account creation and unlink. Made the new factor counter server-initialized and used DELETE RETURNING for unlink without granting UPDATE. Both retested successfully under runtime grants. | Earlier M6B error cannot be attributed retrospectively. Repeat under load, rehearse restore and review production roles. |
| R7 critical · maintainers | npm audit returned zero reported findings. Queried PyPI advisory metadata for 32 installed backend and dependency versions. Selected secret-pattern checks on current text and reachable text history returned no matches. | Limited patterns and extensions, no comprehensive Gitleaks or CI verification. Analysis and training environments outside scan. |
| R11 moderate · dependencies | Pillow 13.0.0 still reports [GHSA-rr9w-vmjp-9cg9](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9). The JPEG/PNG pipeline does not call ImageMath. | Track the upstream fix and repeat image checks. No closure claimed. |

Evidence from scripts/test_windows.py and scripts/test_postgres.py with CIVIC_BROWSER enabled — 88 passes each, PostgreSQL 17.12, rollback/reapply and least-privilege checks passed. Frontend unit tests 5 passed. Chrome 159 public suite passed 8 sizes. PWA report checks passed at 8 widths, 3 languages, 2 appearances. Offline cache contained only offline.html. Dashboard overflow checks passed at 7 widths. No physical device, Safari, screen-reader, real camera, real GPS, municipal delivery or live deployment verification.

## PR 2 re-review evidence

Browser writes use the citizen submission route. The separate M5 fixture keeps its compatibility writes. Synthetic tests cover citizen and admin restrictions, quota boundaries, rate limits, unchanged retries and added, removed or replaced evidence on submissions and follow-ups. Windows SQLite and disposable PostgreSQL 17.12 each passed 92 tests. Restricted grants, migration reversal and reapplication, and authenticated Chrome flows passed. No schema change was needed. Browser preview capture requires CIVIC_PREVIEWS to be explicitly enabled.

Keep the release hold. The direct backend audit still flags Pillow 13.0.0 (CVE-2026-137940). Rate budgets are per process. Re-encoding changes can cause a conservative retry conflict. A fresh human decision is required on the updated revision.

### ML readiness branch verification

The administrator confirmation endpoint now rechecks duplicate eligibility. Recurring area summaries exclude duplicate sources and require five reporters per qualifying month across at least two months. Repeated queries and local knowledge still require disclosure review. Suggestions remain disabled by default. An enabled request sends the selected draft inputs to the backend before submission. Validate any future adapter and its data handling separately.

Disposable PostgreSQL passed 117 tests, migration reversal and restore checks for revision and account count. Four loopback clients completed 24 reads and 12 writes without retries (49.4 ms p95). This did not reproduce the intermittent 503 or establish production capacity. Chrome simulations covered offline cache isolation and authentication. Synthetic account erasure does not cover production backups. Local Trivy scans of the rebuilt API and web images found no high or critical matches with the cached database. The separate Pillow advisory still blocks release.
