# CivicSense AI roadmap

Each unchecked item requires separate approval. Testing, security review, learning exercises and documentation accompany every milestone.

## Parallel work after mobile approval

- [x] M5A — Isolate the citizen database, migrate six tables and provision a restricted database login.
- [x] M5B — Register and authenticate citizens, protect profiles and separate administrator privileges.
- [x] M5C — Submit and track multilingual reports, attach a private photo, inspect history and audit actions without AI.
- [x] M5D — Exercise [API contracts](docs/backend.md), PostgreSQL permissions, concurrent writes, server health and migration reversibility on temporary infrastructure.
- [ ] Obtain approval for M6. Keep the citizen PWA separate from the private reviewer.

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
