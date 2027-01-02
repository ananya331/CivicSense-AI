"""Schema tests only. No fitting, network or private corpus."""

import pytest

from backend.contracts import Category
from ml.text_experiment import load_approved, partition


def examples():
    return [
        dict(
            text=f"synthetic {i} {split}",
            language="en",
            category=c.value,
            group=f"fixture-{split}-{i}",
            split=split,
        )
        for i, c in enumerate(Category)
        for split in ("train", "validation")
    ]


def test_partitions():
    train, valid = partition(examples())
    assert len(train) == len(valid) == len(Category)


@pytest.mark.parametrize(
    "change",
    [
        {"status": "closed"},
        {"split": "test"},
        {"group": "fixture-train-0"},
        {"text": " SYNTHETIC   0 train "},
        {"language": "unknown"},
        {"text": ""},
    ],
)
def test_reject(change):
    rows = examples()
    rows[1].update(change)
    with pytest.raises(ValueError):
        partition(rows)


def test_wrong_digest(tmp_path):
    path = tmp_path / "india" / "narratives"
    path.mkdir(parents=True)
    (path / "reviewed.json").write_text("[]")
    with pytest.raises(ValueError, match="Snapshot not approved"):
        load_approved(tmp_path, "0" * 64)
