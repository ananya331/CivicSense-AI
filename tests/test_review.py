"""Synthetic workflow fixtures in pytest scratch only. No dataset labels."""

import json

import pytest

from ml.review import (
    DECISIONS,
    checked,
    database,
    identity,
    latest,
    pending,
    photograph,
    record,
)


@pytest.fixture
def example():
    return dict(
        id="fixture", split="train", boxes=[], jpg="test", xml="test", split_hash="test"
    )


def test_resume_revision_and_alias_isolation(tmp_path, example):
    db = database(tmp_path)
    assert pending([example], latest(db, "fixture-A")) == 0
    record(db, "fixture-A", example, DECISIONS[2], DECISIONS[2], "")
    db.close()
    db = database(tmp_path)
    assert pending([example], latest(db, "fixture-A")) is None
    assert latest(db, "fixture-B") == {}
    record(db, "fixture-A", example, DECISIONS[3], DECISIONS[3], "")
    assert latest(db, "fixture-A") == {"fixture": DECISIONS[3]}
    events = db.execute("SELECT saved_utc,provenance FROM events").fetchall()
    assert len(events) == 2 and events[0][0].endswith("+00:00")
    assert json.loads(events[0][1])["needs_adjudication"]
    db.close()


@pytest.mark.parametrize("split", ["test", "quarantine", "other"])
def test_sealed(tmp_path, example, split):
    example["split"] = split
    db = database(tmp_path)
    with pytest.raises(ValueError):
        photograph(example)
    with pytest.raises(ValueError):
        record(db, "fixture", example, DECISIONS[1], DECISIONS[1], "")
    assert not latest(db, "fixture")
    db.close()


@pytest.mark.parametrize("positive,choice", [(False, 0), (True, 1), (False, 4)])
def test_disagreement(tmp_path, example, positive, choice):
    example["boxes"] = [["D40"]] if positive else []
    db = database(tmp_path)
    with pytest.raises(ValueError):
        record(db, "fixture", example, DECISIONS[2], DECISIONS[choice], " ")
    record(
        db, "fixture", example, DECISIONS[2], DECISIONS[choice], "fixture discrepancy"
    )
    first, details = db.execute("SELECT first_view,provenance FROM events").fetchone()
    assert first == DECISIONS[2] and json.loads(details)["needs_adjudication"]
    db.close()


def test_integrity_failure(tmp_path):
    sample = tmp_path / "file"
    sample.write_bytes(b"changed")
    with pytest.raises(ValueError, match="Checksum"):
        checked(sample, "bad")


def test_invalid_alias():
    with pytest.raises(ValueError):
        identity("../file")
