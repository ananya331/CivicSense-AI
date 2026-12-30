"""Pure transformations. Original input files and dataframes are never edited."""

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from ml.acquire import storage
from ml.acquire_india import DIGEST

NYC_HASH = "f1c1687a9a2f91d93cc47e5950a98960b1d9a05dfb951642c555d8ea5261b9c0"
INPUTS = {
    "kolkata": ("india/kolkata/raw/20261230T114040348591Z/kolkata.geojson", DIGEST),
    "nyc": ("raw/20261230T112330988805Z/requests.csv", NYC_HASH),
}
FEATURES = ["borough", "hour", "weekday", "weekend"]


def checksum(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source(city):
    relative, digest = INPUTS[city]
    path = storage() / relative
    if checksum(path) != digest:
        raise ValueError(
            f"Unexpected {city} snapshot. Check provenance before continuing."
        )
    return path


def describe(series):
    values = series.dropna()
    if values.empty:
        raise ValueError("No observations")
    q1, median, q3 = np.percentile(values.to_numpy(), [25, 50, 75])
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return dict(
        count=len(values),
        mean=values.mean(),
        median=median,
        variance=values.var(ddof=1),
        std=values.std(ddof=1),
        skew=values.skew(),
        minimum=values.min(),
        p25=q1,
        p75=q3,
        p95=values.quantile(0.95),
        maximum=values.max(),
        iqr=iqr,
        lower=lo,
        upper=hi,
        below=int((values < lo).sum()),
        above=int((values > hi).sum()),
    )


def clean_nyc(raw):
    audit = raw.copy()
    audit["same_visible_fields"] = raw.duplicated(keep=False)
    for col in ["created_date", "closed_date"]:
        audit[col] = pd.to_datetime(
            raw[col], format="ISO8601", errors="raise"
        ).dt.tz_localize("America/New_York")
    if audit.created_date.isna().any():
        raise ValueError("Missing submission timestamp")
    for col in ["lat_grid", "lon_grid"]:
        audit[col] = pd.to_numeric(raw[col], errors="raise")
    for col in ["complaint_type", "status", "borough"]:
        audit[col] = raw[col].astype("category")
    created = audit.created_date.dt
    audit["hour"] = created.hour
    audit["weekday"] = created.dayofweek
    audit["weekend"] = audit.weekday >= 5
    audit["day"] = created.date
    audit["hours"] = (audit.closed_date - audit.created_date).dt.total_seconds() / 3600
    audit["inconsistent"] = audit.status.eq("Closed") != audit.closed_date.notna()
    audit["negative"] = audit.hours.lt(0)
    eligible = audit.status.eq("Closed") & audit.hours.ge(0)
    # Keep an explicit feature allowlist. hours is the target only.
    closure = audit.loc[eligible, [*FEATURES, "hours"]].copy()
    spatial = audit.dropna(subset=["lat_grid", "lon_grid"])[
        ["lat_grid", "lon_grid", "complaint_type"]
    ].copy()
    return audit, closure, spatial


def grid_counts(spatial, minimum=10):
    # Aggregate rounded coordinates into 0.05 degree cells before plotting.
    cells = np.floor(spatial[["lon_grid", "lat_grid"]].round(2) * 100 + 0.5) // 5
    counts = cells.value_counts().rename("reports").reset_index()
    return counts[counts.reports >= minimum].copy()
