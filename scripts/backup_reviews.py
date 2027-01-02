"""Copy a paused review journal to an operator-confirmed encrypted directory."""

import os
import sqlite3
import sys
from contextlib import closing
from pathlib import Path


def snapshot(source: Path, target: Path) -> int:
    with closing(
        sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)
    ) as db:
        db.execute("BEGIN")
        query = "SELECT * FROM events ORDER BY revision"
        expected = db.execute(query).fetchall()
        target.touch(exist_ok=False)
        with closing(sqlite3.connect(target)) as copy:
            db.backup(copy)
        with closing(sqlite3.connect(":memory:")) as restored:
            with closing(
                sqlite3.connect(target.as_uri() + "?mode=ro", uri=True)
            ) as saved:
                saved.backup(restored)
            if restored.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise ValueError("Restore integrity failed")
            if restored.execute(query).fetchall() != expected:
                raise ValueError("Restore journal mismatch")
        return len(expected)


def main():
    root = Path(os.environ["LOCALAPPDATA"]) / "CivicSense-AI"
    source = (
        root / "data/india/vision/rdd2022-v1-india-600/human-review/reviews.sqlite3"
    )
    folder = Path(sys.argv[1]).resolve(strict=True)
    excluded = [root, Path(__file__).resolve().parents[1]]
    excluded.extend(
        Path(v) for k, v in os.environ.items() if k.lower().startswith("onedrive") and v
    )
    if not folder.is_dir() or any(folder.is_relative_to(p.resolve()) for p in excluded):
        raise SystemExit("Choose a separate encrypted directory outside sync")
    if (
        input("Confirm authorized encrypted offline storage by typing ENCRYPTED: ")
        != "ENCRYPTED"
    ):
        raise SystemExit("Backup cancelled")
    print(
        "Verified event rows including revisions",
        snapshot(source, folder / "reviews.sqlite3"),
    )


if __name__ == "__main__":
    main()
