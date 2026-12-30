"""Synthetic tests of M3 logic. Real snapshots are checked separately at runtime."""

import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import Polygon, box

from ml import eda
from ml.geography import check_wards


def test_digest(monkeypatch, tmp_path):
    monkeypatch.setattr(eda, "storage", lambda: tmp_path)
    monkeypatch.setitem(eda.INPUTS, "test", ("example", "bad"))
    (tmp_path / "example").write_bytes(b"changed")
    with pytest.raises(ValueError, match="snapshot"):
        eda.source("test")


def test_tukey():
    s = eda.describe(pd.Series([1, 2, 3, 4, 100, None]))
    assert s["iqr"] == 2 and s["above"] == 1 and s["median"] == 3


def sample():
    return pd.DataFrame(
        dict(
            created_date=["2024-06-01T12:00:00"] * 5,
            closed_date=[
                "2024-06-01T13:00:00",
                None,
                "2024-06-01T11:00:00",
                "2024-06-02",
                "2024-06-01T13:00:00",
            ],
            status=["Closed", "Open", "Closed", "Started", "Closed"],
            complaint_type=["Sewer"] * 5,
            borough=["Queens"] * 5,
            lat_grid=[40.7, None, 40.7, 40.7, 40.7],
            lon_grid=[-74.0] * 5,
        )
    )


def test_task_masks_and_leakage():
    raw = sample()
    original = raw.copy()
    a, c, s = eda.clean_nyc(raw)
    pd.testing.assert_frame_equal(raw, original)
    assert len(a) == 5 and len(s) == 4 and len(c) == 2
    assert a.negative.sum() == 1 and a.inconsistent.sum() == 1
    assert a.same_visible_fields.sum() == 2 and c.hours.tolist() == [1, 1]
    assert list(c) == ["borough", "hour", "weekday", "weekend", "hours"]
    assert c.weekend.all() and c.hour.eq(12).all()


def test_invalid_dates():
    raw = sample()
    raw.loc[0, "created_date"] = "invalid"
    with pytest.raises(ValueError):
        eda.clean_nyc(raw)


def test_privacy_threshold():
    points = pd.DataFrame(
        {"lat_grid": [40.7] * 10 + [40.8] * 9, "lon_grid": [-74.0] * 19}
    )
    assert eda.grid_counts(points).reports.tolist() == [10]


def frame(geoms):
    return gpd.GeoDataFrame(
        {"WARD": range(1, len(geoms) + 1)}, geometry=geoms, crs=4326
    )


def test_touching_and_overlap():
    wards = frame(
        [
            box(88.3, 22.5, 88.4, 22.6),
            box(88.4, 22.5, 88.5, 22.6),
            box(88.32, 22.51, 88.33, 22.52),
        ]
    )
    output, stats, pairs = check_wards(wards)
    assert output.crs.to_epsg() == 32645 and wards.crs.to_epsg() == 4326
    assert len(pairs) == 1 and stats["sum_km2"] > stats["union_km2"]
    assert 144 in stats["missing"]


def test_invalid_ring_repaired_on_copy():
    original = frame(
        [Polygon([(88.3, 22.5), (88.4, 22.6), (88.4, 22.5), (88.3, 22.6)])]
    )
    out, stats, _ = check_wards(original)
    assert (
        not original.is_valid.all()
        and out.is_valid.all()
        and stats["invalid_ids"] == [1]
    )


def test_duplicate_ward():
    data = frame([box(88.3, 22.5, 88.4, 22.6)] * 2)
    data["WARD"] = 1
    with pytest.raises(ValueError, match="Duplicate"):
        check_wards(data)
