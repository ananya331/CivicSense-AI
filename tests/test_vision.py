"""Offline safety tests with artificial metadata only, never training data."""

import io
import json
import zipfile
from pathlib import Path

import pytest

from ml import road_source as source
from ml.road_audit import partition, summarize


@pytest.mark.parametrize("a,b", [(-1, 3), (0, 8_000_001), (0, source.SIZE + 1), (2, 1)])
def test_boundaries(a, b):
    with pytest.raises(ValueError, match="budget"):
        source.fetch(a, b)


def test_range_required(monkeypatch):
    response = io.BytesIO()
    response.status = 200
    monkeypatch.setattr(source, "urlopen", lambda *args, **kw: response)
    with pytest.raises(ValueError, match="range"):
        source.fetch(0, 2)


def test_original_immutable(tmp_path):
    path = tmp_path / "bytes"
    source.store(path, b"first")
    with pytest.raises(ValueError):
        source.store(path, b"second")
    assert path.read_bytes() == b"first"


@pytest.mark.parametrize(
    "name",
    [
        "../outside",
        "India/test/images/India_000001.jpg",
        "India/train/images/India_000001.jpg",
    ],
)
def test_zip_member_policy(name):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as handle:
        handle.writestr(name, b"integrity test bytes")
    with zipfile.ZipFile(buffer) as handle:
        entry = handle.infolist()[0]
        args = buffer.getvalue(), source.position(entry), entry
        if "/train/" in name:
            assert source.extract(*args) == b"integrity test bytes"
            entry.CRC += 1
        with pytest.raises(ValueError):
            source.extract(*args)


def test_transitive_quarantine_and_exact_match():
    rows = [
        dict(id=str(i), pixel_hash=str(i), dhash=h, block=b)
        for i, (b, h) in enumerate(
            [
                (0, 0),
                (0, 31),
                (3000, 1023),
                (0, 2**64 - 1),
                (3000, 0xAAAAAAAAAAAAAAAA),
                (7500, 0x5555555555555555),
                (4500, 2**64 - 1),
            ]
        )
    ]
    rows[6]["pixel_hash"] = rows[3]["pixel_hash"]
    assert partition(rows) == (1, 2)
    assert all(r["split"] == "quarantine" for r in rows[:3])
    assert rows[3]["split"] == rows[6]["split"] == "train"


def test_no_normal_inference():
    s = summarize([{"boxes": [], "invalid_boxes": 0}])
    assert s["empty"] == 1 and not s["image_support"]


def test_published_totals():
    stats = json.loads(
        (Path(__file__).parents[1] / "docs/vision/summary.json").read_text()
    )
    groups = list(stats["splits"].values())
    assert sum(g["images"] for g in groups) == stats["overall"]["images"] == 600
    for code, count in stats["overall"]["boxes"].items():
        assert count == sum(g["boxes"].get(code, 0) for g in groups)
