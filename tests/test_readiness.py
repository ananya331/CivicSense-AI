"""Synthetic fixtures only."""

import sqlite3

import pytest

from ml.evaluation import drift, evaluate
from ml.readiness import snapshot
from ml.vision_experiment import authorize


def journal():
    db = sqlite3.connect(":memory:")
    db.execute(
        "create table events(image,split,reviewer,decision,revision integer primary key)"
    )
    return db


def test_revision_conflict_and_exclusion():
    db = journal()
    rows = {"a": ("train", "a"), "b": ("validation", "b")}
    db.executemany(
        "insert into events values(?,?,?,?,NULL)",
        [
            ("a", "train", "one", "Uncertain"),
            ("a", "train", "one", "Pothole present"),
            ("b", "validation", "one", "Poor image quality"),
        ],
    )
    labels, report = snapshot(db, rows)
    assert labels == {"a": 1}
    with pytest.raises(ValueError):
        authorize(report, report["labels_sha256"])
    db.execute("insert into events values('a','train','two','No visible pothole',NULL)")
    labels, other = snapshot(db, rows)
    assert not labels and other["counts"]["train"]["conflict"] == 1
    assert other["labels_sha256"] != report["labels_sha256"]
    db.close()


@pytest.mark.parametrize("split", ["test", "quarantine", "validation"])
def test_invalid_split(split):
    db = journal()
    db.execute(
        "insert into events values('a',?,'one','Pothole present',NULL)", (split,)
    )
    with pytest.raises(ValueError):
        snapshot(db, {"a": ("train", "a")})
    db.close()


def test_mismatched_digest():
    with pytest.raises(ValueError):
        authorize({"blockers": [], "labels_sha256": "new"}, "old")


def test_metrics():
    m = evaluate([1, 0, 1, 0], [0.9, 0.7, 0.4, 0.1])
    assert m["confusion"] == [[1, 1], [1, 1]]
    assert m["f1"] == m["precision"] == m["recall"] == 0.5
    assert m["average_precision"] == pytest.approx(5 / 6)
    tied = evaluate([1, 0], [0.0, 0.0])
    assert tied["average_precision"] == 0.5 and tied["precision"] is None
    assert tied["brier"] == 0.5
    for scores in ([0.0], [0.0, float("nan")], [0.0, 1.1]):
        with pytest.raises(ValueError):
            evaluate([0, 1], scores)


def test_drift():
    assert drift([1, 2], [2, 4]) == 0
    assert drift([1, 0], [0, 1]) == 1
    with pytest.raises(ValueError):
        drift([0], [1])
