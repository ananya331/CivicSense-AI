# International benchmark register and acquisition guide

For the subsequent RDD2022 rights check, India selection and QR4Change review, see the [M10A dataset card](../vision/README.md). Earlier access findings below are historical.

M2B supersedes the initial selection below. Start with the [India evidence matrix](india.md). This page records the earlier research. Use NYC only for engineering checks and international comparisons.

## M2 decision

Start with NYC 311 for structured requests, category filters, future time-to-closure analysis and coarse spatial grouping. The key advantage is a bounded server query with a separate count. The MVP must allow manual category selection until genuine eligible text and labels are available. No source below establishes an English or Indian resident-text classifier. Public access alone does not authorize unrestricted redistribution.

## Sources investigated in order

1. **India.** The [Pimpri Chinchwad Municipal Corporation catalogue](https://data.gov.in/catalog/pcmc-grievance-data) identifies one open API resource under NDSAP. A usable record download, terms specific to that resource, size, fields and label provenance could not be established. The [CPGRAMS monthly dataset](https://data.gov.in/catalog/monthly-department-wise-public-grievance-receipts-and-disposals) aggregates receipts and disposals by department. Aggregates cannot link an individual complaint to its location, original description or closure date. No verified row-level Indian sample was obtained. Do not infer that none exists.
2. **NYC 311.** [City catalogue and dictionary](https://data.cityofnewyork.us/d/erm2-nwe9) · [schema](https://data.cityofnewyork.us/api/views/erm2-nwe9.json) · [API](https://data.cityofnewyork.us/resource/erm2-nwe9.json) · [city publication policy](https://opendata.cityofnewyork.us/wp-content/uploads/NYC_OpenData_TechnicalStandardsManual.pdf). The city describes public reuse without licensing requirements. API metadata supplied no named licence. Attribute NYC Open Data, 311 Service Requests from 2020 to Present, dataset erm2-nwe9. The live count query returned 23,644,953 on 2026-12-30. It changes over time. Problem and Problem Detail are structured labels. Resolution descriptions are agency outcomes. None is verified citizen prose. Using category-derived fields to predict category would leak the answer.
3. **RDD2022.** [Maintainers](https://github.com/sekilab/RoadDamageDetector) · [Figshare metadata](https://api.figshare.com/v2/articles/21431547) · [large ZIP, do not download for M2](https://ndownloader.figshare.com/files/38030910). The API lists 13,264,172,619 bytes for the ZIP. [NLM catalogue](https://datasetcatalog.nlm.nih.gov/dataset?q=0002744249) lists 47,420 road images from India, Japan, Czech Republic, Norway, US and China. Detection targets include longitudinal, transverse and alligator cracking and potholes. NLM reports CC BY 4.0 but the Figshare API licence fields were null. Confirm primary terms before use. Evaluate road sequences and country differences separately. Archive integrity and label quality remain untested.
4. **TACO.** [Official toolkit and downloader](https://github.com/pedropro/TACO) · [annotation JSON](https://raw.githubusercontent.com/pedropro/TACO/master/data/annotations.json). Parsed metadata in memory only. Counted 1,500 images, 4,784 annotations and 60 categories. Object polygons and boxes represent litter items. A single item cannot establish a garbage pile. Varied scenes provide no representative Indian city coverage. The MIT toolkit licence cannot establish image rights. The JSON licences list was empty and per-image entries included CC, ODBL attribution and null. Resolve annotation and individual image rights and link availability before use. No photographs fetched.
5. **Zürich.** [City catalogue](https://data.stadt-zuerich.ch/dataset/geo_zueri_wie_neu) · [metadata](https://data.stadt-zuerich.ch/api/3/action/package_show?id=geo_zueri_wie_neu) · [CSV distribution](https://www.stadt-zuerich.ch/geodaten/download/Zueri_wie_neu?format=10008). City metadata specifies CC0 and documents resident infrastructure reports, DETAIL (report description), DESCRIPTION (title plus detail), SERVICE_NAME (category) and SERVICE_NOTICE (city response). This is a German-language NLP candidate. Feature and bounded GeoJSON requests timed out. Size, populated narratives, redactions and independent category review remain unverified. No texts retained. The [UK FixMyStreet public summaries](https://data.mysociety.org/categories/fixmystreet/) also provide aggregate counts, insufficient for text training.

## Reproduce the sample in PowerShell

Run at the repository root with the existing Python 3.12 environment. No API key or extra packages required.

```powershell
.\.venv\Scripts\python.exe -m ml.acquire
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pip check
```

The first command runs the module and creates a new timestamped snapshot. The others run offline checks. Python's urllib sends a Socrata query. The filter selects local dates from June 1 inclusive to June 15 exclusive in 2024 and three exact category names. A count query checks the window before the data request. The API sorts by creation time then unique key, limiting results to 10,000. Each response is capped at 8,000,000 bytes. A count mismatch, duplicate key, invalid timestamp or out-of-range coordinate fails validation. If access fails, retry later. Avoid widening the window or disabling validation to bypass an error.

The local layout is outside the repository and OneDrive by default. Keep LOCALAPPDATA on a private, unsynced drive. Never commit or upload extracts.

```text
%LOCALAPPDATA%/CivicSense-AI/data/
  raw/
    20261230T112330988805Z/
      requests.csv
      manifest.json
```

Here raw means the first minimized local copy. Full API responses stay in memory. The manifest records the complete URL, retrieval time, schema version, counts, bytes and SHA-256 file fingerprint. Only use complete snapshots with matching fingerprints. A live source can change even with an identical query. Preserve the original snapshot for exact comparisons. To verify it locally:

```powershell
$folder = Join-Path $env:LOCALAPPDATA 'CivicSense-AI/data/raw/20261230T112330988805Z'
$manifest = Get-Content -Raw (Join-Path $folder 'manifest.json') | ConvertFrom-Json
(Get-FileHash (Join-Path $folder 'requests.csv') -Algorithm SHA256).Hash -eq $manifest.sha256
```

## Verified first snapshot

Retrieved 2026-12-30 11:23:30 UTC. Reopened the CSV and verified SHA-256, total and category counts. UTF-8 CSV size 736,284 bytes. SHA-256 `f1c1687a9a2f91d93cc47e5950a98960b1d9a05dfb951642c555d8ea5261b9c0`.

- 8,372 unique source request IDs. Water System 3,694, Street Condition 3,527, Sewer 1,151. These are broad municipal labels. A street condition need not be a pothole.
- Closed 8,148, Pending 201, Open 11, Started 11, Assigned 1. One Started record has a closure timestamp. Two records have negative durations. No automatic correction.
- Queens 3,335, Brooklyn 2,561, Bronx 961, Manhattan 954, Staten Island 553, Unspecified 8.
- The preliminary Dirty Conditions filter produced no group. The final query explicitly includes only the three returned groups.
- This short, purposeful sample does not establish seasonal trends, stable hotspots or Indian city performance. Closure is administrative. Restrict later time estimates to suitable local outcomes, account for unresolved cases, and obtain longer history before evaluating generalization.

See the [field dictionary](dictionary.md). The tests use synthetic fixtures only.
