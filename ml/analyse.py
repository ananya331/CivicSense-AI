"""Build separate reproducible local M3 datasets and aggregate reports."""

import json
from datetime import UTC, datetime
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd

from ml.acquire import storage
from ml.eda import INPUTS, checksum, clean_nyc, describe, grid_counts, source
from ml.figures import kolkata_chart, nyc_chart
from ml.geography import check_wards

DOCS = Path(__file__).resolve().parents[1] / "docs" / "analysis"


def benchmark(raw):
    audit, closure, spatial = clean_nyc(raw)
    grid = grid_counts(spatial)
    flags = audit.negative | audit.inconsistent
    stats = dict(
        rows=len(raw),
        missing=raw.isna().sum().to_dict(),
        duplicate_excess=int(raw.duplicated().sum()),
        matching_rows=int(audit.same_visible_fields.sum()),
        negative=int(audit.negative.sum()),
        inconsistent=int(audit.inconsistent.sum()),
        negative_hours=audit.loc[audit.negative, "hours"].tolist(),
        anomalies=audit.loc[flags, "status"].value_counts().to_dict(),
        status=audit.status.value_counts().to_dict(),
        category=audit.complaint_type.value_counts().to_dict(),
        day_counts={str(day): len(group) for day, group in audit.groupby("day")},
        peak_hour=int(audit.hour.mode().iloc[0]),
        median_hours_by_category=audit.loc[closure.index]
        .groupby("complaint_type", observed=True)
        .hours.median()
        .to_dict(),
        hour_duration_pearson=closure.hour.corr(closure.hours),
        durations=describe(closure.hours),
        spatial_rows=len(spatial),
        visible_grid_cells=len(grid),
        visible_grid_reports=int(grid.reports.sum()),
    )
    return audit, closure, spatial, grid, stats


def save(folder, city, stats, figure):
    files = {p.name: checksum(p) for p in folder.iterdir()}
    meta = dict(
        source=INPUTS[city][0],
        sha256=INPUTS[city][1],
        outputs=files,
        created_utc=datetime.now(UTC).isoformat(),
        stats=stats,
    )
    (folder / "manifest.json").write_text(
        json.dumps(meta, indent=2, allow_nan=False), encoding="utf8"
    )
    (DOCS / f"{city}.json").write_text(
        json.dumps(stats, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )
    figure.savefig(DOCS / f"{city}.png", dpi=165, facecolor=figure.get_facecolor())
    plt.close(figure)


def main():
    original = source("kolkata")
    raw = pd.read_csv(source("nyc"))
    wards, stats, pairs = check_wards(gpd.read_file(original))
    audit, closure, spatial, grid, ny_stats = benchmark(raw)
    root = storage()
    out = root / "processed" / datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    if out.resolve() != out or out.is_relative_to(DOCS.parents[1]):
        raise ValueError("Refusing redirected or in-repository output")
    DOCS.mkdir(parents=True, exist_ok=True)
    india = out / "india_kolkata"
    ny = out / "international_nyc"
    india.mkdir(parents=True)
    ny.mkdir()
    wards.to_file(
        india / "historical_wards.gpkg", layer="wards", driver="GPKG", index=False
    )
    wards.drop(columns="geometry").to_csv(india / "areas.csv", index=False)
    pd.DataFrame(pairs, columns=["first", "second", "intersection_m2"]).to_csv(
        india / "overlaps.csv", index=False
    )
    (india / "CREDIT.txt").write_text(
        "Adapted from DataMeet Trust Pune chapter, CC BY-SA 2.5 India, https://creativecommons.org/licenses/by-sa/2.5/in/ . Historical boundaries only. Projected to EPSG:32645 and checked for validity.",
        encoding="utf8",
    )
    save(india, "kolkata", stats, kolkata_chart(wards))
    for name, df in [("audit", audit), ("closure", closure), ("spatial", spatial)]:
        df.to_csv(ny / f"{name}.csv", index=False)
    save(ny, "nyc", ny_stats, nyc_chart(audit, closure, grid))
    print(out)


if __name__ == "__main__":
    main()
