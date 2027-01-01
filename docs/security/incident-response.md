# Incident response and maintenance

Both contributors use individual MFA-protected accounts. Before launch assign a primary responder and backup, record private contacts, confirm provider escalation paths and test handover. One leads containment and the other records events, checks decisions and coordinates communication. Swap roles if an account is suspect.

## When an alert arrives

1. Acknowledge privately. Record UTC time, affected service and revision, reporter channel, suspected exposure and severity. Restrict evidence access. Preserve minimal redacted logs and integrity information. Keep identifiers and raw evidence out of Git and public tickets.
2. Pause releases. Isolate the affected route, account, artifact or environment. For exposed photos stop retrieval and sharing, invalidate affected caches and review access records. For account compromise revoke sessions and review privilege changes.
3. For a secret in any Git revision notify the owner and revoke and rotate immediately at the issuer. Update protected consumers, invalidate derived access and check usage since first exposure. Deleting a file is insufficient. Coordinate any history remediation separately with explicit authorization.
4. Determine affected users, data types, timeframe and impact. Escalate suspected personal data exposure immediately for qualified review of applicable reporting deadlines and notices. Record decisions, recipients and timestamps privately. Communicate verified facts through authorized channels.
5. Fix the cause and add a regression test. Roll back to a verified compatible artifact when needed. Check migration compatibility first. Never blindly reverse data changes. If integrity is uncertain restore into isolation, verify schema, record counts, access policies and deletion records before switching over.
6. Re-run affected gates, verify the fix independently and obtain approval before reopening. Monitor recurrence. Record a redacted timeline, contributing causes, corrective owners and due dates in the [register](risk-register.md).

## Operating routine

| Cadence | Primary and reviewer duties |
|---|---|
| Every change | Review permissions, dependency diffs, regression tests, threat changes and release rollback path. |
| Continuous alerts and daily review | Check availability, latency, failures, authentication spikes, upload abuse, quota pressure and backup jobs without logging private payloads. Escalate serious alerts immediately. |
| Weekly | Triage dependency and security alerts, test compatible patches and retest findings. Block affected releases until serious risks are resolved. |
| Monthly and on personnel changes | Review access, revoke unnecessary grants, check secret expiry and rotate on schedule or suspected exposure. Verify deletion jobs and retained logs. |
| Before launch, quarterly and after infrastructure changes | Restore encrypted backups into isolation, measure data loss and recovery time against agreed targets, rehearse rollback and incident handover. Record gaps and securely dispose of drill copies. |

Agree backup frequency, retention, maximum tolerable data loss and downtime before provisioning. Keep backup keys separate from backup data. Verify restored photos remain private. These procedures require operational evidence before release.
