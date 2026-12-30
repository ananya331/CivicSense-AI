# India dataset register · M2B · 30 December 2026

**Verified** means the file was retrieved and checked locally. **Candidate** means evidence exists but access, labels, geographic relevance or rights still need work. **Gap** means the input required for a valid Indian result is missing. **Benchmark** means engineering or foreign comparisons only. Unverified counts are unknown, never zero.

## Kolkata reference acquisition

[DataMeet Trust, Pune chapter](https://github.com/datameet/Municipal_Spatial_Data/blob/master/Kolkata/Readme.md) publishes community-sourced Kolkata ward geometry under [CC BY-SA 2.5 India](https://creativecommons.org/licenses/by-sa/2.5/in/). Attribute the authors, link the licence, indicate changes and retain share-alike terms for shared adaptations. The [pinned GeoJSON](https://raw.githubusercontent.com/datameet/Municipal_Spatial_Data/cd528915e5f69c54b6d3ca858feb5ae56e3e7b3b/Kolkata/kolkata.geojson) is preserved unchanged. It is not an official current KMC layer.

From the project root on Windows run:

```powershell
.\.venv\Scripts\python.exe -m ml.acquire_india
.\.venv\Scripts\python.exe -m pytest -q
```

The first command fetches one versioned file with a 3,000,000-byte cap. A pinned checksum prevents silent replacements. The script checks the coordinate system, unique positive ward numbers, polygon structure, ring closure and broad local coordinate bounds. These checks cannot establish topology, legal boundaries or survey accuracy. Each run creates a dated folder with kolkata.geojson and manifest.json under %LOCALAPPDATA%/CivicSense-AI/data/india/kolkata/raw, outside the checkout and OneDrive on this machine. Keep this directory unsynced. The second command runs offline tests with synthetic fixtures. No extra packages or API keys.

Verified snapshot 20261230T114040348591Z, 2,802,148 bytes, SHA-256 `397a9317bfd23f0e38056eb03428bd22713e24c21b966871122df5d0b24cdcbc`. There are 141 unique ward features and 63,614 coordinate pairs. [KMC statistics](https://www.kmcgov.in/KMCPortal/jsp/BasicStatistics.jsp) list 144 wards across 16 boroughs. [Borough XVI](https://www.kmcgov.in/KMCPortal/jsp/Borough16s.jsp) includes the three missing IDs, 142–144. Even matching IDs do not establish current geometry. Only use for map rendering exercises with a visible coverage warning. See the [dictionary](dictionary.md).

## Module suitability matrix

| Module | Indian evidence and status | International benchmark | Valid next step |
|---|---|---|---|
| Engineering and EDA | Verified Kolkata geography. Bengaluru records are a candidate. | NYC schema, dates, validation | Audit coverage separately for each city. |
| Supervised classification | Gap in authentic reports paired with independently reviewed issue labels | NYC administrative categories only | Manual choices, consented reports, reviewed labels, then compare TF-IDF and logistic regression with alternatives. |
| NLP and retrieval | AI4Bharat tools are candidates. No verified Indian complaint pairs. | Zürich schema only | Collect relevance judgments. Evaluate retrieval by language and mixed script. |
| Closure regression | Gap in linked local submission and closure events | NYC administrative closure benchmark | Log local status history. Keep unresolved cases visible. Use time splits and a median baseline before tree ensembles. |
| Clustering and analytics | Verified map only. Gap in privacy-safe incident locations. | NYC rounded points | Cluster genuine local events only. Validate recurrence, reporting density and geographical distance. |
| CNN, transfer learning and road detection | [RDD2022 India pilot acquired](../vision/README.md), QR4Change pending | Separate non-India RDD splits | Review pothole presence, missing annotations and route leakage before training. |
| Waste detection | QR4Change candidate. No verified Kolkata garbage, illegal dumping or waterlogging image set. | TACO litter instances | Distinguish piles from litter and avoid inferring illegal activity from an image. |
| Explainability and MLOps | Gap until local models exist | Test infrastructure only | Track source, city, version and language. Compare held-out performance, SHAP and Grad-CAM before release. |

## Source checks and exclusions

Unless stated below, no eligible file was verified. Consequently row count, licence, original narratives, labels, paired timestamps, coordinates and quality are unknown. A submission form or an open catalogue does not authorize copying private case records. No lookup of individual complaints or attempts to bypass access restrictions.

| Source | Evidence and decision |
|---|---|
| [KMC procedure](https://www.kmcgov.in/KMCPortal/jsp/ComplaintProcedure.jsp) | Local reporting workflow. No verified open historical grievance export. Seek authorized de-identified records or collect independent opt-in submissions. |
| [PCMC on data.gov.in](https://data.gov.in/catalog/pcmc-grievance-data) | One open resource listed. Catalogue identifier alone does not establish a working resource API or licence for redistribution. Pimpri Chinchwad and Pune are distinct authorities. |
| [Smart Cities](https://smartcities.data.gov.in/) and [India Urban Data Exchange](https://iudx.org.in/wp-content/uploads/2024/02/ReleaseNotesV2-pdf.pdf) | Discovery portals and catalogue documentation. No verified openly reusable incident feed matching the requirements. Respect provider-specific authorization. |
| [Bengaluru BBMP 2024 via OpenCity](https://data.opencity.in/dataset/bbmp-grievances-data/resource/2a3f29ef-a7a1-4fc3-b125-cbcc958a89d1) | [Preview](https://data.opencity.in/dataset/bbmp-grievances-data/resource/2a3f29ef-a7a1-4fc3-b125-cbcc958a89d1/view/3881f596-6447-437d-a6e5-937103e820ee) lists 26.7 MiB, ID, category/subcategory, grievance date, ward name, status, staff remarks and staff name. Portal label Other (Public Domain). [Published CSV](https://newdata.opencity.in/dataset/54344a76-a37a-4d05-961c-df9bac5494ad/resource/2a3f29ef-a7a1-4fc3-b125-cbcc958a89d1/download/82f88d50-71c5-4203-92ac-5ccb5cabc7a2.csv) and catalogue API returned 403. No rows retained. No explicit closure time, point or citizen narrative in preview. Exclude staff details. Potential ward counts only after access and source review. |
| [Delhi](https://environment.delhi.gov.in/sites/default/files/environment/circulars-orders/1_gda_conf_compressed_0.pdf#page=50), [Mumbai BMC](https://www.mcgm.gov.in/irj/go/km/docs/documents/MCGM%20Department%20List/Environment/Docs/BMC%20ENGLISH%20ESR%202025-26.pdf#page=160), [Chennai GCC](https://erp.chennaicorporation.gov.in/pgr/), [Hyderabad GHMC](https://ghmc.gov.in/CitizenCharter/CitizenCharter-19.06.pdf), [Pune PMC CARE](https://opendata.pmc.gov.in/opendata/PMCReports/PMC-CARE-Booklet.pdf) | Municipal documents, reports and grievance systems. No usable, licensed case-level download established from these sources. |
| [Swachh Bharat Mission](https://sbmurban.org/storage/app/media/pdf/SBM%20ICT%20Coffee%20Table%20Book_A4.pdf#page=20) and [CPGRAMS](https://data.gov.in/catalog/monthly-department-wise-public-grievance-receipts-and-disposals) | Swachhata reporting workflow and monthly departmental aggregates respectively. Neither establishes access to reusable individual narratives, photos or paired event times. |
| [Janaagraha IChangeMyCity](https://registry.opendata.aws/ichangemycity/) | AWS registry states this distribution is discontinued. No reuse of third-party mirrors. |
| [OpenStreetMap](https://www.openstreetmap.org/copyright) | Future roads and map context, variable local completeness. Credit OpenStreetMap contributors and follow ODbL obligations. Check tile usage separately. No extract acquired or incident labels implied. |

### Image evidence

- [RDD2022 paper, Table 1](https://arxiv.org/pdf/2209.08538) reports 9,665 Indian images (7,706 train and 1,959 test) out of 47,420. M10A verified the archive inventory and permissions for private analysis. See the [licence decision](../vision/README.md) superseding M2. No verified Kolkata split.
- [QR4Change v1, Mendeley Data](https://data.mendeley.com/datasets/zndzygc3p3/1) reports 1,004 pothole and 1,962 plain road images, 712 extreme dump and 1,259 non-garbage images. CC BY 4.0 listed. Pune fieldwork mixed with external sources. Verify each image's provenance, distribution access, duplicates and geographical split before use. Counts are publisher claims. Neither image collection supplies linked local complaint events.

### Language evidence

[AI4Bharat IndicBERT](https://huggingface.co/ai4bharat/indic-bert) covers English, Hindi and Bengali. Compare against simple character and word features after annotation. [IndicLID](https://github.com/ai4bharat/indiclid) can suggest language for native and Roman scripts. [IndicXlit](https://github.com/AI4Bharat/IndicXlit) is a transliteration candidate. Retain original spelling. Romanized Hindi and Hinglish code-switching require separate tests with real mixed-language samples. Never assume a single language tag handles mixed text. Check checkpoint terms before use. No weights downloaded. Never represent translations or administrative labels as citizen-authored data.
