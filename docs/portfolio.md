# Demonstration and interview notes

## CV wording

**CivicSense AI — independent Kolkata civic reporting prototype.** Built a multilingual React PWA and a FastAPI/PostgreSQL service for private civic reports, evidence and administrator review. Implemented character TF-IDF similarity, density grouping of privacy-filtered areas and split-integrity checks for an Indian road-image classification experiment. Tested offline behavior, authorization, migration rollback and synthetic PostgreSQL traffic.

Use only the parts you personally implemented or can substantiate. Distinguish review work from authorship. Do not claim a deployed service, government integration, ML accuracy or pilot users.

## Interview practice

Use the [walkthrough and ER diagram](review-guide.md) with a disposable demo. Never show the review queue or real email codes.

- **Why use a modular monolith?** Registration, evidence and history can share a transaction and a small connection pool. Separate modules isolate changes without running multiple servers.
- **What happens after a failed response?** A browser retries the same key. The server checks the owner, report fields and sanitized photo bytes before returning an existing report. Changed input conflicts.
- **How do you distinguish similarity from duplication?** Shared wording ranks possible matches. Locality, category and date constrain the search. A human inspects evidence and can undo a link. A translation with different words may rank poorly.
- **Why avoid ranking by severity?** Reports measure participation and visibility. Repeated monthly reports support triage, but may describe different events. Staff must verify severity independently.
- **What makes an ML validation set independent?** Hold out related images or incidents together before augmentation. Keep model selection, calibration and final evaluation separate. Reject overlapping groups and avoid outcome leakage.
- **What does Grad-CAM explain?** It highlights regions influencing a classifier score. It cannot establish a pothole boundary or prove that the classifier used a valid cue.
- **Why is a green test suite insufficient?** Tests cover selected behaviors. A dependency advisory, weak recovery workflow or actual device incompatibility can still block release.

Both contributors should be able to trace a request from browser to database, explain schema constraints and permissions, interpret a confusion matrix, distinguish classification from detection, discuss class imbalance and calibration, diagnose a 503, describe rollback and identify evidence that would change a design decision.

## Physical QA handoff

Use only a separately approved, isolated HTTPS test origin with synthetic fixtures. Do not expose a laptop or annotation service. Record OS and browser version, device, locale, theme, build SHA, pass/fail, steps and a privacy-safe crop for any defect.

- [ ] Ananya · Android Chrome. Install, reopen, change theme, test camera and gallery with a non-identifying object, cancel selection, cover a detail, deny GPS, report manually, rotate, interrupt the connection and verify one saved submission.
- [ ] Ajay · iPhone Safari. Add to Home Screen, check safe areas, keyboard and scroll focus, photo library and unsupported HEIC recovery, denied permissions, multilingual printing, sign out and test Back.
- [ ] Both · repeat in English, Hindi and Bengali. Check translated labels and punctuation, 200% text, focus order, dark contrast, landscape and slow-network loading. Verify changing language does not rewrite citizen text.
- [ ] Both · use TalkBack or VoiceOver. Check headings, skip link, button names, upload and error announcements, keyboard-only operation and visible focus. Verify that a shared device cannot reopen private content offline.
- [ ] Both · confirm that no device logs, URLs, notification previews, clipboard exports or screenshots contain personal details before sharing results.
