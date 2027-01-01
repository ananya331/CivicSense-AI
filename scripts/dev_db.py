"""Dedicated local development cluster. Never removes volumes or containers."""

import json
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4

import psycopg
from test_postgres import IMAGE, ROOT, docker

NAME = "civic-dev-6b"
DATA = NAME + "-data"
home = Path(os.environ["LOCALAPPDATA"]) / "CivicSense-AI"
config = home / "database-6b.json"


def start():
    home.mkdir(exist_ok=True, parents=True)
    if not config.exists():
        if (
            NAME in docker("ps", "-a", "--format", "{{.Names}}").splitlines()
            or DATA in docker("volume", "ls", "--format", "{{.Name}}").splitlines()
        ):
            raise SystemExit("Existing database resources found. Refusing to adopt.")
        with config.open("x") as file:
            json.dump([secrets.token_hex(32), secrets.token_hex(32)], file)
    owner, runtime = json.loads(config.read_text())
    if NAME not in docker("ps", "-a", "--format", "{{.Names}}").splitlines():
        docker(
            "run",
            "-d",
            "--name",
            NAME,
            "--memory=384m",
            "--cpus=1",
            "-v",
            DATA + ":/var/lib/postgresql/data",
            "-p",
            "127.0.0.1::5432",
            "-e",
            "POSTGRES_PASSWORD",
            "-e",
            "POSTGRES_DB=civic_dev",
            IMAGE,
            env=dict(os.environ, POSTGRES_PASSWORD=owner),
        )
    else:
        if docker("inspect", "-f", "{{(index .Mounts 0).Name}}", NAME) != DATA:
            raise SystemExit("Unexpected container")
        docker("start", NAME)
    endpoint = docker("port", NAME, "5432/tcp")
    if not endpoint.startswith("127.0.0.1:") or "\n" in endpoint:
        raise SystemExit("Expected a single loopback binding")

    def url(role, pw):
        return f"postgresql+psycopg://{role}:{pw}@{endpoint}/civic_dev"

    migration = url("postgres", owner)
    for _ in range(60):
        try:
            with psycopg.connect(
                migration.replace("+psycopg", ""), connect_timeout=2
            ) as conn:
                exists = conn.execute(
                    "select 1 from pg_roles where rolname='civic_api'"
                ).fetchone()
            break
        except psycopg.OperationalError:
            time.sleep(0.5)
    else:
        raise SystemExit("Development cluster unavailable")
    env = dict(
        os.environ, CIVICSENSE_DATABASE_URL=migration, CIVICSENSE_ENV="development"
    )

    def run(*args):
        subprocess.run([sys.executable, "-m", *args], env=env, cwd=ROOT, check=True)

    run("alembic", "upgrade", "head")
    if not exists:
        env["CIVICSENSE_RUNTIME_PASSWORD"] = runtime
        run("backend.provision")
        del env["CIVICSENSE_RUNTIME_PASSWORD"]
    if sys.argv[1:] == ["admin"]:
        run("backend.admin")
        return
    env["CIVICSENSE_DATABASE_URL"] = url("civic_api", runtime)
    if sys.argv[1:] == ["check"]:
        check(env["CIVICSENSE_DATABASE_URL"])
    elif not sys.argv[1:]:
        run(
            "uvicorn",
            "backend.main:create_app",
            "--factory",
            "--host",
            "127.0.0.1",
            "--port",
            "8000",
            "--no-proxy-headers",
            "--no-access-log",
        )
    else:
        raise SystemExit("Use check, admin or no argument")


def check(url):
    sys.path.insert(0, str(ROOT))
    from fastapi.testclient import TestClient
    from sqlalchemy import create_engine

    from backend.main import create_app

    email = uuid4().hex + "@example.org"
    password = secrets.token_urlsafe(32)
    mailbox = []
    engine = create_engine(url, pool_pre_ping=True)
    with TestClient(
        create_app(engine, deliver=lambda e, p, c: mailbox.append(c)),
        headers={"Origin": "http://127.0.0.1:5173", "X-Civic-Request": "1"},
    ) as api:
        r = api.post("/auth/register", json={"email": email})
        assert r.status_code == 202, (r.status_code, r.text)
        assert (
            api.post(
                "/auth/verify",
                json={
                    "code": mailbox.pop(),
                    "name": "Persistence fixture",
                    "password": password,
                },
            ).status_code
            == 204
        )
        engine.dispose()
    docker("restart", NAME)
    endpoint = docker("port", NAME, "5432/tcp")
    if not endpoint.startswith("127.0.0.1:") or "\n" in endpoint:
        raise SystemExit("Unexpected binding after restart")
    engine = create_engine(
        engine.url.set(port=int(endpoint.split(":")[1])), pool_pre_ping=True
    )
    with TestClient(
        create_app(engine),
        headers={"Origin": "http://127.0.0.1:5173", "X-Civic-Request": "1"},
    ) as api:
        for _ in range(60):
            if api.get("/health/ready").status_code == 200:
                break
            time.sleep(0.5)
        assert (
            api.post(
                "/auth/login", json={"email": email, "password": password}
            ).status_code
            == 200
        )
        assert api.post("/auth/logout").status_code == 204
        print("Synthetic account verified after database restart")
    engine.dispose()


if __name__ == "__main__":
    start()
