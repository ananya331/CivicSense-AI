"""Tiny synthetic polygons for offline verification only."""

import hashlib
import io
import json

import pytest

from ml import acquire_india as india


@pytest.fixture
def layer():
    ring = [[88.3, 22.5], [88.4, 22.5], [88.4, 22.6], [88.3, 22.5]]
    return {
        "type": "FeatureCollection",
        "crs": {"properties": {"name": "test:CRS84"}},
        "features": [
            {
                "type": "Feature",
                "properties": {"WARD": "1"},
                "geometry": {"type": "MultiPolygon", "coordinates": [[ring]]},
            }
        ],
    }


def test_snapshot(layer, monkeypatch, tmp_path):
    raw = json.dumps(layer).encode()
    monkeypatch.setattr(india, "storage", lambda: tmp_path)
    monkeypatch.setattr(india, "DIGEST", hashlib.sha256(raw).hexdigest())
    monkeypatch.setattr(india, "urlopen", lambda url, timeout: io.BytesIO(raw))
    folder, stats = india.acquire()
    assert (folder / "kolkata.geojson").read_bytes() == raw
    assert json.loads((folder / "manifest.json").read_text()) == stats
    assert stats["absent_from_1_to_144"] == list(range(2, 145))
    assert stats["coordinate_pairs"] == 4


def test_changed_file(tmp_path, monkeypatch):
    monkeypatch.setattr(india, "storage", lambda: tmp_path)
    monkeypatch.setattr(india, "urlopen", lambda url, timeout: io.BytesIO(b"changed"))
    with pytest.raises(ValueError, match="checksum"):
        india.acquire()
    assert not list(tmp_path.iterdir())


def test_duplicate(layer):
    layer["features"] *= 2
    with pytest.raises(ValueError, match="duplicate"):
        india.inspect_map(layer)


@pytest.mark.parametrize("problem", ["swapped", "unclosed", "wrong_crs", "empty"])
def test_bad_geometry(layer, problem):
    ring = layer["features"][0]["geometry"]["coordinates"][0][0]
    if problem == "swapped":
        ring[1].reverse()
    elif problem == "unclosed":
        ring[-1] = ring[1]
    elif problem == "wrong_crs":
        layer["crs"]["properties"]["name"] = "unknown"
    else:
        layer["features"] = []
    with pytest.raises(ValueError):
        india.inspect_map(layer)
