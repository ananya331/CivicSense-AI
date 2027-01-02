# Local privacy operations

**Development only.** Synthetic accounts and evidence only. The browser does not hold database owner privileges. Do not execute these commands against an annotation journal, a personal dataset or any shared environment.

## Verified citizen erasure

The local maintainer handles requests in person. Check the request scope and identity, review any preservation requirement and stop the development API to avoid concurrent writes. Use a separate, private, interactive operator shell with the existing development owner configuration for the loopback civic_dev database. Never paste a database URL into shell history, screenshots or issues. Keep production credentials out of this environment.

Run `python -m backend.erasure` only for an approved local synthetic deletion. The citizen enters their own example.org address and password privately. The transaction locks the citizen and their complaints. It removes sessions, challenge records, related review links, original and follow-up photos, status notes, observations and complaints. Audit rows retain action types and timestamps with erased identifiers detached. Other reporters' reports remain. The command displays a count. Entering ERASE commits permanently. Any other response rolls back. The command cannot erase administrators. After commit it removes the two local mailbox files if present. If mailbox cleanup fails, confirm the database state before separately handling the mailbox.

The command does not retract text copied into someone else's independent report, printed copies, browser history, external messages, backups or downloaded PDFs. Audit timing may remain indirectly identifiable. Record a restricted operator receipt for the request without copying personal content. Verify denial of old sessions and check restoration procedures before resuming service. The synthetic tests cover rollback, authorization failure and dependent rows. No existing account was used for these tests.

## Retention and release gates

- Development maintainer · remove temporary test instances after the run. Review synthetic demo account retention at the end of each demonstration. Do not purge existing data without a valid request.
- Session and code access · 30 minutes idle, four hours absolute and 15 minutes for challenges. Expiry is distinct from deletion. The development mailbox is local and must be reviewed separately.
- Privacy owner · approve separate expiry and appeal periods for accounts, complaint narratives, photos, audit evidence and backups before any real intake. Define exceptions and recovery verification. No automatic production purge schedule is approved.
- Recovery owner · restrict encrypted backup access, retain keys separately and reapply erasures before making restored data available. The disposable restore check does not establish encryption, ciphertext recovery or deletion reconciliation.
- Operations · monitor aggregate availability, pool waits and authenticated write failures. Do not log descriptions, raw URLs, coordinates, credentials, image data or predictions linked to an individual. The optional adviser emits only outcome labels. Never enable third-party inference without separate authorization.
- Legal review · compare the [official Indian commencement notification](https://www.meity.gov.in/static/uploads/2025/11/c56ceae6c383460ca69577428d36828b.pdf) with current rules on the proposed start date. Have qualified counsel validate notices in each language, children’s data, consent withdrawal, processor agreements and breach response. A local demonstration cannot establish compliance.
