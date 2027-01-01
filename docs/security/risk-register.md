# Security risk register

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
