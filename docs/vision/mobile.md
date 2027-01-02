# Private road review on a phone or computer

## Two people at once

Use one laptop process. Both phones must be on the same trusted Private network. Check Get-NetConnectionProfile and Get-NetIPAddress -InterfaceAlias Wi-Fi -AddressFamily IPv4 in PowerShell. Confirm the prefix, IP and both devices before each launch. Use a certificate trusted by both devices whose subject alternative name includes the laptop IP. Keep its key outside the repository and sync folders. Never bypass a certificate warning. Use only a narrowly scoped Private firewall exception if needed. Stop the session before changing networks.

```powershell
$wifi = Get-NetIPAddress -InterfaceAlias Wi-Fi -AddressFamily IPv4
if ((Get-NetConnectionProfile -InterfaceAlias Wi-Fi).NetworkCategory -ne 'Private') { throw 'Private Wi-Fi required' }
$first = Read-Host "Ananya phone IPv4"
$second = Read-Host "Ajay phone IPv4"
$cert = Read-Host "Trusted server certificate PEM path"
$key = Read-Host "Private server key PEM path"
.\.venv\Scripts\python.exe -m ml.review_web --reviewer ananya --partner ajay --lan $wifi.IPAddress --prefix $wifi.PrefixLength --phones $first $second --cert $cert --key $key
```

Use the exact HTTPS address printed locally. The first phone can use only the first code and the second phone only the second code. Keep the window private. Check the reviewer name above Pothole review before choosing a label. Codes accept mixed case, spaces and optional hyphens. Check the latest window, phone IP and alias if a code fails. After eight attempts wait one minute. Idle sessions expire after 30 minutes. Ctrl+C stops the application. Repeat the commands after stopping or when four hours have elapsed. New codes invalidate old codes.

For a verified shared gateway only, use the same source address twice and append --shared. Both logins are then protected by separate codes and separate browser sessions, with no address distinction. Never reuse a single browser profile for both. If devices have different addresses remove --shared. Do not manually give two devices the same IP.

To generate a short-lived local certificate after verifying the protected backup directory, run .\.venv\Scripts\python.exe -m scripts.review_tls $wifi.IPAddress from the root. Use server.pem and server.key locally. Transfer only CivicSense-Review.crt directly to the two managed phones and verify its SHA-256 against the laptop output. Installing a root certificate extends device trust. Remove this temporary root after review. Never install an unknown certificate or ignore warnings. Keep issuer.pem and server.key on the laptop. The issuer signing key is discarded. Regenerate and replace trust after expiry or an IP change. See [Android](https://support.google.com/pixelphone/answer/2844832?hl=en) and [iOS](https://support.apple.com/en-us/102390).

Confirmed reviews stay with the original reviewer. At startup the server alternates remaining train and validation items between queues. Pending assignments can change on restart. Sign out before stopping. Do not run another reviewer against this journal. After the first choice compare source boxes, confirm the decision and use **Save and continue**. Wait for **Review saved**. The server commits immediately. Never assume an unfinished choice was saved. Expand progress to see Team saved. Totals refresh on opening the next image or Resume. If unsure after a disconnect, check progress before repeating a decision.

Use the individual instructions below only for a separate single-reviewer session.

This tool is for the Indian RDD2022 development queue only. Human verification is approved and independent of M5. It needs the prepared local subset and existing analysis environment. No phone app, account registration or extra installation is required. Python 3.12.10, Tornado 6.6.2 and Pillow 13.0.0 were already installed. Tornado provides HTTP handling through the existing Jupyter dependencies. FastAPI now supports the [citizen application](../architecture.md).

## Connect from Windows

1. Open the repository in VS Code and use a PowerShell terminal. Keep the laptop awake, plugged in if needed. It processes requests, reads photos and owns the database. The phone is a client and cannot save when the laptop sleeps.
2. Use the **same alias** you use in Tkinter in place of reviewer01. For laptop-only access run the following command and open http://127.0.0.1:8765/ on the laptop. Localhost means this device, so that address on a phone points back to the phone.

       .\.venv\Scripts\python.exe -m ml.review_web --reviewer reviewer01

3. For phone access stop a running instance with Ctrl+C. Join both devices to the same trusted private Wi-Fi. Run `ipconfig` and read **IPv4 Address** under the active Wireless LAN adapter Wi-Fi. Ignore virtual adapters and the default gateway. This private address identifies the laptop on your network and can change. Substitute yours for the example below.

       .\.venv\Scripts\python.exe -m ml.review_web --reviewer reviewer01 --lan 192.168.1.23

4. Prefer HTTPS if you already have a device-trusted certificate covering the exact IP. Append `--cert C:\Private\server.pem --key C:\Private\key.pem` using your protected PEM files outside Git and sync folders. Never bypass certificate warnings. Plain HTTP can expose or allow tampering with the code, session, notes and photographs. Authentication cannot prevent network interception. Stay on loopback if unsure. Never use shared campus, guest or public Wi-Fi, forwarding, tunnels or public hosting.
5. If Windows Firewall prompts, cancel on unknown networks. On a trusted Private profile allow only the intended Python executable for Private networks if needed. Prefer a temporary inbound rule restricted to that program, TCP port, Private profile and phone IP if you manage the firewall. Remove any added exception afterwards. Never disable protection or enable Public access. See [Microsoft guidance](https://support.microsoft.com/en-au/windows/security/firewall/risks-of-allowing-apps-through-windows-firewall).
6. Type the exact terminal URL into Android Chrome or iPhone Safari, for example `http://192.168.1.23:8765/`. Enter the random terminal code on the page. Keep the terminal private, never redirect it to logs or share screenshots. Anyone with this code and network access can act as that alias. Use one trusted reviewer per launch. Restart to rotate the code or change alias.
7. Sign out on each device and press Ctrl+C on the laptop when finished. Sign-out ends that session. Restart invalidates all sessions. Saved work survives both.

## Review workflow

Resume opens an outstanding image. Prev and Next browse without saving. Pinch or use + and −, drag to pan, Fit to reset and Full screen to expand within the browser window. Browser bars may remain. With canvas focus use arrows, +, − and 0. Choose independently among pothole present, no visible pothole, uncertain, poor image quality and annotation requires correction. Compare source boxes locks the first choice for this view. Orange marks D40 and cyan marks other codes. Toggle boxes, confirm or revise, and explain disagreements in the note. Avoid personal information.

**Save and continue** commits both choices and the note together. Expand progress for decision counts. Only confirmed saves persist. Unsaved edits can be lost on expiry, browser eviction or interrupted navigation despite the discard prompt. If a save response is lost, reopen and check progress before retrying. A stale revision requires reloading and reassessing. See the [review protocol](review.md).

## How the pieces fit

- The frontend is HTML, CSS and JavaScript in ml/review_assets. Responsive design adapts the same controls to available width. A canvas redraws pixels and boxes with the same zoom and pan. Notes use plain text fields. The backend in ml/review_web.py decides which data can leave the laptop.
- HTTP carries requests and responses. HTTPS adds encryption and server identity verification. REST organizes requests around resources and methods. This small session-based API also uses actions. GET api/session reads identity and choices. POST api/open returns an opaque handle. GET image/{handle} returns a lossless PNG of decoded pixels without file metadata. POST api/reveal records the blind choice in memory before releasing boxes. POST api/save calls ml.review.record. Only the 390 training and 99 validation items are allowed. The 96 internal test and 15 quarantined items stay sealed.
- Authentication checks the random code. A session remembers a successful login via a random browser cookie. HttpOnly prevents script reads, SameSite Strict restricts cross-site use and HTTPS enables Secure. Sessions expire after 30 idle minutes or four hours from launch. CSRF means tricking a signed-in browser into making an unwanted request. Exact host and origin, JSON, a custom header and a per-session token on authenticated writes guard against it. See [OWASP session guidance](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html).
- Requests are limited to 240 per minute per IP including eight login attempts, 4 KiB bodies and 8 KiB headers. Only named assets and authorized views are served. No directory browsing, third-party scripts, service worker or public database route. No-store discourages caching but cannot prevent screenshots. Keep devices locked. SQLite is local and unencrypted under %LOCALAPPDATA%\CivicSense-AI\data\india\vision\rdd2022-v1-india-600\human-review.
- A transaction groups changes into one success or rollback. BEGIN IMMEDIATE reserves the SQLite writer before comparing the revision seen at open with the latest saved revision. If Tkinter saved first, the browser gets HTTP 409 instead of silently replacing it. Synchronous image encoding and database access suit one reviewer. Large PNG transfers can be slow.

## Troubleshooting and verification

If unreachable, verify the printed scheme, IP, port and Wi-Fi again. Check sleep, VPN routing, browser local network permission, firewall profile and router client isolation. Use another trusted network or loopback if peers cannot communicate. For a busy port append `--port 8766`. For 403 use the exact printed address without extra parameters. For 429 wait a minute. For expiry sign in again or restart after four hours. For checksum errors stop and investigate with `.\.venv\Scripts\python.exe -m ml.review --verify`. Never edit the original splits.

Run `.\.venv\Scripts\python.exe scripts/test_windows.py` for isolated tests. Optional `.\.venv\Scripts\python.exe scripts/check_mobile.py` drives installed Windows Chrome in a temporary profile against a synthetic test pattern and temporary database. It checks widths and controls at 320×568, 360×800, 390×844, 844×390, 768×1024, 1024×768 and 1440×900, simulates pinch and pan on the 390-wide screen and exercises the save flow. This does not establish device compatibility.

The browser check also covers 375×812 and 430×932, including long Hindi and Bengali note input at 375 px. Append `--screenshots` to regenerate the [phone](fixture-phone.png) and [desktop](fixture-desktop.png) examples. The two-image count and grid are isolated test fixtures. The capture command never opens the private review database. The full-screen control uses four corners and Escape exits expanded view.

### Manual checklist

Repeat on Android Chrome, iPhone Safari, tablet and Windows browser. Record OS, browser, orientation and failures without private screenshots.

- [ ] Check wrong code rejection, sign-in, portrait and landscape, keyboard focus, dark mode, readable labels and no sideways page scrolling.
- [ ] Check pinch, drag, Fit, expanded view and return. Check notes with the phone keyboard visible.
- [ ] Use a genuine review to test blind choice, box alignment, toggle, disagreement validation, cancel discard and save. Never enter dummy decisions in the real database.
- [ ] Verify the same alias sees progress in Tkinter and after restart. Check sign-out, Back, timeout and connection loss. Use isolated tests for competing writes.

### Practice and interviews

Run the synthetic Chrome check and add a 412×915 viewport locally. Explain why scroll width should stay within the window. Trace the stale-save test from two readers to one successful write.

**Why hide annotations on the server?** CSS alone would leave labels visible in the network response and could bias the first choice.

**Why does the phone need no SQLite driver?** The browser sends HTTP requests. Only Python opens the database.

**Why no offline reviewer?** It would create additional private image copies and require conflict resolution for disconnected edits.
