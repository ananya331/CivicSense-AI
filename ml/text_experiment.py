"""Offline protocol for a future approved, de-identified Indian narrative corpus."""

import argparse
import json
from hashlib import sha256
from unicodedata import normalize

from backend.contracts import Category
from ml.acquire import storage

LANGUAGES = ("en", "hi", "bn", "hinglish")
SCHEMA = {"text", "language", "category", "group", "split"}


def partition(rows):
    parts = {"train": [], "validation": []}
    groups = {}
    seen = set()
    for row in rows:
        if (
            not isinstance(row, dict)
            or set(row) != SCHEMA
            or not all(isinstance(v, str) and v.strip() for v in row.values())
        ):
            raise ValueError(
                "Expected only approved text, category, language, group and split"
            )
        split = row["split"]
        if (
            split not in parts
            or row["category"] not in set(Category)
            or row["language"] not in LANGUAGES
            or len(row["text"]) > 3000
        ):
            raise ValueError("Unsupported record")
        group = row["group"].strip().casefold()
        key = " ".join(normalize("NFKC", row["text"]).casefold().split())
        if key in seen or groups.setdefault(group, split) != split:
            raise ValueError("Duplicate narrative or incident leakage")
        seen.add(key)
        parts[split].append(row)
    if any(
        {row["category"] for row in data} != set(Category) for data in parts.values()
    ):
        raise ValueError("Missing category support")
    return parts["train"], parts["validation"]


def load_approved(root, approved_sha256):
    path = root / "india" / "narratives" / "reviewed.json"
    if path.resolve() != path or path.stat().st_size > 16 * 1024 * 1024:
        raise ValueError("Unexpected training path or size")
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != approved_sha256:
        raise ValueError("Snapshot not approved")
    return partition(json.loads(raw))


def run(approved_sha256):
    train, valid = load_approved(storage(), approved_sha256)
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import classification_report, confusion_matrix
    from sklearn.pipeline import make_pipeline

    # Fit vocabulary, document frequencies and classifier on training text alone.
    pipeline = make_pipeline(
        TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(3, 5),
            sublinear_tf=True,
            max_features=30000,
        ),
        LogisticRegression(class_weight="balanced", max_iter=500, random_state=42),
    )
    pipeline.fit([row["text"] for row in train], [row["category"] for row in train])
    predicted = pipeline.predict([row["text"] for row in valid])
    labels = sorted(c.value for c in Category)
    truth = [row["category"] for row in valid]

    def metrics(indices):
        return classification_report(
            [truth[i] for i in indices],
            [predicted[i] for i in indices],
            labels=labels,
            output_dict=True,
            zero_division=0,
        )

    return dict(
        snapshot=approved_sha256,
        labels=labels,
        confusion=confusion_matrix(truth, predicted, labels=labels).tolist(),
        validation=metrics(range(len(valid))),
        languages={
            lang: metrics(indices)
            for lang in LANGUAGES
            if (
                indices := [i for i, row in enumerate(valid) if row["language"] == lang]
            )
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approved-sha256", required=True)
    print(
        json.dumps(run(parser.parse_args().approved_sha256), allow_nan=False, indent=2)
    )
