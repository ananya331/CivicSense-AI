"""Aggregate the private review journal without loading pixels or held-out manifests."""

import json
import sqlite3
from collections import Counter, defaultdict

from ml.review import ALLOWED, DECISIONS, SUMMARY, checked
from ml.road_source import SOURCE_HASH, VERSION, folder, sha


def partitions(root):
    summary = json.loads(SUMMARY.read_bytes())
    if summary["version"] != VERSION or summary["source_sha256"] != SOURCE_HASH:
        raise ValueError("Snapshot mismatch")
    source = json.loads(checked(root / "source.json", SOURCE_HASH))
    hashes = {row["id"]: row["jpg"] for row in source["files"]}
    rows = {}
    seen = set()
    for split in ALLOWED:
        raw = checked(root / f"{split}.json", summary["split_sha256"][split])
        for item in json.loads(raw):
            key = item["id"]
            if item["split"] != split or key in rows or hashes[key] in seen:
                raise ValueError("Split leakage")
            rows[key] = (split, hashes[key])
            seen.add(hashes[key])
    if Counter(s for s, _ in rows.values()) != {"train": 390, "validation": 99}:
        raise ValueError("Unexpected partition sizes")
    return rows


def snapshot(db, rows):
    votes = defaultdict(set)
    for key, split, decision in db.execute("""
        WITH ranked AS (
          SELECT image, split, decision,
          row_number() OVER (PARTITION BY image, reviewer ORDER BY revision DESC) AS position
          FROM events
        )
        SELECT image, split, decision FROM ranked WHERE position=1
    """):
        if key not in rows or rows[key][0] != split or decision not in DECISIONS:
            raise ValueError("Unexpected review event")
        votes[key].add(decision)
    counts = {s: Counter() for s in ALLOWED}
    labels = {}
    for key, (split, _) in rows.items():
        choices = votes[key]
        state = (
            next(iter(choices))
            if len(choices) == 1
            else "conflict"
            if choices
            else "pending"
        )
        counts[split][state] += 1
        if state in DECISIONS[:2]:
            labels[key] = int(state == DECISIONS[0])
    blockers = []
    for split, totals in counts.items():
        if totals["pending"] or totals["conflict"]:
            blockers.append(f"{split}: incomplete or conflicting review")
        if not all(totals[d] for d in DECISIONS[:2]):
            blockers.append(f"{split}: missing binary class")
    fingerprint = sha(
        json.dumps(sorted((k, *rows[k], v) for k, v in labels.items())).encode()
    )
    return labels, dict(
        support={
            split: dict(
                reviewed=sum(totals.values()) - totals["pending"],
                usable=sum(totals[d] for d in DECISIONS[:2]),
                positive_fraction=(
                    totals[DECISIONS[0]] / sum(totals[d] for d in DECISIONS[:2])
                    if any(totals[d] for d in DECISIONS[:2])
                    else None
                ),
            )
            for split, totals in counts.items()
        },
        version=VERSION,
        counts=counts,
        labels_sha256=fingerprint,
        blockers=blockers,
        requires_human_approval=True,
    )


def inspect_reviews():
    root = folder()
    rows = partitions(root)
    path = root / "human-review" / "reviews.sqlite3"
    if path.resolve() != path:
        raise ValueError("Redirected journal")
    db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    try:
        labels, report = snapshot(db, rows)
        return rows, labels, report
    finally:
        db.close()


if __name__ == "__main__":
    print(json.dumps(inspect_reviews()[2], indent=2, sort_keys=True))
