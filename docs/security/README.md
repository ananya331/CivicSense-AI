# Security and privacy engineering standard

These are mandatory acceptance criteria. Implementation status lives in the [risk register](risk-register.md). For each change the author updates the [threat model](threat-model.md), adds positive and negative tests and records residual risk. The other contributor checks evidence before merge. Follow the [release checklist](deployment-checklist.md) and [operations guide](incident-response.md).

Use [NIST SSDF](https://csrc.nist.gov/projects/ssdf) throughout development. Use the [OWASP Top 10](https://owasp.org/www-project-top-ten/) and [API Top 10](https://owasp.org/API-Security/) to identify threats, the [Cheat Sheets](https://cheatsheetseries.owasp.org/) for implementation and [ASVS](https://asvs.owasp.org/) Level 2 as a verification target where applicable. Record version, requirement IDs, applicability rationale, evidence and reviewer for each relevant control. No certification or legal compliance is asserted.

## Identity and access · M6B–D

- Hash passwords with Argon2id and unique salts. Benchmark cost under load. Require long passwords, allow passphrases and password managers, block common and breached choices and reject silent truncation. Never log secrets.
- Before public registration verify email ownership and secure recovery with expiring, single-use, purpose-bound tokens. Revoke sessions on reset. Use generic responses and comparable timing. Rate-limit registration, sign-in, verification and recovery by account and source with progressive delays and abuse alerts.
- Prefer same-origin opaque random sessions using a cryptographic generator. Store only token digests server-side. Rotate on login and privilege change to prevent fixation. Enforce idle and absolute expiry and server revocation on logout. Use host-only HttpOnly, Secure, SameSite cookies in production. Verify CSRF tokens and permitted origins on unsafe cookie-authenticated requests. Never put credentials in localStorage or URLs.
- Protect client routes for usability. Enforce roles, ownership and administrator scope on the server for every object, list, export, history, photo and mutation. Deny by default. Never bind role or owner from citizen input. Require MFA for production administrators, including protected recovery and audited privilege changes.

## API and persistence · M5 onward

Reject unexpected fields with strict Pydantic schemas. Bound strings, pagination, body and multipart bytes before expensive processing. Set request, database and outbound deadlines, concurrency limits and route-specific rate limits. Restrict production CORS to approved origins or leave disabled for same-origin access. Return explicit response schemas and centralized generic errors with opaque correlation IDs. Keep traces, connection strings and sensitive payloads out of responses and logs.

Bind SQL parameters and allowlist sort fields. Use transactions for related state, history and audit changes. Protect audit records against alteration and restrict readers. Never concatenate shell commands, deserialize untrusted objects, fetch arbitrary user URLs or derive paths from supplied names. Restrict egress and internal service access.

Separate development, test, staging and production PostgreSQL databases and strong credentials. Keep migration ownership separate from restricted runtime access. Test denied DDL and audit mutation. Use private connectivity, verified TLS across networks, managed secrets and automatic encrypted backups with tested restoration. Never expose PostgreSQL publicly.

## Photographs and privacy · M6A–E

Follow the [upload guidance](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html). Browser checks improve feedback. Repeat controls independently on the server.

1. Require user action and permission for camera or location. Offer manual entry and reporting without photos. Keep drafts transient. No silent uploads.
2. Limit bytes while reading, then verify type and signature. Allow only JPEG and PNG within 4 MiB and 8 million pixels. Reject mismatches, unsupported or animated content, SVG, HTML, scripts and executables. Bound decode time and memory, reject decompression bombs and corrupt input, fail closed.
3. Re-encode decoded pixels without EXIF, GPS or other source metadata. Discard originals and failed temporary files. Never execute uploads. Use random internal IDs and private storage outside the public web root. Enforce owner or scoped admin retrieval, fixed response types, no sniffing, no shared caching, upload throttles and storage quotas.
4. Assess malware scanning and visible identity review before launch. Metadata stripping leaves faces, plates and signs visible. Keep photos private and require redaction review before any secondary use.
5. Minimize email, narrative, address and coordinates. Explain purpose, access, retention, withdrawal and consent before collection. Record consent scope. Never publish exact citizen locations, private images or account details. Use coarse aggregates and suppress small groups.
6. Before collection approve a retention schedule per data class including logs and backups. Specify purpose, owner, expiry, exceptions and purge evidence. Verify requester identity for deletion, revoke access, remove dependent files and anonymize or delete linked complaints. Reapply deletions after restore. Test expiry and redaction.

## Browser and PWA · all interface work

Render user input as text. Avoid raw HTML and unnecessary third-party scripts. Use a restrictive Content Security Policy with explicit sources, object-src and frame-ancestors set to 'none', and blob images only where needed. Enforce nosniff, no-referrer, frame denial and a Permissions Policy limiting camera and location to approved flows. Verify HTTPS before HSTS. Return safe errors. Use no-store on private responses. Allowlist only public versioned shell assets and offline help for service workers. Exclude authentication, API data, maps, reports and photos. Test logout, back navigation, offline transitions and cache upgrades.

## Repository and verification

Use separate contributor accounts with MFA, reviewed pull requests, protected main where supported, required checks and no force pushes. Preserve independent branding, licences and attribution. Enable secret scanning, dependency alerts and Dependabot where available. Review lockfiles and pinned snapshots. Pin CI actions by reviewed commit, grant minimum permissions and isolate untrusted contributions from secrets.

Never commit secret environment files, keys, tokens, passwords, dumps, private datasets, review databases or citizen photos. Review staged files and history. Follow [incident response](incident-response.md) for exposure.

| Check | Planned use and limits |
|---|---|
| Bandit and Semgrep | Review Python hazards and targeted application rules on relevant pull requests. Run larger rule sets in CI. |
| pip-audit and npm audit | Check pinned dependencies and lockfiles on changes and scheduled CI. Review advisory impact before upgrading. |
| Gitleaks | Scan staged changes and full history with redacted output before release. |
| Trivy | Scan release images and dependency inventory in CI when packaging exists. |
| OWASP ZAP | Only authorized isolated local or staging targets with synthetic data, agreed scope, rate limits and stop conditions. Exclude external services and the reviewer. |

Select maintained compatible versions at integration, pin and review updates. Record tool, version, scope, date, severity, affected component, fix and retest. Investigate failures without disabling checks or forcing breaking upgrades. Tools are planned here, not installed by this policy.

## ML and inference · M4 and M7–12

Validate dataset rights, provenance, hashes, label quality, poisoning risks and split leakage. No automatic training on citizen uploads. Require separate reviewed consent, privacy review and dataset validation. Restrict artifact access, verify trusted origin and digest before safe non-executable loading, reject arbitrary pickle and remote code. Limit input, inference resources and output disclosure. Treat future prompt content as untrusted data with no authority over tools or secrets. Evaluate confidence and errors by supported scope. Keep manual reporting available during failure and roll back suspect models.
