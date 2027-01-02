# CivicSense AI roadmap

- [x] Merge reviewed Pillow correction and citizen platform, then synchronize the ML branch.
- [x] Register and exercise the private Windows backup and security jobs. Add development-only image preflight and gated local candidate export.
- [ ] Confirm cross-device review, independent encrypted recovery, approved training environment and release gates.

- [x] Separate paired review queues and test concurrent journal commits with synthetic inputs.
- [ ] Verify both real phones over trusted TLS and recheck aggregate counts after two genuine saves.

- [x] Prepare [independent operation](docs/HANDOFF.md), reproducible study PDFs and a synthetic journal recovery test.
- [ ] Verify encrypted private backups, complete an isolated private recovery drill and refresh evidence at the requested final handover.

## Current engineering checkpoint

- [x] Prepare optional manual-first guidance, protected recurring-area review, operator-mediated synthetic erasure and mixed read/write checks.
- [x] Verify offline tracking and tensor serialization on disposable fixtures. Add independent-group calibration tests without fitting on reviewed data.
- [ ] Obtain independent human review, resolve the Pillow release gate and complete [physical QA](docs/portfolio.md#physical-qa-handoff).

- [x] Local citizen platform, private evidence and human duplicate review.
- [x] Add manual photo covering, text print view, lexical ordering, protected grid groups and read-only road review aggregation.
- [x] Rehearse disposable PostgreSQL restore, limited concurrency and container builds.
- [ ] Complete human review and separately authorize a frozen experiment. See [experiment gates](docs/vision/experiment.md).
- [ ] Evaluate independent examples, calibration, explanation quality and rollback before exposing suggestions. Obtain suitable licensed multilingual, waste and duration datasets separately.
- [ ] Close [security risks](docs/security/risk-register.md), verify hosted CI, qualify private staging and obtain release approval.

## Proposed product work

M6B approved. M6C through M6E authorized sequentially for local development. See the [local operator guide](docs/local-platform.md). Later work and public deployment remain gated. See the [product specification](PROJECT_SPEC.md#proposed-product-direction--awaiting-approval). Reuse FastAPI, PostgreSQL and React. Defer new services and specialized indexes until measurements justify them.

| Proposed checkpoint | Dependency and deliverable | Evidence required before enabling |
|---|---|---|
| M6B | Establish browser identity and ownership on the M5 API. | Two-account isolation, CSRF, revocation, recovery and security gates below. |
| M6C first | Save and retrieve private manual reports and optional sanitized photos. Explain current citizen benefits on public pages. | Retry creates one report. Denied camera, missing GPS and unavailable AI still permit reporting. |
| M6C assistance | After ownership checks, preview and copy details, draft email, offer printable PDF and reviewed KMC links. Record a private reference and dated follow-up notes. | Verify destinations, multilingual output and redaction. No automatic transmission. Another user cannot access exports or references. |
| M6C follow-up | Extend the single-photo design with private dated follow-up evidence and side-by-side comparison. | Rehearse migration and rollback. Test quotas, deletion and independent evidence states. A new photo cannot imply repair. |
| M6D | Add scoped administrator workspace, manual reversible issue grouping, review history and protected aggregate downloads. | Test permissions, unlinking, audit, suppression and report versus issue counts. No invented metrics. |
| M6E | Verify multilingual handoff, accessibility and PWA privacy across devices. | Inspect real phone PDF output, permission denial, offline storage and logout. |
| M8 | Once authorized locations and dates suffice, compare grids and DBSCAN, examine recurrence, hotspots, ward and category trends. | Assess spatial stability, missingness, boundary validity and privacy before publishing any aggregate. |
| M9 | With reviewed pairs, evaluate proximity, category and time matching. Add text and later image similarity only if they improve retrieval. | Measure missed matches and false links on held-out incidents. Require reviewer confirmation for every link. |
| M4 and M10 | Resume classification and vision independently as eligible labels arrive. | Compare baselines, language and geography slices, unsupported inputs and explanation quality. Keep garbage separately gated. |
| M11 | Integrate evaluated suggestions, corrections, explanations and reviewable priority recommendations. | Check fallback, calibration, bias, override history and reviewer agreement. No autonomous routing. |
| M12–14 | Version data, rules and models. Monitor drift and rehearse rollback before approved release. | Apply all existing security gates and demonstrate provenance, limitations and failure handling. |

**Feasibility.** Report preparation and personal follow-up can deliver value before any model or citywide dataset exists. Start with one owned report and a user-controlled handoff. Defer automated matching, citywide conclusions and predictive ranking until appropriate evidence exists. M7 still needs genuine paired outcomes. Historical geography cannot fill that gap.

Before implementing each checkpoint update the threat model and risk register for new data flows, including clipboard and PDF disclosure, external links, cross-owner matches, photo retention and aggregate reconstruction. Record test evidence and unresolved risks. Use only privacy-safe labelled fixtures for portfolio walkthroughs.

## Mandatory security work across milestones

- [x] M6A document [controls](docs/security/README.md), threats, [open risks](docs/security/risk-register.md), incident handling and release gates. Preserve local-only drafts and regression tests.
- [ ] Every change including earlier milestone fixes must update affected threats, tests and evidence. Review unresolved risks with the second contributor.
- [x] M6B local session, CSRF, throttling, recovery, synthetic mailbox and database role checks.
- [ ] Verify production delivery, idle expiry, distributed limits, HTTPS and MFA before production access.
- [ ] M6C test cross-account denial, private uploads, consent, redaction, retention and deletion.
- [ ] M6D verify admin MFA, scope, audit integrity and aggregate privacy.
- [ ] M6E verify browser headers, offline isolation, logout and denied permissions on desktop, Android and iPhone.
- [ ] M4 and M7–12 review provenance, consent, safe loading, inference limits, leakage and fallback before each model change.
- [ ] M13 consolidate earlier checks, compare hosting costs, rehearse incident response, restore and rollback in isolated staging.
- [ ] M14 complete [every release gate](docs/security/deployment-checklist.md) before public deployment. Continue [maintenance](docs/security/incident-response.md) after launch.

Each unchecked item requires separate approval. Testing, security review, learning exercises and documentation accompany every milestone.

## Parallel work after mobile approval

- [x] M5A — Isolate the citizen database, migrate six tables and provision a restricted database login.
- [x] M5B — Register and authenticate citizens, protect profiles and separate administrator privileges.
- [x] M5C — Submit and track multilingual reports, attach a private photo, inspect history and audit actions without AI.
- [x] M5D — Exercise [API contracts](docs/backend.md), PostgreSQL permissions, concurrent writes, server health and migration reversibility on temporary infrastructure.
- [x] M5 approved. M6A public website refined with [dedicated routes](docs/frontend.md), searchable help, historical reference, theme and navigation checks and a [design review gallery](docs/preview/README.md).
- [x] M6A photo-first refinement — local photo validation and preview, manual category, description and location, with no network submission.
- [x] M6B authorized after product review. Keep private review independent.
- [x] M6B — [Local registration, verification, recovery, sessions and role views](docs/authentication.md). Dedicated PostgreSQL volume verified after restart.
- [x] M6C–E approved for local implementation only. Public registration remains blocked.
- [x] M6C — Private dashboard, atomic intake, retry keys, status history, follow-ups, PDF and official channel assistance.
- [x] M6D — Local administrator MFA, search and review, reversible links, aggregate grid, trends CSV and audit.
- [x] M6E — English, Hindi and Bengali controls, installation metadata and isolated offline help verified locally in Chrome.
- [ ] Physical Android and iPhone QA, assistive technology, translation review and production security checks remain pending.

## Foundation

- [x] Establish [design tokens](docs/design-system.md) and [UI acceptance criteria](docs/ui-ux-guidelines.md). Apply them to browser review and inspect synthetic phone and desktop renders.
- [ ] At M5–M6 verify citizen journeys, administrator role boundaries, multilingual layouts and accessible AI fallback. Repeat visual, performance and security checks for each later UI change.

- [x] M1 — Local Python environment, dependency pins, configuration, repository structure and documentation. Initial tests passed on Python 3.15.3.
- [x] M1 environment review — Recreated .venv on Windows with 64-bit Python 3.12.10. Six pytest cases passed, pip check reported no broken requirements, and bundled Ruff 0.17.8 passed lint and formatting checks. VS Code workspace defaults configured. M2 awaits approval.

## First working MVP

- [x] M2 — [Dataset register and snapshot](docs/datasets/README.md). Verified 8,372 NYC 311 requests and 17 passing tests. Genuine labelled English citizen text remains unverified. Keep manual category selection available. M3 awaits approval.
- [x] M2B — [India-first research and adaptation](docs/datasets/india.md). Historical Kolkata map acquired, 141 features. Seven additional tests, 24 total passing. No verified local grievance training set. NYC remains benchmark-only. Await approval for M3.
- [x] M3 — [Historical ward analysis and NYC benchmark](docs/analysis/README.md), 32 tests and two executed notebooks. No Indian case-level data or training. Awaiting review.

## Approved India-first order after M3

Keep the original IDs and acceptance criteria below for traceability. Each step requires approval. This order removes the dependency on obtaining a labelled complaint corpus before building the MVP.

1. [x] M10A — [Dataset card](docs/vision/README.md). Audited 600 Indian RDD2022 training-source pairs and separated 390/99/96 plus 15 quarantined. No verified normal class or route IDs. QR4Change third-party rights unresolved. No training. M10B requires approval.
2. M10B — Staged pothole classification, human annotation active in parallel. Model training paused pending evidence and separate approval.
   - [x] Verify source and split checksums. Build and test the [offline review tool](docs/vision/review.md). Inspect package metadata only.
   - [x] Add [private mobile review](docs/vision/mobile.md) sharing Tkinter decisions and revision checks. Verify simulated layouts.
   - [ ] Check physical Android Chrome and iPhone Safari on trusted Wi-Fi. Mobile workflow approved. Continue human verification independently.
   - [ ] Complete train and validation reviews. Resolve conflicts and similarity candidates. Check both class counts, diversity and annotation quality. Keep internal test sealed.
   - [ ] Obtain approval for training dependencies and any separate private cloud transfer. Verify pretrained weight terms before download.
   - [ ] After suitability and training approval, implement the baseline, small CNN, MobileNetV3 comparison, reproducible loaders, Colab workflow, evaluation, Grad-CAM and inference. Freeze model and threshold before authorized independent test review and one final evaluation. Complete model card and artifact rights review.
   - [ ] If evidence is insufficient, seek additional licensed reviewed data while the citizen backend proceeds independently. Detection and cracks remain separate future evaluations.
3. M5 → M6 — Build secure Indian reporting and tracking with manual categories, multilingual Unicode submission, optional images, mobile review and a labelled historical map. Keep missing wards selectable manually. No automatic KMC routing.
4. M10c — Independently validate garbage accumulation images and integrate only evaluated categories. Distinguish visible waste from intent to dump.
5. M4, M7, M8 and M9 — Resume each as its own consented local labels, paired outcomes, genuine event locations or multilingual relevance judgments become available. Continue offline learning with explicitly separate benchmarks.
6. M11–M14 — Retain explainability, comparison, MLOps, secure testing, CI/CD, authorized deployment and portfolio documentation. Log experiments from the first training milestone.

## Original work items retained
- [ ] M4 — Compare category rules with TF-IDF and logistic regression if eligible text exists. Record metrics, mistakes and limitations. Otherwise retain manual selection and document the label gap.
- [x] M5 — Build a FastAPI and PostgreSQL complaint workflow with migrations, authentication, ownership checks and reviewer status history.
- [ ] M6 — Build the [mobile-first citizen PWA](docs/architecture.md) with React, TypeScript, Vite and Tailwind. Test multilingual submission through review, optional compressed uploads, denied permissions, AI failure, accessibility, installation, updates and offline privacy on Android, iOS and desktop.

## AI extensions

- [ ] M7 — Require Indian submission and closure histories before local estimates. Compare median closure time with decision trees, random forests and gradient boosting on later records. Report MAE and unresolved-case bias.
- [ ] M8 — Compare K-Means with density clustering and map recurring reports using appropriate spatial distances.
- [ ] M9 — Evaluate NLP extraction and similar complaint retrieval against reviewed examples.
- [ ] M10 — Verify Indian image rights, then compare a small CNN and transfer learning on labelled road images. Evaluate unrelated images and show Grad-CAM explanations. Gate waste detection separately.
- [ ] M11 — Integrate validated models and explanations, including SHAP where useful. Add analytics and human review of uncertain predictions.

## Release

- [ ] M12 — Formalize local experiment tracking with MLflow, versioning, drift checks, retraining and rollback.
- [ ] M13 — Test security, performance, backups and recovery. Add Docker and GitHub Actions.
- [ ] M14 — Verify an approved affordable cloud deployment, public URL, demonstration and portfolio documentation.

Revisit unavailable data before claiming affected AI objectives complete. No paid resources without explicit approval.
