"""Synthetic API fixtures only. No network or real complaint data."""

import csv
import hashlib
import io
import json
from urllib.parse import parse_qs, urlparse

import pytest

from ml import acquire as a


@pytest.fixture
def sample():
    return dict(
        unique_key="synthetic",
        created_date=a.START,
        complaint_type="Sewer",
        latitude="40.71234",
        longitude="-73.986",
        status="Open",
        incident_address="must not persist",
    )


def test_query():
    params = parse_qs(urlparse(a.URL).query)
    assert params["$limit"] == ["10000"]
    assert params["$order"] == ["created_date,unique_key"]
    assert "incident_address" not in params["$select"][0]
    assert a.END in params["$where"][0]


def test_roundtrip(monkeypatch, tmp_path, sample):
    monkeypatch.setattr(a, "storage", lambda: tmp_path)
    replies = iter([[{"total": "1"}], [sample]])
    monkeypatch.setattr(a, "fetch", lambda url: next(replies))
    folder, stats = a.acquire()
    path = folder / "requests.csv"
    assert json.loads((folder / "manifest.json").read_text()) == stats
    assert stats["sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert stats["missing"]["closed_date"] == 1
    with path.open(newline="") as stream:
        row = next(csv.DictReader(stream))
    assert set(row) == {*a.FIELDS, "lat_grid", "lon_grid"}
    assert (row["lat_grid"], row["lon_grid"]) == ("40.71", "-73.99")


@pytest.mark.parametrize(
    "changes",
    [
        {"created_date": a.END},
        {"complaint_type": "unsupported"},
        {"latitude": "nan"},
        {"longitude": "-99"},
        {"closed_date": "invalid"},
    ],
)
def test_invalid(sample, changes):
    with pytest.raises(ValueError):
        a.validate([sample | changes], 1)


def test_duplicates_and_truncation(sample):
    with pytest.raises(ValueError, match="duplicate"):
        a.validate([sample, sample], 2)
    with pytest.raises(ValueError, match="truncated"):
        a.validate([sample], 2)


def test_preserve_anomalies(sample):
    sample.pop("latitude")
    rows, stats = a.validate([sample | {"closed_date": "2024-05-31"}], 1)
    assert stats["negative_durations"] == 1
    assert rows[0]["lon_grid"] == ""


def test_oversize(monkeypatch):
    monkeypatch.setattr(a, "MAX_BYTES", 2)
    monkeypatch.setattr(a, "urlopen", lambda url, timeout: io.BytesIO(b"[1]"))
    with pytest.raises(ValueError, match="size"):
        a.fetch(a.URL)


def test_reject_sync(monkeypatch, tmp_path):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "OneDrive"))
    with pytest.raises(ValueError, match="OneDrive"):
        a.storage()
