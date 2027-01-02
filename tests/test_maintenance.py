"""Synthetic inputs only. No fit or private database required."""

import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from hashlib import sha256

import pytest

from backend.limits import Windows
from ml import preflight, vision_experiment
from scripts.private_backup import copy_store


def test_window_capacity_expiry_and_rejections():
    now = [0]
    windows = Windows(capacity=2, clock=lambda: now[0])
    assert windows.allow("a", 1)
    now[0] = 1
    assert windows.allow("b", 1)
    assert not windows.allow("a", 1)
    assert not windows.allow("c", 1)
    now[0] = 60
    assert windows.allow("c", 1)
    assert not windows.allow("b", 1)
    assert len(windows.hits) == 2


def test_window_concurrency():
    windows = Windows()
    with ThreadPoolExecutor(8) as pool:
        assert sum(pool.map(lambda _: windows.allow("fixture", 6), range(35))) == 6


def test_copy_tracking_database_with_live_wal(tmp_path):
    file = tmp_path / "runs.db"
    out = tmp_path / "restore" / file.name
    with closing(sqlite3.connect(file)) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("CREATE TABLE history (n INTEGER)")
        db.execute("INSERT INTO history VALUES (7)")
        db.commit()
        copy_store(file, out)
        with closing(sqlite3.connect(out)) as copy:
            assert copy.execute("SELECT n FROM history").fetchall() == [(7,)]
        with pytest.raises(FileExistsError):
            copy_store(file, out)


def test_preflight_inputs_and_pins(tmp_path, monkeypatch):
    (tmp_path / "raw").mkdir()
    file = tmp_path / "raw/a.jpg"
    file.write_bytes(b"fixture")
    digest = sha256(b"fixture").hexdigest()
    assert preflight.check_inputs({"a": ("train", digest)}, tmp_path) == 1
    for key, split in [("a", "test"), ("../a", "train")]:
        with pytest.raises(ValueError):
            preflight.check_inputs({key: (split, digest)}, tmp_path)
    file.write_bytes(b"changed")
    with pytest.raises(ValueError):
        preflight.check_inputs({"a": ("validation", digest)}, tmp_path)
    monkeypatch.setattr(preflight, "version", lambda name: "old")
    assert len(preflight.missing_packages("cnn")) == 3


def test_export_guard_and_manifest(tmp_path, monkeypatch):
    monkeypatch.setattr(vision_experiment, "storage", lambda: tmp_path)
    monkeypatch.setattr(
        vision_experiment,
        "inspect_reviews",
        lambda: ({}, {}, {"blockers": ["incomplete"]}),
    )
    with pytest.raises(ValueError):
        vision_experiment.run("cnn", "fixture", export=True)
    assert not list(tmp_path.iterdir())
    data = b"synthetic integrity fixture"
    key = vision_experiment.save_candidate({"model": "fixture"}, data)
    report = json.loads(
        (tmp_path / "experiments" / "candidates" / key / "report.json").read_text()
    )
    assert report["artifact_sha256"] == sha256(data).hexdigest()
    assert report["deployment_approved"] is False
