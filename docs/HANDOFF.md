# CivicSense AI | Independent operation

Latest update. Local and remote main include #4 and #2 at 59bb807. Continue on feature/ml-readiness for #3. Daily backup and security jobs have run successfully under the owner account. See BACKUP_AND_RECOVERY.md for verification and reinstall instructions. Use python -m ml.preflight in the project environment to check data and training dependencies without fitting. Historical counts below describe earlier snapshots.

Current instructions supersede older checkpoints below. Read [paired review](vision/mobile.md), [private backups](BACKUP_AND_RECOVERY.md), [security verification](security/review-checkpoint.md) and [continuation prompt](NEXT_SESSION_PROMPT.md). A protected local rehearsal verified all 35 existing events for 33 distinct images, 10 PostgreSQL tables at revision 0004, source restoration and both guides. Independent encrypted storage and physical phone tests remain outstanding.
## 2 January 2027 • development snapshot
Use feature/ml-readiness for the complete prototype. Preserve work with git status -sb and git branch -avv before switching. No paid assistant is required. The owner decides merges and deployments separately.

## Clean Windows setup
Install Git, Python 3.12, Node with npm, Chrome and Docker Desktop with Linux containers. Run PowerShell in a new local folder outside cloud synchronization. Use a separate folder for the restore drill.

```powershell
git clone -b feature/ml-readiness https://github.com/ananya331/CivicSense-AI.git
Set-Location CivicSense-AI
py -3.12 -m venv .venv
$p = ".\.venv\Scripts\python.exe"
& $p -m pip install -r requirements-analysis.txt -r requirements-backend.txt -r requirements-dev.txt
& $p -m pip check
npm.cmd ci --prefix frontend
& $p scripts/test_windows.py
& $p scripts/test_postgres.py
& $p scripts/password_filter.py
& $p scripts/dev_db.py
```
The database helper starts the local development database and API. Keep the terminal open. In a second terminal at the repository root use the following commands.

```powershell
Set-Location frontend
npm.cmd test
npm.cmd run lint
npm.cmd run build
npm.cmd run preview -- --port 4317
```
Browse http://127.0.0.1:4317 and follow docs/authentication.md for synthetic accounts. Use Ctrl+C to stop each foreground process. Stop the container with docker stop civic-dev-6b. Never delete its volume to solve a login failure. For browser regression tests stop both servers, set $env:CIVIC_BROWSER='1' and $env:CIVIC_PUBLIC_QA='1' and rerun scripts/test_postgres.py. Use an isolated test cluster. If 503 recurs check readiness, container state and connection limits, record UTC and request class without cookies or request bodies.

## Annotation and experiments
Restore the private files before starting a reviewer. Use the assigned reviewer ID only. See docs/vision/mobile.md and docs/vision/experiment.md. In PowerShell set $p as above.

```powershell
$reviewer = Read-Host "Existing reviewer ID"
& $p -m ml.review_web --reviewer $reviewer
# After stopping the web tool
& $p -m ml.readiness
# Only after approval of this exact snapshot and environment
& $p -m ml.vision_experiment majority --approved-digest $approvedDigest
& $p -m ml.vision_experiment cnn --approved-digest $approvedDigest
& $p -m ml.vision_experiment mobilenet --approved-digest $approvedDigest --weights $weights --weights-sha $hash
& $p -m ml.text_experiment --approved-sha256 $textDigest
```
The last four commands are gated templates. Supply separately verified hashes and local weights only in a prepared experiment environment. Fit no model now. The text corpus requires its own approval. Never use citizen uploads or inspect sealed images. Calibration and monitoring require new evidence. No model scores exist.

## Source recovery
Source-only snapshots live under %LOCALAPPDATA%\CivicSense-AI\source-backups. Choose a new directory each time. Verify hashes against a trusted offline record. A bundle contains Git objects and refs, excluding uncommitted work, local settings and databases. Review untracked files separately. Never add private material to Git.

```powershell
$d = Join-Path $env:LOCALAPPDATA ("CivicSense-AI\source-backups\"+(Get-Date -Format yyyyMMdd-HHmmss))
New-Item -ItemType Directory -Path $d
git status --short
git bundle create "$d\source.bundle" --all
git bundle verify "$d\source.bundle"
Get-FileHash "$d\source.bundle"
git clone -b feature/ml-readiness "$d\source.bundle" "$d\restore"
git -C "$d\restore" fsck --full
git -C "$d\restore" branch -a
```
On another machine copy the bundle and use the clone line with the new $d. Compare git rev-parse HEAD in both trees. Restore other branch tips from git bundle list-heads as needed. The clone's origin points to the bundle. Only reconnect to GitHub after checking ownership. Rebuild dependencies in the clone. A second directory on one laptop cannot survive disk failure.

## Private recovery checklist
The root is %LOCALAPPDATA%\CivicSense-AI. Preserve data including raw, processed, notebooks' external inputs, manifests and split files. The journal is data\india\vision\rdd2022-v1-india-600\human-review\reviews.sqlite3. Keep database-6b.json, mailbox material, credentials and recovery keys out of the repository. No approved production model exists. Locate any future experiment stores and weights from their actual configured paths at backup time.

Use only an authorized encrypted destination outside synchronization. Stop review writers, record aggregate readiness and stop API writes. Exclude SQLite databases and sidecars from ordinary file copying. Use the journal backup helper below. With a trusted local PostgreSQL client use the correct instance and a separate empty recovery server. Supply credentials through a local prompt. Never run restore against the active database.

```powershell
& $p scripts/backup_reviews.py $encryptedDirectory
pg_dump -h 127.0.0.1 -p $sourcePort -U $owner -Fc -f "$encryptedDirectory\civic.dump" civic_dev
pg_restore --list "$encryptedDirectory\civic.dump"
createdb -h 127.0.0.1 -p $isolatedPort -U $restoreOwner civic_rehearsal
pg_restore --exit-on-error --no-owner --no-acl -h 127.0.0.1 -p $isolatedPort -U $restoreOwner -d civic_rehearsal "$encryptedDirectory\civic.dump"
```
Check each exit code before continuing. Restore roles and grants separately from reviewed provisioning. Compare revision, counts by table, relationships, evidence accessibility and denial cases. Copy private files only as authorized, preserving sealed partitions under the custodian's control. Compare manifest checksums, journal integrity and counts in a separate encrypted recovery tree. Never launch dev_db.py against restored private data. Keep recovery keys separately. Record dates, hashes and results privately. Repeat after reviews and at final handover.

## Packaging and release
```powershell
docker build -f deploy/api.Dockerfile -t civic-api:review .
docker build -f deploy/web.Dockerfile -t civic-web:review .
git switch -c fix/short-description
git diff --check
git add -- path/to/reviewed-file
git diff --cached --check
git commit -m "Describe the tested fix"
git push -u origin HEAD
gh pr create --base main
gh pr checks 3
```
Use CONTRIBUTING.md identity and review checks before writes. No production target or deploy command is approved. Follow docs/security/deployment-checklist.md, docs/security/incident-response.md and deploy documentation. Rehearse compatible migrations against a restored copy, use immutable images, validate readiness and roll back to the last compatible images. Never blindly downgrade a populated schema.

## Continuation brief
Read AGENTS.md, PROJECT_SPEC.md, ROADMAP.md, CONTRIBUTING.md, SECURITY.md, docs/security/README.md, docs/architecture.md and this handoff. Verify Git identities, PR heads, checks and dirty files. Reconcile #4 with #2 and #3 before owner-approved merges. Check live aggregate readiness only. Review the risk register, rehearse encrypted recovery and regenerate the study guides. Keep inference disabled until approved independent evaluation. Preserve private data and obtain fresh human review. Do not deploy without explicit approval.
