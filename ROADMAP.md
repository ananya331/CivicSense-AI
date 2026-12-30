# CivicSense AI roadmap

Each unchecked item requires separate approval. Testing, security review, learning exercises and documentation accompany every milestone.

## Foundation

- [x] M1 — Local Python environment, dependency pins, configuration, repository structure and documentation. Initial tests passed on Python 3.15.3.
- [x] M1 environment review — Recreated .venv on Windows with 64-bit Python 3.12.10. Six pytest cases passed, pip check reported no broken requirements, and bundled Ruff 0.17.8 passed lint and formatting checks. VS Code workspace defaults configured. M2 awaits approval.

## First working MVP

- [x] M2 — [Dataset register and snapshot](docs/datasets/README.md). Verified 8,372 NYC 311 requests and 17 passing tests. Genuine labelled English citizen text remains unverified. Keep manual category selection available. M3 awaits approval.
- [x] M2B — [India-first research and adaptation](docs/datasets/india.md). Historical Kolkata map acquired, 141 features. Seven additional tests, 24 total passing. No verified local grievance training set. NYC remains benchmark-only. Await approval for M3.
- [ ] M3 — Audit Indian data coverage with Python, NumPy, Pandas and plots. Clean and split eligible complaint data only when available. Keep any NYC engineering exercises separate. Document missingness, imbalance, leakage and limits.
- [ ] M4 — Compare category rules with TF-IDF and logistic regression if eligible text exists. Record metrics, mistakes and limitations. Otherwise retain manual selection and document the label gap.
- [ ] M5 — Build a FastAPI and PostgreSQL complaint workflow with migrations, authentication, ownership checks and reviewer status history.
- [ ] M6 — Connect React and TypeScript forms, safe optional image uploads and category suggestions. Test submission through review in a browser.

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
