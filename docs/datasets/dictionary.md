# NYC 311 minimized CSV dictionary, schema 1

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
