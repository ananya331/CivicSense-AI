"""Run integration tests against a fresh temporary PostgreSQL, never a user database."""

import http.client
import json
import os
import secrets
import socket
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier, Thread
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


def scale_probe(address):
    """Synchronized synthetic readiness bursts on our own temporary API only."""
    import psutil

    if address[0] != "127.0.0.1":
        raise ValueError("Loopback required")
    process = psutil.Process()
    for size in (10, 25, 50, 100):
        if psutil.virtual_memory().available < 600 * 1024**2:
            print("Scale probe stopped before", size, "for memory headroom")
            break
        barrier = Barrier(size + 1, timeout=15)

        def run_one(_):
            barrier.wait()
            try:
                return probe(address)
            except (RuntimeError, OSError, http.client.HTTPException):
                return None

        with ThreadPoolExecutor(max_workers=size) as pool:
            futures = [pool.submit(run_one, i) for i in range(size)]
            process.cpu_percent()
            start = time.perf_counter()
            barrier.wait()
            results = [f.result() for f in futures]
            elapsed = time.perf_counter() - start
            cpu = process.cpu_percent()
            rss = process.memory_info().rss / 1024**2
        times = sorted(t for t in results if t is not None)
        print(
            f"Readiness burst {len(times)}/{size}, {len(times) / elapsed:.1f} ok/s, "
            f"combined process {cpu:.1f}% CPU, {rss:.1f} MiB RSS",
            flush=True,
        )
        if len(times) != size:
            raise RuntimeError("Readiness failures, stopping scale test")
        print(
            f"mean {sum(times) / size:.1f} ms, p95 {times[(95 * size - 1) // 100]:.1f} ms"
        )


def mixed_probe(address, owner_url):
    """One synthetic citizen across four tabs. No retries or response logging."""
    from datetime import timedelta
    from uuid import uuid4

    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session

    from backend.accounts import digest, hasher
    from backend.models import Login, User, now

    engine = create_engine(owner_url)
    if engine.url.database != "civic_test" or engine.url.host != "127.0.0.1":
        raise ValueError("Disposable loopback database required")
    token = secrets.token_urlsafe(32)
    with Session(engine) as db:
        user = User(
            name="Fixture",
            email=uuid4().hex + "@example.org",
            password_hash=hasher.hash(secrets.token_urlsafe(32)),
        )
        db.add(user)
        db.flush()
        db.add(
            Login(
                user_id=user.id,
                digest=digest(token),
                expires=now() + timedelta(minutes=5),
            )
        )
        db.commit()
    engine.dispose()
    headers = {
        "Origin": "http://127.0.0.1:4317",
        "X-Civic-Request": "1",
        "Content-Type": "application/json",
        "Cookie": "civic_session=" + token,
    }

    def request(task):
        method, path, payload = task
        connection = http.client.HTTPConnection(*address, timeout=12)
        start = time.perf_counter()
        try:
            connection.request(
                method, path, json.dumps(payload) if payload else None, headers
            )
            response = connection.getresponse()
            raw = response.read()
            if response.status != 200:
                raise RuntimeError(f"Mixed {method} failed with HTTP {response.status}")
            return (time.perf_counter() - start) * 1000, json.loads(raw)
        finally:
            connection.close()

    tasks = []
    for _ in range(6):
        payload = dict(
            id=str(uuid4()),
            report=dict(
                category="other",
                description="Synthetic load fixture",
                locality="Fixture",
            ),
        )
        tasks.extend(
            [
                ("POST", "/reports", payload),
                ("GET", "/complaints", None),
                ("GET", "/me", None),
                ("GET", "/auth/session", None),
                ("PATCH", "/me", dict(name="Fixture")),
                ("GET", "/complaints?limit=5", None),
            ]
        )
    with ThreadPoolExecutor(max_workers=4) as pool:
        times = sorted(result[0] for result in pool.map(request, tasks))
    if request(("GET", "/complaints", None))[1]["total"] != 6:
        raise RuntimeError("Unexpected persisted complaint count")
    print(
        f"Mixed 36/36, 24 reads, 12 writes, four clients, p95 {times[34]:.1f} ms",
        flush=True,
    )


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
            if os.getenv("CIVIC_SCALE") == "1":
                scale_probe(sock.getsockname())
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
            mixed_probe(sock.getsockname(), owner_url)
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
