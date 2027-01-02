"""Local Windows recovery drill. Requires separately verified protected storage."""

import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from datetime import datetime
from pathlib import Path

from scripts.backup_reviews import snapshot

ROOT = Path(__file__).resolve().parents[1]
LOCAL = Path(os.environ["LOCALAPPDATA"])
BASE = LOCAL / "CivicSense-AI"
TARGET = LOCAL / "CivicSense-AI-Backups"
JOURNAL = Path("india/vision/rdd2022-v1-india-600/human-review/reviews.sqlite3")
NAME = "civic-dev-6b"


def run(*cmd, **kwargs):
    return (
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, cwd=ROOT, **kwargs)
        .stdout.decode()
        .strip()
    )


def sha(file):
    with file.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def put(src, dst):
    if src.is_symlink() or src.is_junction():
        raise ValueError("Redirected file")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    if sha(src) != sha(dst):
        raise ValueError("Copy mismatch")


def copy_store(source, dest):
    """Capture committed pages, including a live MLflow WAL, without copying sidecars."""
    if source.resolve() != source or not source.is_file():
        raise ValueError("Unexpected storage path")
    if source.name.endswith(("-wal", "-shm", "-journal")) and source.with_name(
        source.name.rsplit("-", 1)[0]
    ).suffix in {".db", ".sqlite", ".sqlite3"}:
        return
    if source.suffix not in {".db", ".sqlite", ".sqlite3"}:
        put(source, dest)
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.touch(exist_ok=False)
    with (
        closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as src,
        closing(sqlite3.connect(dest)) as dst,
    ):
        src.backup(dst)
        if dst.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise ValueError("Database copy failed")


def pg(path):
    image = run("docker", "inspect", "-f", "{{.Config.Image}}", NAME)
    if (
        run("docker", "inspect", "-f", "{{(index .Mounts 0).Name}}", NAME)
        != NAME + "-data"
    ):
        raise ValueError("Unexpected volume")
    ports = json.loads(
        run("docker", "inspect", "-f", "{{json .HostConfig.PortBindings}}", NAME)
    )
    if set(ports) != {"5432/tcp"} or any(
        x["HostIp"] != "127.0.0.1" for x in ports["5432/tcp"]
    ):
        raise ValueError("Loopback only")
    stopped = run("docker", "inspect", "-f", "{{.State.Running}}", NAME) == "false"

    def ready(cid):
        for _ in range(45):
            if not subprocess.run(
                ["docker", "exec", cid, "pg_isready", "-U", "postgres"],
                capture_output=True,
            ).returncode:
                return
            time.sleep(1)
        raise TimeoutError("PostgreSQL unavailable")

    def counts(cid, db):
        prefix = [
            "docker",
            "exec",
            "-u",
            "postgres",
            cid,
            "psql",
            "-XAt",
            "-v",
            "ON_ERROR_STOP=1",
            "-d",
            db,
            "-c",
        ]
        tables = run(
            *prefix,
            "select tablename from pg_tables where schemaname='public' order by 1",
        ).splitlines()
        if not tables or not all(t.isidentifier() and t.isascii() for t in tables):
            raise ValueError("Unexpected table names")
        return run(
            *prefix,
            " UNION ALL ".join(
                f"""SELECT '{t}',count(*) FROM public."{t}" """ for t in tables
            )
            + " ORDER BY 1",
        ), run(*prefix, "SELECT version_num FROM alembic_version")

    if stopped:
        run("docker", "start", NAME)
    try:
        ready(NAME)
        before = counts(NAME, "civic_dev")
        with path.open("xb") as f:
            subprocess.run(
                [
                    "docker",
                    "exec",
                    "-u",
                    "postgres",
                    NAME,
                    "pg_dump",
                    "-Fc",
                    "civic_dev",
                ],
                stdout=f,
                check=True,
            )
    finally:
        if stopped:
            run("docker", "stop", NAME)
    cid = run(
        "docker",
        "run",
        "-d",
        "--rm",
        "--network",
        "none",
        "--tmpfs",
        "/var/lib/postgresql/data",
        "-e",
        "POSTGRES_HOST_AUTH_METHOD=trust",
        image,
        "-c",
        "listen_addresses=",
    )
    try:
        ready(cid)
        with path.open("rb") as f:
            run(
                "docker",
                "exec",
                "-i",
                "-u",
                "postgres",
                cid,
                "pg_restore",
                "--no-owner",
                "--no-acl",
                "--exit-on-error",
                "-d",
                "postgres",
                stdin=f,
            )
        if before != counts(cid, "postgres"):
            raise ValueError("PostgreSQL restore mismatch or concurrent changes")
        print(
            "PostgreSQL verified tables",
            len(before[0].splitlines()),
            "revision",
            before[1],
        )
    finally:
        run("docker", "stop", cid)


def backup(*, rebuild=True):
    if (
        TARGET.resolve() != TARGET
        or TARGET.drive.upper() != "C:"
        or not TARGET.is_dir()
        or any(
            TARGET.is_relative_to(Path(v).resolve())
            for k, v in os.environ.items()
            if k.lower().startswith("onedrive") and v
        )
    ):
        raise ValueError("Check destination")
    root = TARGET / datetime.now().strftime("%Y%m%d-%H%M%S")
    root.mkdir()
    print("Snapshot", root, flush=True)
    out = root / "files"
    out.mkdir()
    run("git", "bundle", "create", out / "source.bundle", "--all")
    run("git", "bundle", "verify", out / "source.bundle")
    (out / "status.txt").write_text(
        run("git", "status", "--porcelain=v1"), encoding="utf8"
    )
    for item in run(
        "git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"
    ).split(chr(0)):
        if item and (ROOT / item).is_file():
            put(ROOT / item, out / "workspace" / item)
    for file in [
        *ROOT.glob("CivicSense_AI_*.pdf"),
        *ROOT.glob(".env*"),
        *ROOT.glob("frontend/.env*"),
        *ROOT.glob("backend/.env*"),
    ]:
        if file.is_file():
            put(file, out / "workspace" / file.relative_to(ROOT))
    for file in (BASE / "data").rglob("*"):
        if file.is_file() and file != BASE / "data" / JOURNAL:
            copy_store(file, out / "local" / file.relative_to(BASE))
    for name in ("database-6b.json", "blocked.sha256"):
        if (BASE / name).is_file():
            put(BASE / name, out / "local" / name)
    db = out / "local/data" / JOURNAL
    db.parent.mkdir(exist_ok=True, parents=True)
    print("Verified review events", snapshot(BASE / "data" / JOURNAL, db), flush=True)
    pg(out / "civic.dump")
    hashes = {str(p.relative_to(out)): sha(p) for p in out.rglob("*") if p.is_file()}
    (root / "sha256.json").write_text(json.dumps(hashes, indent=2), encoding="utf8")
    restore = root / "rehearsal"
    shutil.copytree(out, restore)
    for name, digest in hashes.items():
        if sha(restore / name) != digest:
            raise ValueError("Restoration mismatch")
    run("git", "clone", "--quiet", restore / "source.bundle", root / "git-check")
    run("git", "-C", root / "git-check", "fsck", "--full")
    if run("git", "-C", root / "git-check", "rev-parse", "HEAD") != run(
        "git", "rev-parse", "HEAD"
    ):
        raise ValueError("HEAD mismatch")
    with sqlite3.connect(
        (restore / "local/data" / JOURNAL).as_uri() + "?mode=ro", uri=True
    ) as restored:
        if restored.execute("pragma integrity_check").fetchone() != ("ok",):
            raise ValueError("Restored journal integrity")
        print(
            "Distinct reviewed",
            restored.execute("select count(distinct image) from events").fetchone()[0],
        )
    py = BASE / "guide-tools/Scripts/python.exe"
    if rebuild:
        run(py, restore / "workspace/docs/study/build.py")
    run(
        py,
        "-I",
        "-c",
        "import pymupdf,sys; docs=[pymupdf.open(x) for x in sys.argv[1:]]; sys.exit(0 if len(docs)==2 and all(len(d)>0 for d in docs) else 1)",
        *out.glob("workspace/CivicSense_AI_*.pdf"),
    )
    (root / "VERIFIED.txt").write_text(
        f"{len(hashes)} verified files. HEAD " + run("git", "rev-parse", "HEAD")
    )
    print("Verified", len(hashes), "files")
    return root


if __name__ == "__main__":
    try:
        backup()
    except Exception as error:
        print("Recovery verification failed:", type(error).__name__, file=sys.stderr)
        raise
