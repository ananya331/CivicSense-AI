"""Run integration tests against a fresh temporary PostgreSQL, never a user database."""

import http.client
import os
import secrets
import socket
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Thread
from unittest.mock import patch

import psycopg
import uvicorn

IMAGE = "postgres:17-alpine@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325"
ROOT = Path(__file__).resolve().parents[1]


def docker(*args: str, **kwargs) -> str:
    return subprocess.check_output(["docker", *args], text=True, **kwargs).strip()


def probe(address):
    start = time.perf_counter()
    connection = http.client.HTTPConnection(*address, timeout=12)
    try:
        connection.request("GET", "/health/ready")
        response = connection.getresponse()
        response.read()
        if response.status != 200:
            raise RuntimeError(f"Readiness HTTP {response.status}")
        return (time.perf_counter() - start) * 1000
    finally:
        connection.close()


def restore_check(container):
    # Only inside this run's disposable tmpfs. No host dump or user database.
    def pg(*args):
        return docker("exec", "-u", "postgres", container, *args)

    pg("pg_dump", "-Fc", "-f", "/var/lib/postgresql/data/test.dump", "civic_test")
    pg("createdb", "restore_check")
    pg(
        "pg_restore",
        "--exit-on-error",
        "-d",
        "restore_check",
        "/var/lib/postgresql/data/test.dump",
    )
    query = "select version_num from alembic_version; select count(*) from accounts;"
    before, after = (
        pg("psql", "-XAt", "-v", "ON_ERROR_STOP=1", "-d", name, "-c", query)
        for name in ("civic_test", "restore_check")
    )
    if not before or before != after:
        raise RuntimeError("Restore mismatch")
    print("Restore version and account count matched", flush=True)


def check_server(url: str, owner_url: str):
    """Use the production entry point on a random loopback port with the restricted login."""
    sys.path.insert(0, str(ROOT))
    with (
        socket.socket() as sock,
        patch.dict(os.environ, CIVICSENSE_ENV="test", CIVICSENSE_DATABASE_URL=url),
    ):
        sock.bind(("127.0.0.1", 8000 if os.getenv("CIVIC_BROWSER") else 0))
        config = uvicorn.Config(
            "backend.main:create_app",
            factory=True,
            access_log=False,
            log_level="warning",
            proxy_headers=False,
        )
        server = uvicorn.Server(config)
        thread = Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        try:
            for _ in range(150):
                if server.started or not thread.is_alive():
                    break
                time.sleep(0.1)
            if not server.started:
                raise RuntimeError("Uvicorn startup failed")
            for path in ["/health/live", "/health/ready", "/openapi.json", "/docs"]:
                connection = http.client.HTTPConnection(*sock.getsockname(), timeout=5)
                try:
                    connection.request("GET", path)
                    response = connection.getresponse()
                    response.read()
                    if response.status != 200:
                        raise RuntimeError(f"{path} failed")
                    print("Uvicorn", path, response.status, flush=True)
                finally:
                    connection.close()
            with ThreadPoolExecutor(max_workers=6) as pool:
                times = sorted(pool.map(probe, [sock.getsockname()] * 60))
            print(f"Readiness 60/60, six clients, p95 {times[56]:.1f} ms", flush=True)
            if os.getenv("CIVIC_BROWSER"):
                if os.getenv("CIVIC_PUBLIC_QA"):
                    for suite in ("browser", "pwa"):
                        subprocess.run(
                            ["node", f"tests/{suite}.mjs"],
                            cwd=ROOT / "frontend",
                            check=True,
                        )
                from uuid import uuid4

                import pyotp
                from sqlalchemy import create_engine
                from sqlalchemy.orm import Session

                from backend.accounts import hasher
                from backend.models import User

                owner = create_engine(owner_url)
                assert owner.url.database == "civic_test"
                secret = pyotp.random_base32()
                password = secrets.token_hex(24)
                email = uuid4().hex + "@example.org"
                with Session(owner) as db:
                    user = User(
                        name="Fixture",
                        role="admin",
                        email=email,
                        password_hash=hasher.hash(password),
                    )
                    db.add(user)
                    db.flush()
                    db.commit()
                owner.dispose()
                from tempfile import TemporaryDirectory

                with (
                    TemporaryDirectory() as folder,
                    patch(
                        "backend.factors.factor_path",
                        return_value=Path(folder) / "test.key",
                    ),
                ):
                    (Path(folder) / "test.key").write_text(secret)
                    subprocess.run(
                        ["node", "tests/auth.mjs", "--flow", "--citizen"],
                        cwd=ROOT / "frontend",
                        check=True,
                        env=dict(
                            os.environ,
                            TEST_LOGIN=email,
                            TEST_PASS=password,
                            TEST_SEED=secret,
                            TEST_PYTHON=sys.executable,
                        ),
                    )
        finally:
            server.should_exit = True
            thread.join(timeout=10)


def main():
    password = secrets.token_hex(32)
    container = docker(
        "run",
        "--rm",
        "-d",
        "--memory=384m",
        "--tmpfs",
        "/var/lib/postgresql/data:rw,size=192m",
        "-p",
        "127.0.0.1::5432",
        "-e",
        "POSTGRES_PASSWORD",
        "-e",
        "POSTGRES_DB=civic_test",
        IMAGE,
        env=dict(os.environ, POSTGRES_PASSWORD=password),
    )
    try:
        port = docker("port", container, "5432/tcp").split(":")[-1]
        dsn = f"postgres:{password}@127.0.0.1:{port}/civic_test"
        for _ in range(60):
            try:
                with psycopg.connect("postgresql://" + dsn, connect_timeout=2) as conn:
                    print(
                        "PostgreSQL",
                        conn.execute("show server_version").fetchone()[0],
                        flush=True,
                    )
                break
            except psycopg.OperationalError:
                time.sleep(0.5)
        else:
            raise RuntimeError("Test PostgreSQL failed to start")
        env = dict(
            os.environ,
            CIVICSENSE_ENV="test",
            CIVICSENSE_DATABASE_URL="postgresql+psycopg://" + dsn,
            CIVICSENSE_RUN_PG="1",
        )

        def run(*args):
            subprocess.run([sys.executable, *args], cwd=ROOT, env=env, check=True)

        run("-m", "alembic", "upgrade", "head")
        run("-m", "alembic", "check")
        runtime = secrets.token_hex(32)
        subprocess.run(
            [sys.executable, "-m", "backend.provision"],
            cwd=ROOT,
            env=dict(env, CIVICSENSE_RUNTIME_PASSWORD=runtime),
            check=True,
        )
        api_url = (
            f"postgresql+psycopg://civic_api:{runtime}@127.0.0.1:{port}/civic_test"
        )
        with psycopg.connect(api_url.replace("+psycopg", "")) as conn:
            for restricted in [
                "has_table_privilege('observations','DELETE')",
                "has_table_privilege('review_links','UPDATE')",
                "has_column_privilege('accounts','last_factor','INSERT')",
                "has_table_privilege('audit_events','DELETE')",
                "has_table_privilege('status_history','UPDATE')",
                "has_column_privilege('accounts','role','UPDATE')",
                "has_column_privilege('accounts','role','INSERT')",
                "has_schema_privilege('public','CREATE')",
            ]:
                if conn.execute("SELECT " + restricted).fetchone()[0]:
                    raise RuntimeError("Excess runtime permissions")
            print("Runtime privilege checks passed", flush=True)
        check_server(api_url, env["CIVICSENSE_DATABASE_URL"])
        restore_check(container)
        subprocess.run(
            [sys.executable, "scripts/test_windows.py"],
            cwd=ROOT,
            check=True,
            env=dict(
                env,
                CIVICSENSE_TEST_OWNER_URL=env["CIVICSENSE_DATABASE_URL"],
                CIVICSENSE_DATABASE_URL=api_url,
            ),
        )
        run("-m", "alembic", "downgrade", "base")
        run("-m", "alembic", "upgrade", "head")
        print("Migration round trip passed")
    finally:
        docker("stop", "-t", "5", container)


if __name__ == "__main__":
    main()
