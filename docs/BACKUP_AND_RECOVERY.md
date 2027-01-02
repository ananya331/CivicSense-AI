# Private backup and recovery
Current target is the restricted CivicSense-AI-Backups directory under the owner's local application data on C:. Its ACL allows the owner and SYSTEM. Before each run confirm BitLocker protection is on, synchronization excludes the folder and there is no directory redirection. Never share keys. This tool assumes a trusted checkout and local Docker Desktop. Recheck destinations after moving the project. Only use the locally installed guide environment described in study/README.md.

## Daily run
The Windows owner has two limited interactive tasks. CivicSense-AI-backup runs at 06:00 local and CivicSense-AI-security at 07:00. Keep the account signed in, Docker Desktop running and the laptop awake. Each job catches up when available and retries failures twice at 20-minute intervals. The 24-hour target depends on those prerequisites. No remote alert service is used.

The installer copies the reviewed scripts and verified Windows Gitleaks 8.30.1 executable to the protected daily folder. It verifies the scanner digest. Rerun it only after reviewing changes to the runner. Use the same repository location, Python 3.12, Git, Docker, Node and guide environment. Install pip-audit 2.10.1 and Bandit 1.9.4 in the separate local audit-venv. Check the ACL and encryption before installation. Never schedule a job from an untrusted checkout.

```powershell
$scanner = Read-Host "Path to verified gitleaks.exe"
.\scripts\install_daily.ps1 -Scanner $scanner
Get-ScheduledTask -TaskName 'CivicSense-AI-*' | Get-ScheduledTaskInfo
$reports = Join-Path $env:LOCALAPPDATA 'CivicSense-AI-Backups\daily'
Get-Content "$reports\backup.json","$reports\security.json"
```

Check each finish timestamp, state, task result 0 and VERIFIED.txt daily. Missing or stale reports require investigation even without a notification. A failed check attempts a local Windows message. Inspect Docker, disk space, scanner access and package registry connectivity before restarting the affected task with Start-ScheduledTask. The scheduled backup opens the PDFs without executing a newly restored build script. The manual drill also regenerates the guides. Tracking SQLite databases use the online backup API. A digest protects against accidental changes, not a malicious administrator.

The command creates a new timestamped directory. It captures Git refs, tracked and nonignored working files, project environment files, local database settings, password filter hashes, local data, the journal through SQLite backup, a PostgreSQL custom dump and both PDFs. A stopped development container starts briefly on loopback and returns to stopped. Schedule outside development writes. Annotation writes can continue after the journal snapshot. Never copy a live SQLite file directly. Virtual environments, caches, verification mailbox, TLS keys, Git credentials and installed packages are deliberately excluded. No trained weights are currently approved. Inventory future external training and tracking stores before the final backup.

## Verify and restore
The script compares the restored journal's entire event sequence, checks the Git bundle and fsck, restores PostgreSQL into an isolated temporary server with no networking and compares public table counts and Alembic revision. It checks copied file hashes, opens both PDFs and rebuilds them separately. A successful drill does not prove role, key or production recovery.

1. Pick a snapshot with VERIFIED.txt. Keep files untouched. Compare every entry in sha256.json with Get-FileHash under files. Reject changes or missing items. Preserve the manifest separately from the disk for tamper detection.
2. In a new private encrypted folder clone files/source.bundle and inspect files/status.txt. Recover the exact working copy from files/workspace separately, including ignored configuration. Never push that private tree. Rebuild dependencies per HANDOFF.md.
3. Restore files/local into a clean test Windows profile under its local CivicSense-AI directory. Inspect journal integrity and compare aggregate readiness. Keep sealed partitions closed. Verify local credentials and rotate where needed. Restore files/civic.dump only to an isolated empty database using the commands in HANDOFF.md. Reapply trusted runtime grants separately and test ownership denials.
4. Copy a verified snapshot to a separate owner-controlled encrypted external drive using a new folder. Verify all manifest entries again and disconnect it. This laptop's primary and backup directories can fail together.
5. Keep seven daily, four weekly and three monthly verified snapshots within agreed retention limits. Review old snapshots manually before removal. Preserve the last verified external copy, original data and requested final archive. No automatic deletion. Test a fresh restore monthly and after dependency or schema changes.
