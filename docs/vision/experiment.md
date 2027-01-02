# India road experiment card · blocked before fitting

Paired review checkpoint, 2 January. At 86 reviewed development images, 59 were usable training labels including 12 positives. Validation had no labels. Counts are changing. Recompute readiness after saves. No accuracy or fit is claimed.

Run python -m ml.preflight before approving an environment. It checks local pins, source hashes and all 489 development images without fitting. Torch 2.13.0 and torchvision 0.28.0 have matching CPython 3.12 Windows wheels. A direct package audit passed. Their runtime and full dependency graph still require an approved isolated installation. Never fit on unreviewed data. Optional --export persists a UUID candidate directory under local data/experiments/candidates. report.json is the completion marker and records support and validation metrics. Neural candidates additionally include local safetensors and a digest. Ignore incomplete directories. Keep them private. A digest cannot establish approval or release suitability.

## Offline verification before approval

Run `python -m ml.readiness` for reviewed and usable counts and the positive fraction among usable labels in each development partition. Null indicates no supported denominator. Keep the journal private. The optional verification environment in `requirements-tracking.txt` runs `python -m scripts.check_tracking` against synthetic arrays and a disposable tracker. It contains no PyTorch or classifier weights.

`ml.calibration.calibrate` selects a positive temperature from a fixed grid by binary cross-entropy on reserved groups and compares Brier loss on disjoint validation groups. Use only preassigned independent groups with support for both classes. Never use the sealed test sample for calibration. `decision` supports a manual abstention interval. No operating point has been approved. Any negative classifier result means no visible pothole, never that the road is safe.

MobileNet weights must be local safetensors within the size limit and match a separately verified SHA-256 before strict state loading. No approved weight file exists. The API takes no client-supplied model or threshold. A future release must bind a signed model version, audited local adapter and approved preprocessing to the application. Until then the adviser remains disabled. Disable it again before rolling back any affected release.

**Intended use.** Private evaluation of image-level pothole presence on [RDD2022 India](README.md). This is a protocol, with no released model, score, confidence, bounding box or repair recommendation. A negative means no visible pothole. Other damage may still exist. No waste prediction, training on citizen reports or public distribution of photographs or weights.

## Reproduce the review decision

Run `.\.venv\Scripts\python.exe -m ml.readiness` locally. The read-only query selects the most recent revision per reviewer and image. It rejects unknown or misplaced events and collapses agreeing votes. Conflicts, uncertainty, quality failures and correction requests do not become labels. The command checks source and development partition hashes. It neither opens test images nor parses the test manifest. Never copy the journal to a tracker.

The owner must review the actual support per class, disagreements, route diversity, three training similarity pairs, exclusions, rights and privacy. Record approval for a specific digest and commit outside Git. A digest binds the snapshot to the decision but cannot authenticate the approver. Do not run while review is incomplete. A changed snapshot requires renewed approval. The held-out partition requires its own independent verification and release decision.

## After approval only

1. Review [candidate requirements](../../requirements-training.txt) against current advisories in a separate CPU environment. Resolve and pin compatible safetensors and optional MLflow before running. No automatic download of weights. Check architecture, licence and hash independently.
2. Invoke `python -m ml.vision_experiment majority --approved-digest <approved-label-sha256>` first. Compare with `cnn`, then `mobilenet` with `--weights <local-file> --weights-sha <verified-sha256>`. Optionally add `--track` for local MLflow. Do not configure remote tracking or automatic logging. Record Python, torch, torchvision, seed, source revision, package lock and machine in the run record.
3. CNN learns convolution filters. The transfer experiment freezes MobileNetV3-Small features and replaces the classification head. Only training receives colour and mirror augmentation. Three epochs, two CPU threads and batches of eight are initial resource choices. Validation receives the same resize and normalization without randomness.
4. Report the confusion matrix with actual outcomes on rows. Recall measures positive coverage. Precision measures how many alerts were correct and is undefined for no alerts. F1 balances the two. Average precision groups tied scores. Brier loss measures squared probability error, not proof of calibration. Threshold 0.5 is a baseline. Do not tune on the sealed sample.
5. Examine Grad-CAM privately for background shortcuts. Saliency does not establish causation or location. Reserve an independent calibration sample before considering confidence display. Withhold uncertain suggestions, allow manual correction and evaluate language, lighting, rain and regional slices before serving.

## Release and rollback

No trained artifact is written or served. Future promotion requires a signed registry entry with approved input schema, weights digest, licence, evaluation, calibration, consent boundary and previous compatible version. Reject pickle and mismatched weights. Fall back to manual reporting on any error. Roll back by disabling suggestions first and then restoring the last verified model. Do not log content, addresses, identifiers or exact coordinates. Monitor aggregate failures, latency, corrections and fixed-bin score distributions. Compare comparable windows with Jensen-Shannon distance. Investigate sustained changes against a reviewed baseline, do not automatically retrain.

**Separate tasks.** QR4Change needs image-level provenance. Genuine licensed multilingual narratives, independent duplicate judgments and consistently timestamped Indian outcomes remain prerequisites for supervised text models and duration prediction. Staff remarks, assigned categories, closed status and NYC observations cannot substitute for citizen narratives or Indian outcomes.

**Exercise.** In the synthetic metric test, move the threshold from 0.5 to 0.8 and predict which false positives disappear. Explain why a majority classifier can have high accuracy and zero recall.

## Separate narrative baseline protocol

No approved corpus or fitted classifier exists. After rights, de-identification, independent label review, group split review and explicit approval, place a UTF-8 JSON array in the private data root under `india/narratives/reviewed.json`. Do not export citizen submissions. Limit this first experiment to 16 MiB. Each record must contain only text, language (en, hi, bn or hinglish), category (one of the six platform keys), group (opaque incident identifier) and split (train or validation). Record the corpus version, source, permissions and signed-off SHA-256 separately. The digest checks integrity, not consent.

Only after those gates, use `python -m ml.text_experiment --approved-sha256 <approved-digest>` in the reviewed training environment. The loader rejects extra fields, missing categories, repeated normalized text and shared incident groups across splits. Inspect near duplicates, aliases, direct category clues and personal details manually. Fit character TF-IDF on training narratives only. Logistic regression weights classes inversely to frequency. Compare macro F1, per-class support and confusion with a training-majority baseline before considering integration. Language reports use the same label set and zero for undefined metrics. A missing or undersampled language is unvalidated. No model artifact or input text is logged.
