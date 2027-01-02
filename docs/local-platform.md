# Citizen reporting, platform review and mobile use

**Current changes.** Cover faces and plates in the local photo editor before uploading. Select every affected square, apply the cover and inspect the result. Removing the photo discards the selection. The tool does not detect identities automatically. Use Print or save text PDF for the browser text view and turn off headers and footers. Download PDF retains the raster option. See the [walkthrough](review-guide.md) and [integrated test instructions](../deploy/README.md).

Local testing only. Keep synthetic accounts, notes and photos free of identifying details. No municipal integration, automatic email, public release or model inference. The annotation application remains separate.

## Run on Windows

Start Docker Desktop. From the repository root in PowerShell use the existing Python 3.12 environment. For a fresh checkout install the requirements listed in README and run npm.cmd ci in frontend first.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-backend.txt
.\.venv\Scripts\python.exe scripts/password_filter.py
.\.venv\Scripts\python.exe scripts/dev_db.py
```

The optional filter setup downloads the pinned [Django validator data](https://github.com/django/django/blob/5.2.8/django/contrib/auth/common-passwords.txt.gz) ([licence](https://github.com/django/django/blob/5.2.8/LICENSE)). It checks the archive digest and stores only normalized denylist hashes outside the repo. No password leaves the device. Without this file the citizen forms retain their basic strength checks. This list is limited and cannot detect every breached password.

In another terminal use the built preview for installation and service-worker checks.

```powershell
Set-Location frontend
npm.cmd run build
npm.cmd run preview -- --port 4317
```

Open http://127.0.0.1:4317/ or use npm.cmd run dev at http://127.0.0.1:5173/ for editing. Only the built app registers the worker. Follow the [development mailbox steps](authentication.md) with a new synthetic @example.org address. Login before drafting. Sign out when finished. Stop both servers with Ctrl+C and run docker stop civic-dev-6b to release memory without deleting the volume.

## Citizen journey

1. Open Report an Issue. Enter an issue, description and address. PIN, ward, GPS and a still JPEG or PNG are optional. Denied permissions leave manual entry available. Native device controls determine whether camera capture is offered.
2. Submit online. Check My reports before resubmitting after interruption. A random UUID is generated per draft and displayed with CS- as the reference. Repeating a request with the same key cannot create a second row. A newly started draft has a new key. Retries do not replace an accepted photo.
3. Review the platform timeline and private evidence. Use the editable complaint draft to copy text or download a PDF. The browser renders the document locally. Text is rasterized for script shaping and is not selectable in the PDF. Use the text draft for accessible editing. Review and redact all details before copying or sharing. Device downloads and clipboard data can outlive logout.
4. KMC publishes a [complaint procedure](https://www.kmcgov.in/KMCPortal/jsp/ComplaintProcedure.jsp) and [grievance search](https://www.kmcgov.in/KMCPortal/jsp/ComplaintSearch.jsp). Checked 2027-01-01. Recheck links before release. No official transaction was tested. Submit through the appropriate authority yourself. Record a reference as part of a dated follow-up. References are user-entered and unverified.
5. Compare original and follow-up photos. Citizen observations, platform status and authority actions remain independent. Images alone cannot establish a repair.

## Administrator exercise

Run the following locally in a separate terminal outside screen sharing.

```powershell
.\.venv\Scripts\python.exe scripts/dev_db.py admin
```

Choose a new synthetic administrator or enroll an existing administrator. Enter the shown seed privately into a time-based authenticator and confirm the current code. Protect the seed and terminal history. The owner CLI refuses to replace enrolled keys. Keep clocks synchronized. Expand Administrator login on the Login page. Use a fresh six-digit code. Previous sessions created without a second factor cannot grant admin access. No public admin signup or automated admin recovery exists.

Open /admin. Search by report reference, description or locality. Filter category, ward and status. Review submissions, supply rejection reasons and inspect audit entries. The duplicate shortlist uses the same city, municipality and category and matching ward or locality within 30 days. Compare both records and give a reason before linking. Undo removes the link and preserves the audit trail. There is no automatic merge or deletion.

The dashboard reports submission counts and confirmed links. Unreviewed reports may still be duplicates. Monthly category counts below five are hidden in both trends and CSV. The north-up Kolkata grid uses fixed 0.05-degree cells within the labelled extent. A cell needs five distinct reporters. The table alternative uses cell bounds. Missing GPS and out-of-range points do not contribute. This is a report-density grid, not a ward map or a measure of repair need.

## Phone and offline use

Select English, Hindi or Bengali in navigation. Report content stays in its original language. Some technical messages, exports, metadata and secondary copy retain English. Installed fonts affect rendering. Use the browser installation menu when offered on Android or desktop. On iPhone use Safari Share → Add to Home Screen on an authorized HTTPS origin. A phone cannot access the laptop's loopback URL. Do not expose the laptop or reviewer.

Only offline.html enters Cache Storage. The worker never queues uploads. Auth, private APIs and images remain network-only. Offline navigation provides reconnection guidance. Already rendered data can remain on screen during an outage. Reconnect and log out before leaving a shared device. A waiting worker activates after existing tabs close.

## Verification

With the backend running and the preview port free, from frontend run npm.cmd test, npm.cmd run lint, npm.cmd run build, node tests/browser.mjs and node tests/pwa.mjs. Stop the backend before the combined Docker run. From the root use:

```powershell
.\.venv\Scripts\python.exe scripts/test_windows.py
$env:CIVIC_BROWSER = "1"
try { .\.venv\Scripts\python.exe scripts/test_postgres.py }
finally { Remove-Item Env:CIVIC_BROWSER }
```

The combined suite needs free loopback ports 8000 and 4317. It creates a disposable PostgreSQL cluster, synthetic users and a temporary MFA seed. Fixture screenshots are overwritten. [Citizen](preview/citizen-fixture-390.png) · [Administrator](preview/admin-fixture-1440.png) · [Bengali report](preview/report-bn-390.png). No genuine incident counts are shown.

Learning exercise — submit two synthetic observations, link and unlink them as an administrator, then compare counts and histories. Explain why a retry key prevents one kind of duplication while human review handles a different problem.
