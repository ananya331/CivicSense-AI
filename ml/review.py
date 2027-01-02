"""Offline human review of train and validation only. Never load held-out rows."""

import argparse
import json
import re
import sqlite3
from collections import Counter
from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path

from PIL import Image

from ml.road_source import SOURCE_HASH, VERSION, folder, sha

DECISIONS = (
    "Pothole present",
    "No visible pothole",
    "Uncertain",
    "Poor image quality",
    "Annotation requires correction",
)
ALLOWED = ("train", "validation")
SUMMARY = Path(__file__).resolve().parents[1] / "docs" / "vision" / "summary.json"


def checked(path, expected):
    content = path.read_bytes()
    if sha(content) != expected:
        raise ValueError(f"Checksum mismatch for {path.name}. Review stopped.")
    return content


def inventory(*, development_only=False):
    root = folder()
    source = json.loads(checked(root / "source.json", SOURCE_HASH))
    files = {r["id"]: r for r in source["files"]}
    if source["version"] != VERSION or len(files) != 600:
        raise ValueError("Wrong snapshot")
    # Hash the original bytes only. Never display test pixels or parse test labels.
    if not development_only:
        for key, record in files.items():
            for suffix in ("jpg", "xml"):
                checked(root / "raw" / f"{key}.{suffix}", record[suffix])
    splits = json.loads(SUMMARY.read_text(encoding="utf8"))["split_sha256"]
    rows = []
    for split in (*ALLOWED, "test", "quarantine"):
        if development_only and split not in ALLOWED:
            continue
        data = checked(root / f"{split}.json", splits[split])
        if split in ALLOWED:
            for row in json.loads(data):
                if row["split"] != split or row["id"] not in files:
                    raise ValueError("Partition mismatch")
                if development_only:
                    key = row["id"]
                    for suffix in ("jpg", "xml"):
                        checked(root / "raw" / f"{key}.{suffix}", files[key][suffix])
                rows.append(
                    {
                        **row,
                        "jpg": files[row["id"]]["jpg"],
                        "xml": files[row["id"]]["xml"],
                        "split_hash": splits[split],
                    }
                )
    if len({r["id"] for r in rows}) != 489 or len(rows) != 489:
        raise ValueError("Review inventory changed")
    return sorted(rows, key=lambda r: (r["split"], sha(r["id"].encode())))


def photograph(row):
    if row["split"] not in ALLOWED:
        raise ValueError("Sealed partition")
    data = checked(folder() / "raw" / (row["id"] + ".jpg"), row["jpg"])
    with Image.open(BytesIO(data), formats=["JPEG"]) as img:
        return img.convert("RGB")


def identity(value):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{2,40}", value):
        raise ValueError(
            "Use a stable 2-40 character reviewer alias (letters, digits, _ or -)."
        )
    return value


def database(directory):
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / "reviews.sqlite3"
    if path.resolve() != path:
        raise ValueError("Redirected review storage")
    db = sqlite3.connect(path)
    db.execute("""CREATE TABLE IF NOT EXISTS events (
        revision INTEGER PRIMARY KEY, reviewer TEXT NOT NULL, image TEXT NOT NULL,
        split TEXT NOT NULL CHECK(split IN ('train','validation')),
        first_view TEXT NOT NULL, decision TEXT NOT NULL, note TEXT NOT NULL,
        saved_utc TEXT NOT NULL, provenance TEXT NOT NULL)""")
    return db


def latest(db, reviewer):
    return {
        key: decision
        for key, decision in db.execute(
            "SELECT image,decision FROM events WHERE reviewer=? ORDER BY revision",
            (reviewer,),
        )
    }


class Conflict(ValueError):
    """Another reviewer session saved this alias and image first."""


def revision(db, reviewer, row):
    return db.execute(
        "SELECT coalesce(max(revision),0) FROM events WHERE reviewer=? AND image=?",
        (reviewer, row["id"]),
    ).fetchone()[0]


def record(db, reviewer, row, first, decision, note, *, expected=None, exclusive=False):
    identity(reviewer)
    if (
        row["split"] not in ALLOWED
        or first not in DECISIONS
        or decision not in DECISIONS
    ):
        raise ValueError("Invalid review")
    note = note.strip()
    source_positive = any(b[0] == "D40" for b in row["boxes"])
    mismatch = decision in DECISIONS[:2] and source_positive != (
        decision == DECISIONS[0]
    )
    if (mismatch or decision == DECISIONS[4]) and not note:
        raise ValueError(
            "Describe the discrepancy without including personal information."
        )
    provenance = dict(
        version=VERSION,
        source_sha256=SOURCE_HASH,
        protocol="blind-then-boxes-v1",
        reviewer_type="self-identified local user",
        source_d40=source_positive,
        needs_adjudication=mismatch or decision not in DECISIONS[:2],
        **{k: row[k] for k in ("jpg", "xml", "split_hash")},
    )
    with db:
        db.execute("BEGIN IMMEDIATE")
        if (
            exclusive
            and db.execute(
                "SELECT 1 FROM events WHERE image=? AND reviewer<>? LIMIT 1",
                (row["id"], reviewer),
            ).fetchone()
        ):
            raise Conflict("Another reviewer saved this image. Restart paired review.")
        if expected is not None and revision(db, reviewer, row) != expected:
            raise Conflict(
                "A newer decision exists. Reload this image before revising."
            )
        db.execute(
            """INSERT INTO events
        (reviewer,image,split,first_view,decision,note,saved_utc,provenance)
        VALUES (?,?,?,?,?,?,?,?)""",
            (
                reviewer,
                row["id"],
                row["split"],
                first,
                decision,
                note,
                datetime.now(UTC).isoformat(),
                json.dumps(provenance),
            ),
        )


def pending(rows, done):
    return next((i for i, r in enumerate(rows) if r["id"] not in done), None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviewer", help="Use the same pseudonym every session")
    parser.add_argument(
        "--verify", action="store_true", help="Read-only checksum check"
    )
    parser.add_argument(
        "--status", action="store_true", help="Print only private progress totals"
    )
    args = parser.parse_args()
    rows = inventory()
    if args.verify:
        print(
            "Verified 600 original pairs and all four partitions.",
            Counter(r["split"] for r in rows),
        )
        return
    reviewer = identity(args.reviewer or input("Reviewer alias: ").strip())
    db = database(folder() / "human-review")
    try:
        if args.status:
            done = latest(db, reviewer)
            print(len(done), "of", len(rows), "reviewed", dict(Counter(done.values())))
        else:
            import tkinter as tk

            from ml.review_ui import Reviewer

            window = tk.Tk()
            Reviewer(window, db, reviewer, rows)
            window.mainloop()
    finally:
        db.close()


if __name__ == "__main__":
    main()
