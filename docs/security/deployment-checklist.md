# Deployment decision record

**Blocked.** Copy for each candidate. Record revision, environment, date, owner, reviewer, evidence links and outstanding risks. Unchecked or failed gates prevent launch. Document reviewed exclusions only for genuinely absent optional features. Never waive critical or high findings or owner approval.

## Hosting decision before provisioning

Compare at least two reputable options for each layer. Include a single managed app serving React and FastAPI versus separate static delivery and managed API behind a same-origin gateway. Compare managed PostgreSQL, private object storage versus restricted database photos, optional isolated inference, DNS and HTTPS, secret management, monitoring and backup services. Keep the laptop, annotation server and development database entirely private.

For each candidate record dated provider pricing links, region, residency, monthly currency and taxes, traffic and storage assumptions, compute, egress, restore costs, log retention, free quotas, sleep, expiry, support, private networking and failure modes. Calculate typical and peak totals. Reject options missing essential controls. No purchase without approval.

## Required evidence

- [ ] Approved functionality complete. Unit, integration, frontend-to-backend and real-device journeys pass including denied permissions and manual fallback.
- [ ] Authentication, expiry, revocation, CSRF, ownership and role tests pass. Verify recovery and email before public registration. Verify protected admin access and MFA.
- [ ] Upload tests pass including malformed input, metadata, quotas, access, redaction and private retrieval. Review malware processing.
- [ ] Verify runtime and migration grants, audit restrictions, private database connectivity and separate environments.
- [ ] Review dependency scans, static analysis and build provenance. Secret scans pass. Verify branch controls, required checks, individual accounts and CI permissions.
- [ ] Complete authorized dynamic tests on isolated local or staging systems. Record scope, results, fixes and retests. Seek independent security review before unrestricted use.
- [ ] Resolve and retest every critical and high finding. Record lower-risk review and acceptance in the [register](risk-register.md).
- [ ] Verify production configuration against staging. Disable debug, restrict ingress, egress, origins and admin interfaces. Verify non-root containers where used, resource limits, managed secrets, generic errors and safe health endpoints.
- [ ] Verify certificate chain, renewal, HTTPS redirects, cookie flags, CSP, frame protection, nosniff, referrer and permissions policies. Enable and check HSTS only after HTTPS works.
- [ ] Review applicable Indian Digital Personal Data Protection Act, rules, commencement dates and other applicable obligations with qualified advice. Record sources and decisions on notices, consent, rights, children, processors, transfers, retention and breach handling. Verify deletion and redaction. No compliance claim.
- [ ] Verify sanitized logs, alert delivery, abuse detection, private reporting channel and incident contacts. Test automated backup restoration and rollback against agreed recovery targets.
- [ ] Verify the release candidate in isolated staging using synthetic data. Record reviewer sign-off and repeat affected checks after changes.
- [ ] Obtain explicit owner deployment approval for this revision and environment, with date and private decision reference.

After authorized release verify health, HTTPS, access denial and core journeys. Roll back on regressions. Record actual verification before announcing availability.
