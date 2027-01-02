# Threat model

Scheduled recovery executes reviewed local runner copies with user-level permissions. No automatic checkout or elevation. The installer verifies the scanner binary and the runner checks its local manifest. Compromised owner credentials, malicious changes to the interpreter, tampered package metadata and a missed login remain threats. Recheck encryption and ACLs regularly. Keep model candidates outside Git. Hash checks detect corruption without certifying a model. Capped rate windows reduce memory growth but saturation can deny new clients. No shared production limiter has been provisioned.

Two-phone annotation adds a boundary between the trusted laptop and two private devices. A stale code, alias mix-up or another client could invalidate labels. Require per-phone IP checks, HTTPS, separate random codes and server-side queue selection for paired LAN use. Never trust client reviewer fields. An exclusive ownership check inside the write transaction prevents cross-reviewer saves. Shared devices, compromised Wi-Fi, stale DHCP addresses, shoulder surfing and an improperly installed trust anchor remain risks.

The review journal crosses a storage boundary during backup. Operators must verify the destination is encrypted, offline and access controlled. Explicit confirmation and path exclusions cannot detect every synchronization client. The tool refuses overwrites, compares the restored event rows in memory and prints counts only. Keep failed copies isolated and treat them as unverified.

Image processing boundary (2 January 2027). Both Python environments pin Pillow 13.1.0. No direct ImageMath use found. The direct backend audit reported no matches and 86 Windows tests passed on the correction branch. Confirm CVE-2026-137940 remediation against upstream before release. A clean audit alone cannot establish that the underlying issue was fixed.

Scope includes anonymous visitors, citizens, administrators, contributors, compromised accounts and malicious files or dependencies. Protect identity, private reports, location, photos, review decisions, credentials, service availability and model integrity. Assume hostile clients and unreliable networks.

## Data flow and trust boundaries

Today the public Stage 6A browser holds local drafts. It has no submission connection. M5 is a separate development API. In future the same-origin HTTPS entry point will route public assets and API requests separately. Only the API may access private PostgreSQL and photo storage. Only reviewed releases may reach inference. The annotation server and training data stay isolated from public routing, CI and citizen uploads.

| Boundary and abuse case | Required proof before enabling the flow | Risk |
|---|---|---|
| File chooser to browser. A large image exhausts memory or a draft survives navigation. | Reject oversized and malformed files, release URLs and inspect network, storage and history on real devices. | R1 |
| Browser to session. An attacker reuses a fixed session or forges a write. | Old tokens fail after rotation, expired sessions fail and missing CSRF proof denies writes. | R2 |
| Citizen to API. A changed identifier reveals another person's history or assigns admin rights. | Two synthetic users cannot cross-read or write, including nested objects and lists. | R3 |
| Multipart input to decoder and storage. A file consumes resources or reveals GPS. | Bound decode, verify sanitized output, deny public retrieval and test quota failure. | R4 |
| Private records to maps, caches or logs. A small group identifies a resident. | Inspect redacted logs, offline state after logout and sparse map output. | R5 |
| Runtime to database. Excess permissions allow schema or audit changes. | Denied operations under runtime credentials and isolated restore drill. | R6 |
| Contributor to build. A dependency or credential leak compromises a release. | Review pins, redacted history scans, artifact provenance and CI permissions. | R7 |
| Internet to hosting. Misrouting exposes review, admin or development services. | Review routes, TLS, headers and private networks on approved staging. | R8 |
| Training to inference. Poisoned inputs or a replaced model mislead citizens. | Reject unexpected artifacts and verify manual fallback. | R9 |
| Untrusted requests to API. Floods, injected input or outbound fetches exhaust or expose services. | Verify validation, bounded concurrency, safe errors, egress restrictions and timeouts. | R10 |

Revisit after new data classes, permission changes, external integrations, incidents or architecture changes. Record newly discovered abuse cases and assign a risk owner before merge.

## M6B local boundary

The browser now reaches FastAPI through the Vite authentication proxy. A hostile origin must fail the explicit origin and custom header checks. Session cookies are host scoped and shared across ports, so trust only local processes and never expose the host. PostgreSQL stores challenges as digests. The development mailbox and configuration under the local Windows profile are sensitive. A person with profile access could recover a synthetic account or access development storage. Use no real data. Restrict admin creation to the owner CLI. Test code replay, purpose mismatch, stale cookies, cross-role access and unauthorized registration on each identity change. The reviewer is never an API upstream.

## M6C–E changes

- Treat every local draft and camera selection as private. Review submitted test images for faces and plates before submitting. Cross-owner access to records, histories, follow-ups and original and subsequent photos must fail. Never cache API content or queue offline writes.
- Staff have platform-wide access in this local single-city demo. Require a fresh TOTP at sign-in, recorded second-factor proof on admin sessions and a replay guard. A compromised Windows profile can expose the local seed, mailbox and database settings. No production trust is implied.
- The threat boundary expands to clipboard, downloaded files, official sites and grid exports. Require user actions. Use noreferrer links, rasterized PDF output, fixed CSV fields, aggregate suppression and recorded export events. Repeat cell releases can leak changes. Review privacy budgets and jurisdiction restrictions before production.
- Human linking must leave the underlying observations and ownership intact. No AI, reviewer database or external map provider consumes report data.
