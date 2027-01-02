import sqlite3
from contextlib import closing

import pytest

from scripts.backup_reviews import snapshot


def test_journal_snapshot(tmp_path):
    src = tmp_path / "sample.sqlite"
    dst = tmp_path / "copy.sqlite"
    with closing(sqlite3.connect(src)) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("CREATE TABLE events(revision INTEGER PRIMARY KEY, decision TEXT)")
        db.executemany("INSERT INTO events VALUES (?,?)", [(1, "a"), (2, "b")])
        db.commit()
        assert snapshot(src, dst) == 2
        with pytest.raises(FileExistsError):
            snapshot(src, dst)
        assert db.execute("SELECT count(*) FROM events").fetchone() == (2,)


def test_absent_journal(tmp_path):
    with pytest.raises(sqlite3.OperationalError):
        snapshot(tmp_path / "missing", tmp_path / "new")
    assert not (tmp_path / "new").exists()
