# CivicSense data dictionary

## Kolkata historical ward reference

DataMeet GeoJSON, one Feature per ward identifier. See [source and validation](india.md). No complaint, reporter or outcome fields exist.

| Field | Meaning |
|---|---|
| properties.WARD | Source string, compared numerically for duplicates. Use with city and boundary version, never as a nationwide key. |
| geometry.type | MultiPolygon, allowing multiple pieces of one ward. |
| geometry.coordinates | Polygons containing closed rings of longitude, latitude pairs in CRS84 decimal degrees. Vertices are boundary points, never incident locations. |
| manifest.wards | Count of distinct ward identifiers, 141. |
| manifest.coordinate_pairs | 63,614 stored positions including repeated ring endpoints. |
| manifest.absent_from_1_to_144 | Missing IDs 142, 143 and 144 relative to KMC numbering. |
| manifest.url, sha256, bytes, retrieved_utc | Pinned source, fingerprint, file size and acquisition time. |
| manifest.attribution, license, scope | Credit, reuse terms and usage restriction for this project. |

## NYC 311 minimized CSV dictionary, schema 1 (international benchmark)

One row per unique service request in the selected window. Empty cells represent missing data. All counts refer to the first snapshot of 8,372 rows.

| Column | Type | Meaning and limitations | Empty |
|---|---|---|---:|
| created_date | Local timestamp | NYC creation time, no UTC offset. Use as start of closure interval. | 0 |
| closed_date | Local timestamp | Administrative closure time. Future outcome, exclude from input features. | 223 |
| complaint_type | Category | Source problem label. Street Condition, Sewer or Water System. No resident text. | 0 |
| status | Category | State at retrieval. Exclude from submission-time prediction. | 0 |
| borough | Category | NYC borough, including eight Unspecified values. | 0 |
| lat_grid | Decimal degrees | Latitude rounded to two decimals, increasing north. | 1,143 |
| lon_grid | Decimal degrees | Longitude rounded to two decimals, negative west. | 1,143 |

The API key field unique_key is used only for ordering and duplicate checks. Exact latitude and longitude are rounded in memory. Both output coordinates are blank when either component is missing. There are 7,229 complete coordinate pairs. Rounding limits precision and can create coincident points. It does not guarantee anonymity. Do not publish individual rows, timestamps or map pins. No street addresses, names, narratives or images are requested.
