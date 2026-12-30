# M10B · Human label verification

**Training is blocked.** No human decisions have been supplied at handoff. Use the original [600-image subset](README.md) on this computer. Stay offline during review. No installation, regeneration of splits, new download or upload is needed.

For Android, iPhone, tablet or desktop browsers see the [private mobile guide](mobile.md). Both interfaces share revisions. Human review remains paused until approval.

## PowerShell in the repository root

```powershell
.\.venv\Scripts\python.exe -m ml.review --verify
.\.venv\Scripts\python.exe -m ml.review --reviewer reviewer01
.\.venv\Scripts\python.exe -m ml.review --reviewer reviewer01 --status
```

The first command checks the pinned source manifest, 1,200 raw file fingerprints and four split hashes. The second opens the desktop tool. After closing it, the third shows aggregate progress. Keep the same case-sensitive alias (2–40 letters, digits, underscores or hyphens). Use a pseudonym rather than a real name or email. A different alias has a separate queue. Restart the second command to continue at the first unsaved image.

## Review protocol

1. Begin with a short practice session. Work in batches of 20–30. Inspect the whole visible roadway, including distant areas. Click to enlarge around the pointer, click again to restore the full image. If you cannot tell, do not guess.
2. Make a provisional choice before seeing any XML markings. Look for an actual cavity or broken-out road material with a discernible edge and apparent depth. A dark patch, shadow, crack, puddle, utility cover or repair by itself is insufficient evidence.
3. Select **Compare with source boxes**. Orange D40 boxes are source potholes. Cyan boxes are other source codes. Check each positive box and look for missed potholes outside boxes. Toggle boxes off to inspect the surface underneath. A zero count proves nothing about absence.
4. Confirm or change your final choice. For mismatches or correction requests enter a short reason such as a missed object or misplaced box, without personal details. Multiple potholes still mean one positive image. Flag incomplete or inaccurate boxes for correction even if a pothole is visible.
5. **Save decision and continue** commits immediately and advances to the earliest outstanding item. Previous and Next browse without saving. Resume returns to the first outstanding item. To revise an earlier decision, revisit it, compare again and save. A revision preserves earlier events. Skip via Next if needed. Unsaved decisions are never counted.

| Choice | Rule |
|---|---|
| Pothole present | At least one clearly visible pothole. Check all boxes first. |
| No visible pothole | Road is sufficiently visible and no pothole is identifiable. Cracks or other damage may exist. |
| Uncertain | Image can be inspected but the evidence is ambiguous. |
| Poor image quality | Blur, occlusion, exposure or visibility prevents a reliable assessment. |
| Annotation requires correction | Missing, incorrect, duplicated or badly aligned marking. State the reason. |

A source disagreement, correction, uncertainty or poor quality needs adjudication before inclusion. No selection changes original XML. There are 390 training and 99 validation photos. These include 75 and 20 D40-marked positives respectively. Review **both** source-positive and source-unmarked photos. Screen the three flagged within-training similarity pairs during subsequent adjudication. Do not count similar frames as independent evidence.

## Privacy and independence

The private event manifest is a SQLite file at `%LOCALAPPDATA%\CivicSense-AI\data\india\vision\rdd2022-v1-india-600\human-review\reviews.sqlite3`. It records a revision number, reviewer alias, image ID, split, first and final choices, note, UTC timestamp, source D40 presence, adjudication flag, protocol version and original, XML and split checksums. The latest event per reviewer and image supplies progress. SQLite is local storage without added encryption. Keep the user profile private and exclude backups from cloud sync. Do not share photos, screenshots, manifests, plates, faces or identifying notes.

The reviewer loads only train and validation records. The other manifests and raw files are hashed as bytes for integrity. The original 96 internal test and 15 quarantined rows cannot be viewed or saved through this UI. This is a workflow seal, not OS-level access control. Do not open those files manually. No independent reviewer has been assigned. A second authorized person can use another alias locally for independent development review without seeing your choices in the UI. Do not impersonate another reviewer. Arrange a separate authorized test custodian and isolated review after freezing the model, preprocessing and threshold. If unavailable, disclose the lack of independence and leave evaluation pending. No external contact or image transfer is authorized.

## Next decision and resources

After review, report only aggregate progress. Check the latest decisions per alias, disagreements, unclear cases, positive and negative support by split, near duplicates and route diversity before approval. A complete queue does not establish suitability. Seek additional locally representative, licensed, human-verified examples if needed. Do not manufacture negatives or change the holdout to improve results.

[Candidate training pins](../../requirements-training.txt) are separate from the existing Python 3.12 environment. The [PyTorch compatibility table](https://pytorch.org/get-started/previous-versions/) pairs torch 2.9.1 with torchvision 0.24.1. Windows x64 CPython 3.12 PyPI metadata gives compressed wheel sizes of approximately 110.94 MB for torch, 4.30 MB for torchvision, 8.73 MB for scikit-learn 1.7.2 and 38.56 MB for SciPy 1.16.3. Combined 162.53 MB before additional dependencies, caches or pretrained weights. Allow roughly 1–2 GB free as working headroom, not a measured installation size. Recheck resolution and current package advisories before installing. CPU first. No CUDA Toolkit, TensorFlow, remote jobs, weights or installation at this stage. Colab GPU availability is uncertain and any data transfer requires separate approval and rights/privacy review.

**Exercise.** Review a small batch, close the window, run --status and resume. Explain why no visible pothole can still describe a damaged road.

**Interview prompts.** Why hide source boxes until the initial choice? How could adjacent frames inflate accuracy? Why does a validation threshold need to be frozen before looking at test outcomes?
