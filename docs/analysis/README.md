# M3 · Historical Kolkata geography and separate NYC benchmark

## Running on Windows

Use the existing Python 3.12 environment. For a fresh environment install [requirements-analysis.txt](../../requirements-analysis.txt), the pinned Windows snapshot including test tools. No GPU, network downloads or external services are needed during analysis. The notebooks require the original local data. From the project root:

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe scripts/test_windows.py
.\.venv\Scripts\python.exe -m ml.analyse
```

The first command checks installed dependencies. The second runs all tests offline with unique scratch space. The third regenerates these aggregate reports and charts and prints the new private data directory. In VS Code select the .venv kernel and run [Kolkata](../../notebooks/01_kolkata.ipynb) and [NYC](../../notebooks/02_nyc_benchmark.ipynb) independently. They are checked in without outputs. Avoid displaying raw cases.

**Windows troubleshooting.** [The launcher](../../scripts/test_windows.py) resolves %LOCALAPPDATA%/CivicSense-AI/test-temp outside OneDrive and the checkout. It creates a unique run folder and passes TEMP, TMP, TMPDIR and MPLCONFIGDIR only to its subprocess. Pytest can empty its base directory, so --basetemp targets a new child called pytest, never a shared directory. The -p no:cacheprovider switch disables the .pytest_cache plugin only. No tests are excluded. Run folders remain available for investigation. Use the launcher instead of the editor's default test command if cache or temp writes fail. No administrator privileges or permanent environment changes are required on a normally writable profile. If creation fails, check that LOCALAPPDATA resolves to a writable unsynced user folder. In this agent sandbox explicit scoped write access was required. The original user session's ACL cause was not established. A Windows ZeroMQ shutdown warning occurred once during repeated notebook runs. A clean verification passed using asyncio.WindowsSelectorEventLoopPolicy in the verification process alone.

**Inputs.** [ml/eda.py](../../ml/eda.py) pins both timestamps and SHA-256 values under %LOCALAPPDATA%/CivicSense-AI/data. A mismatch fails before analysis. The original [Kolkata](../datasets/india.md) and [NYC](../datasets/README.md) acquisition commands create new timestamps. A fresh checkout needs the exact snapshots from the owner's local archive or a reviewed change to the input paths after hash verification. Changed NYC content requires a new reviewed baseline. Never silently substitute a live download.

**Outputs.** Verified run processed/20261230T120448666417Z under the same local data root. Each run creates a new folder. Each track's manifest.json contains its source hash, UTC run time, output checksums and aggregate statistics. Reopen complete runs only. No raw cases or processed tables belong in Git. The JSON reports below contain summary metrics only. These are descriptive outputs with no training split or fitted model.

## Kolkata · cleaning report

![Historical area map, histogram and box plot](kolkata.png)

[Aggregate results](kolkata.json) · [DataMeet source](https://github.com/datameet/Municipal_Spatial_Data/blob/master/Kolkata/Readme.md) · [KMC borough XVI](https://www.kmcgov.in/KMCPortal/jsp/Borough16s.jsp)

Map and geographical derivatives adapted from DataMeet Trust, Pune chapter, under [CC BY-SA 2.5 India](https://creativecommons.org/licenses/by-sa/2.5/in/). Changes include projection, a validity repair, area calculations and rendering. Retain attribution and share-alike for shared adaptations.

- All 141 IDs were unique. Wards 142, 143 and 144 are unavailable. Do not infer geography for them, assume current borders or assign complaints by these boundaries.
- A GeoDataFrame adds geometry and a coordinate reference system (CRS) to a table. GeoJSON polygons have an outer ring and optional holes. A MultiPolygon groups multiple polygons. Here positions are longitude then latitude in degrees. Vertices describe edges, never complaints.
- [Geometry checks](../../ml/geography.py) record source validity before transforming to UTM 45N (EPSG:32645), a local projected grid in metres covering Kolkata. Ward 36 had a ring self-intersection. Shapely make_valid on the working copy followed by polygon extraction gives a usable estimate, not an official correction. All 141 exported shapes passed validity checks.
- Each unordered candidate pair was checked once via a spatial index. Shared edges have zero area. 167 pairs had positive intersection, 39 above 1 m². Many tiny slivers warrant caution. Wards 44 and 47 shared the largest measured overlap, 5,722.19 m². No overlaps were arbitrarily reassigned. Sum 186.574 km² versus union 186.554 km² means approximately 20,082 m² of repeated counting. Neither figure establishes current city area.
- Ward 23 was smallest (0.164 km²) and 108 largest (11.943 km²). Wards 58, 63, 80, 108, 109 and 127 exceeded the upper fence of 3.380 km². Large area alone does not imply corruption. All retained.
- Local india_kolkata/ contains historical_wards.gpkg (projected working layer), areas.csv (validity, reason, repair, area and flag), overlaps.csv (ward pair and intersection m²) and CREDIT.txt.

## NYC · international benchmark cleaning report

![International NYC grid, day counts, categories and duration distribution](nyc.png)

[Aggregate results](nyc.json) · [NYC 311](https://data.cityofnewyork.us/d/erm2-nwe9) · 1–14 June 2024 only. These do not describe India.

- [Cleaning](../../ml/eda.py) parses ISO timestamps as local America/New_York time, converts coordinates to numeric and groups borough, status and category as categorical columns. The seven visible columns have 641 rows in matching groups, including 408 matches beyond the first. IDs were unique at acquisition and removed for privacy. Keep all rows because rounding and removed fields can cause collisions.
- international_nyc/audit.csv keeps all 8,372 rows. There were 8,148 Closed, 201 Pending, 11 Open, 11 Started and one Assigned. Closure time is absent in 223. One Started case had a closure timestamp. Two Closed cases lasted −3.946 and −1.818 hours. Do not swap dates or infer causes. Preserve unresolved reports because dropping slow, unfinished cases biases estimates.
- closure.csv has 8,146 Closed cases with nonnegative elapsed time. It describes observed administrative closures only. Hours is the target. Features are borough, local hour, weekday (Monday 0) and weekend indicator, assuming borough is available when submitted. Only use the explicit FEATURES list. Exclude closure date, final status, derived flags and agency-assigned labels. Never pass the audit table to a model. For future training split chronologically before learning transforms or thresholds.
- spatial.csv has 7,229 complete rounded coordinate pairs and category. 1,143 rows lack both coordinates. Other than closure dates there are no other missing raw cells. Never fill missing positions with zero. The published grid pools rounded coordinates into 0.05° cells and suppresses groups below ten, displaying 7,199 requests across 50 cells. Blank cells can reflect suppression. Counts do not adjust for population, exposure or cell area.
- Water System 3,694, Street Condition 3,527, Sewer 1,151. Median closure hours were 9.13, 26.58 and 6.41 respectively. Counts range from 291 on June 2 to 1,244 on June 5. The modal hour is 20. Pearson correlation between submission hour and duration is −0.017. A weak linear relationship cannot exclude daily cycles or category effects. Two weeks cannot establish seasonal patterns.
- 1,038 observed durations exceeded 149.29 hours. Maximum 18,101.62 hours. Investigate administrative conventions and unusually long cases before filtering. The chart uses log(1 + hours) to display zero and long durations together.

## Reading the statistics

| Measure | Kolkata area (km²) | NYC elapsed hours |
|---|---:|---:|
| Mean | 1.323 | 111.961 |
| Median | 0.888 | 19.339 |
| Sample variance (squared units) | 2.792 | 331,021.624 |
| Sample standard deviation | 1.671 | 575.345 |
| 25th percentile | 0.438 | 2.917 |
| 75th percentile | 1.615 | 61.467 |
| Interquartile range | 1.176 | 58.550 |
| 95th percentile | 3.156 | 383.295 |
| Skewness | 4.233 | 18.199 |

A DataFrame is a table. A Series is a labelled column. A NumPy array lets you calculate on the underlying values together. In the Kolkata notebook:

1. `areas = wards["area_km2"]` selects one Series. Dividing projected square metres by one million produced this column.
2. `values = areas.to_numpy()` gives the 141 numbers as an array.
3. `values.mean()` divides their sum by their count. The median is halfway through the ordered values. Large wards pull the mean above the median. The mode is the most frequent value, useful for categories such as Water System.
4. `values.var(ddof=1)` sums squared deviations from the mean and divides by n−1. The square root, standard deviation, restores the original unit. Both summaries use sample conventions.
5. `np.percentile(values, [25, 50, 75])` finds the quartiles. Q3 − Q1 is the width of the middle half. Flag values outside Q1 − 1.5 × IQR to Q3 + 1.5 × IQR. Positive skewness signals a longer right tail. A flag asks for review.
6. Feature engineering derives useful inputs, such as weekend from the creation timestamp. Leakage means giving a model information unavailable at prediction time, such as a final status.

## Practice and interviews

- Recompute the Kolkata upper fence from the unrounded quartiles. Check which six wards exceed it. Explain why deleting them changes area coverage.
- Reconcile 8,372 audit records with 8,146 eligible durations. Which rows should still appear in operational counts?
- Explain why a union area differs from the sum, why a median is useful under strong skew, and why two identical minimized records can represent different reports.
