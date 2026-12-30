# Dataset card · Indian road damage pilot, M10A

**Scope.** Private, offline computer vision preparation for CivicSense AI. No model or performance measurements. Six nonrandom windows of Indian vehicle-camera imagery are useful for pipeline development. City, individual routes and dates of capture are unverified. This is not a representative Kolkata sample or evidence of safe road conditions.

## Source and permission decision

Credit Deeksha Arya et al., [RDD2022, version 1](https://doi.org/10.6084/m9.figshare.21431547.v1), [paper](https://arxiv.org/abs/2209.08538), [authors' repository](https://github.com/sekilab/RoadDamageDetector). The [versioned Figshare API](https://api.figshare.com/v2/articles/21431547/versions/1) returned empty licence fields. The [version-specific DataCite registration](https://api.datacite.org/dois/10.6084/m9.figshare.21431547.v1) explicitly lists [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The repository separately describes **images** under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), without a per-file v1 ledger.

Both grants permit local analysis and commercial as well as noncommercial reuse of material covered by them. The overlap resolves this milestone's private use. Do not assume an individual image has BY-only terms. Credit the creators, source, licence and modifications. Apply BY-SA terms to shared image adaptations where applicable. Do not redistribute originals, previews or weights on the strength of this audit. Confirm image-specific scope and privacy before any external release. Licence terms cannot establish consent from identifiable people. No public image samples are included.

## Reproduction on Windows

Pillow 13.0.0, NumPy 2.2.6, defusedxml 0.7.1 and Matplotlib 3.10.7 are already pinned in [requirements-analysis.txt](../../requirements-analysis.txt). No OpenCV or GPU stack is necessary.

```powershell
.\.venv\Scripts\python.exe -m ml.road_source
.\.venv\Scripts\python.exe -m ml.road_audit
.\.venv\Scripts\python.exe -m ml.road_figures
.\.venv\Scripts\python.exe scripts/test_windows.py
```

Run the first command only for acquisition. The rest work offline. Use the project kernel for [the notebook](../../notebooks/03_india_road_audit.ipynb). For this run the data already exists. Do not redownload to run the notebook.

- The authors' 502.3 MB India link returned HTTP 403 to HEAD. Figshare file 38030910 accepted HTTP 206 ranges. Its 13,264,172,619-byte multinational ZIP contains a stored, directly addressable 526,709,145-byte India.zip starting at byte 609341079. Do not download either full archive.
- [Acquisition](../../ml/road_source.py) reads the last 2,000,000 bytes of the nested file to locate its central directory. It verifies 7,706 training JPEGs with matching XML names and 1,959 official test JPEG names. Inclusion in the index alone does not verify the contents of every file. No test payloads fetched.
- Select 100 consecutive training members at each zero-based archive position 0, 1500, 3000, 4500, 6000 and 7500. Each window is separated from the next by unselected frames. Read the compressed annotation span in memory and retain only matched XML. The 600-pair acquisition transferred 36,412,281 payload bytes including index and annotation ranges, excluding preliminary metadata checks and HTTP overhead. Raw pairs total 40,569,531 bytes. Per-request limit 8 MB, combined cap 60 MB per run.
- The first acquisition verified the pinned index and annotation ranges and the ZIP entries' CRC and lengths. The resulting six interval digests and source manifest digest are now pinned for future downloads. These are locally established fingerprints, not publisher signatures or verification of the full ZIP. Exact Content-Range, HTTP status, filename allowlist, header, uncompressed size and CRC must match. No extractall, path traversal or replacement of changed originals. If a request fails, stop and check upstream metadata. Identical partial files are safe to reuse on retry.
- Private root: `%LOCALAPPDATA%/CivicSense-AI/data/india/vision/rdd2022-v1-india-600/`. The raw directory holds unchanged JPEG/XML pairs. source.json records attribution, ranges, image IDs, blocks and checksums. Partition JSON files reference the same raw pairs. A missing, corrupt or altered pair stops a new audit. Verify success and hashes before using previous outputs.

## Inspection and cleaning report

![Resolution, class support, box counts, area and metadata](road_audit.png)

[Machine-readable counts and split hashes](summary.json) · [Audit code](../../ml/road_audit.py)

All 600 RGB JPEGs decoded at 720 × 720. Zero missing or corrupt pairs, zero coordinate-invalid boxes and zero repeated identical boxes within an image. All 600 file digests were distinct. The full set contained 662 valid rectangles and 119 multi-code frames. 303 XML files had no objects. Empty, unsupported or absent labels do not establish normal roads.

| Challenge class | Images | Boxes |
|---|---:|---:|
| D00 longitudinal crack | 88 | 127 |
| D10 transverse crack | 5 | 5 |
| D20 alligator cracking | 143 | 162 |
| D40 pothole | 114 | 251 |

The [publisher's label map](https://ndownloader.figshare.com/files/38030820) lists these four codes. Retain additional original codes D01 (20 boxes), D11 (9), D43 (5), D44 (80) and D50 (3) without assigning them to targets. Object support differs from image support because several objects can coexist. Verify semantics and omissions by visual review before training. Structural correctness is not label accuracy.

XML provides filename, width, height and object names plus xmin, ymin, xmax, ymax in a Pascal VOC-style structure. Require increasing endpoints within the frame. Approximate area uses coordinate differences divided by frame area. The 10th, 50th and 90th percentiles were 0.33%, 1.99% and 15.13%. 216 boxes were below 1%. Confirm inclusive endpoints and origin before detector export. Small defects may vanish when downsampling.

No frames triggered coarse thumbnail brightness (<40 or >215) or contrast (SD <15) checks. This does not establish sharpness, road visibility or lack of occlusion. EXIF appeared on 459 images. No GPS tag was detected. Generic DateTime can represent editing time. No reliable route or original capture grouping was established. Treat faces, plates, metadata, signs and landmarks as potentially identifying. Review and redact before sharing. Use only the in-memory training overlay in [road_figures.py](../../ml/road_figures.py) for private inspection. Do not save notebook outputs containing photos.

## Frozen pilot partitions

| View | Images | D40 images | D40 boxes | Empty XML |
|---|---:|---:|---:|---:|
| Train | 390 | 75 | 167 | 192 |
| Validation | 99 | 20 | 50 | 52 |
| Internal test | 96 | 18 | 33 | 49 |
| Quarantine | 15 | 1 | 1 | 10 |

Only official **training** files are used. Hold window 3000 for validation, 7500 for internal test and the remaining four for training. Identifiers are sequence proxies. dHash compares left/right brightness in a 9 × 8 grayscale thumbnail. Flag at most five different bits among 64. Compare all pairs and group links transitively. Zero exact pixel matches, 13 similarity candidate pairs. Whole-block merging initially connected all windows. Quarantine every member of a similarity component spanning different proposed partitions. Never promote held-out members to training. Three flagged pairs remain within training for review. Zero flagged links cross partitions after quarantine. Similarity checks can both miss duplicates and flag different roads. Repeat using route groups if reliable metadata becomes available.

All partitions above were inventoried for quality. Freeze internal test observations for final evaluation only. No tuning or model selection from test metrics. The internal test has no D10 support, so no claim about transverse-crack generalization is possible. Acquire an independent local holdout for Kolkata claims.

## Learning and recommendation for M10B

Computer vision learns patterns from arrays of pixel intensities. Each RGB location carries three channels (red, green and blue), commonly 0–255. Grayscale reduces them to one brightness channel. Pillow reports width then height. NumPy stores height × width × channels. Convert to float before dividing by 255 to scale to 0–1. For pretrained networks use their specified input transform exactly once.

Resizing to 224 from 720 multiplies positions by 224/720. A 24-pixel feature becomes roughly 7.5 pixels. Resize boxes with images. Avoid stretching future rectangular photos. Introduce modest lighting changes or horizontal flips with synchronized boxes only for training after approval. Keep validation and test transforms deterministic.

1. **Review gate.** Manually verify pothole positives and explicit pothole-absent cases. Do not infer negatives from XML silence. Keep uncertain cases out. Record reviewer decisions separately. If reviewed negatives remain insufficient, pause binary training and continue the application track.
2. **Simple CNN.** A small convolution/pooling stack with global pooling and one binary output teaches feature extraction and gives an image-level baseline. It has no location output and can overfit the small set.
3. **MobileNetV3-Small.** Compare a frozen pretrained backbone plus binary head on the same reviewed splits, then consider limited fine-tuning. Measure precision, recall, F1, PR-AUC, confusion matrix and CPU latency. Choose thresholds on validation only.
4. **Lightweight detector.** If the task requires localization, compare SSDLite with a MobileNet backbone after annotation completeness review. Predict a box and confidence per instance, evaluate IoU, AP and small-object recall. A heatmap cannot substitute for a verified box. Use free Colab only if resources are available and cloud handling is authorized. Keep a CPU fallback. No training or augmentation in M10A.

## Other sources

- [QR4Change v2](https://data.mendeley.com/datasets/zndzygc3p3/2) and [DOI metadata](https://api.datacite.org/dois/10.17632/zndzygc3p3.2) list CC BY 4.0. Authors report Pune fieldwork mixed with scraped and third-party material, 1,004 pothole, 1,962 plain-road, 712 extreme dump and 1,259 non-garbage images. File listing returned 403. No image-level rights ledger, local-only split, dimensions, byte count or boxes verified. Defer. Keep waste as a separate task.
- [RDD2020](https://data.mendeley.com/datasets/5ty2wb6gvg/2) reports 26,336 Indian, Japanese and Czech images. CC BY-NC 3.0 restricts commercial use. Avoid mixing possibly repeated scenes across RDD releases.
- [DataCluster domestic trash](https://github.com/datacluster-labs/Domestic-Trash-Garbage-Dataset) reports over 9,000 images. Full access requires provider contact and reuse terms are unresolved. Domestic waste objects are weak proxies for municipal garbage piles.
- [India Flood Inventory](https://github.com/hydrosenselab/India-Flood-Inventory) provides event geography. [FloodDET](https://data.mendeley.com/datasets/px48m7vwvf/2) combines third-party urban images with water-level annotations. Neither establishes a licensed Kolkata street-waterlogging image set. No other candidate archives or weights were downloaded.

## Exercises and interview prompts

- Calculate D40 boxes per D40 image. Why does the total exceed the image count?
- Compare a 24-pixel feature at input sizes 224 and 320. Explain the speed/recall tradeoff.
- Explain how a nearby road frame could leak into evaluation, why a 64-bit similarity hash cannot prove route independence and why a missing annotation is not a negative label.
