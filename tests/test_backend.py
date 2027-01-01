"""Synthetic accounts and reports only. Never connect to the reviewer."""

import os
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from io import BytesIO
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine, select, update
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool, StaticPool

from backend.accounts import digest
from backend.database import configured_engine
from backend.main import create_app
from backend.models import Base, Login, User, now


@pytest.fixture
def client():
    if os.getenv("CIVICSENSE_RUN_PG") == "1":
        engine = configured_engine()
        assert (
            engine.url.database == "civic_test"
            and os.environ["CIVICSENSE_ENV"] == "test"
        )
    else:
        engine = create_engine(
            "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
        )
        Base.metadata.create_all(engine)
    with TestClient(create_app(engine, legacy=True)) as api:
        yield api
    engine.dispose()


def identity():
    return {"email": f"{uuid4().hex}@example.org", "password": uuid4().hex}


def fixture_writer(api):
    if api.app.state.engine.dialect.name == "sqlite":
        return api.app.state.engine
    owner = create_engine(os.environ["CIVICSENSE_TEST_OWNER_URL"], poolclass=NullPool)
    assert (
        owner.url.database == "civic_test"
        and owner.url.host == "127.0.0.1"
        and owner.url.port == api.app.state.engine.url.port
    )
    return owner


def account(api, admin=False):
    credentials = identity()
    result = api.post("/auth/register", json=dict(credentials, name="পরীক্ষা"))
    assert result.status_code == 201, result.text
    if admin:
        with Session(fixture_writer(api)) as db:
            db.execute(
                update(User)
                .where(User.email == credentials["email"])
                .values(role="admin")
            )
            db.commit()
    response = api.post("/auth/login", json=credentials)
    assert response.status_code == 200, response.text
    return {"Authorization": "Bearer " + response.json()["access_token"]}


REPORT = dict(
    category="pothole",
    description="Synthetic test only सड़क রাস্তা sadak kharab",
    locality="Test",
    ward="144",
    pin="700001",
)


def submit(api, headers):
    result = api.post("/complaints", headers=headers, json=REPORT)
    assert result.status_code == 201, result.text
    return "/complaints/" + result.json()["id"]


def test_health_contract(client):
    for path in ("live", "ready"):
        assert client.get("/health/" + path).status_code == 200
    assert "/complaints/{case_id}/status" in client.get("/openapi.json").json()["paths"]
    assert "garbage" in client.get("/categories").json()
    assert client.get("/complaints").status_code == 401


def test_register(client):
    creds = identity()
    body = dict(creds, name="A")
    assert (
        client.post("/auth/register", json=dict(body, role="admin")).status_code == 422
    )
    result = client.post("/auth/register", json=body)
    assert result.json()["role"] == "citizen"
    assert "password" not in result.text
    assert client.post("/auth/register", json=body).status_code == 409
    with Session(client.app.state.engine) as db:
        stored = db.scalar(select(User).where(User.email == creds["email"]))
        assert (
            stored.password_hash.startswith("$argon2id$")
            and creds["password"] not in stored.password_hash
        )
    assert (
        client.post("/auth/login", json=dict(creds, password=uuid4().hex)).status_code
        == 401
    )


def test_profile_logout(client):
    headers = account(client)
    assert (
        client.patch(
            "/me", headers=headers, json={"role": "admin", "name": "X"}
        ).status_code
        == 422
    )
    assert (
        client.patch("/me", headers=headers, json={"name": "নাম"}).json()["name"] == "নাম"
    )
    assert client.get("/me", headers=headers).headers["cache-control"] == "no-store"
    assert client.post("/auth/logout", headers=headers).status_code == 204
    assert client.get("/me", headers=headers).status_code == 401


def test_expiry(client):
    headers = account(client)
    raw = headers["Authorization"].split()[1]
    with Session(fixture_writer(client)) as db:
        assert db.get(Login, raw) is None
        db.get(Login, digest(raw)).expires = now() - timedelta(seconds=1)
        db.commit()
    assert client.get("/me", headers=headers).status_code == 401


def test_no_leak_or_flood(client):
    response = client.post(
        "/auth/login", json={"email": "bad", "password": "DO_NOT_ECHO"}
    )
    assert response.status_code == 422 and "DO_NOT_ECHO" not in response.text
    for _ in range(12):
        response = client.post("/auth/login", json={})
    assert response.status_code == 429
    assert (
        client.post(
            "/complaints",
            content=b"x" * 33000,
            headers={"content-type": "application/json"},
        ).status_code
        == 413
    )


def test_private_scope(client):
    first, second = account(client), account(client)
    path = submit(client, first)
    for suffix in ("", "/history", "/photo"):
        assert client.get(path + suffix, headers=second).status_code == 404
    assert client.get("/complaints", headers=second).json()["total"] == 0
    assert (
        client.patch(
            path + "/status", headers=first, json={"status": "resolved"}
        ).status_code
        == 403
    )
    assert client.get("/admin/audit", headers=first).status_code == 403


def test_workflow(client):
    owner, admin = account(client), account(client, True)
    path = submit(client, owner)
    assert (
        client.get(path, headers=admin).json()["description"] == REPORT["description"]
    )
    for stage, status in [
        ("resolved", 409),
        ("in_review", 200),
        ("in_review", 409),
        ("rejected", 422),
        ("resolved", 200),
        ("in_review", 409),
    ]:
        assert (
            client.patch(
                path + "/status", headers=admin, json={"status": stage}
            ).status_code
            == status
        )
    events = client.get(path + "/history", headers=owner).json()
    assert [e["status"] for e in events] == ["submitted", "in_review", "resolved"]
    assert all(e["created_at"].endswith("+05:30") for e in events)
    audit = client.get("/admin/audit", headers=admin).json()
    assert audit[0]["action"] == "status.resolved"
    assert REPORT["description"] not in str(audit)


def test_filter_and_pages(client):
    headers = account(client)
    submit(client, headers)
    submit(client, headers)
    results = client.get(
        "/complaints?ward=144&status=submitted&limit=1&offset=1", headers=headers
    ).json()
    assert results["total"] == 2 and len(results["items"]) == 1
    assert (
        client.get("/complaints?category=garbage", headers=headers).json()["total"] == 0
    )
    assert client.get("/complaints?limit=200", headers=headers).status_code == 422


def test_location(client):
    headers = account(client)
    for fields in [
        dict(pin="012345"),
        dict(ward=" "),
        dict(latitude=22),
        dict(latitude=91, longitude=0),
        dict(city="Other"),
        dict(description=" "),
        dict(status="resolved"),
        dict(category="unknown"),
    ]:
        assert (
            client.post(
                "/complaints", headers=headers, json=REPORT | fields
            ).status_code
            == 422
        )
    body = REPORT | dict(
        region="Delhi",
        region_type="union_territory",
        city="Delhi",
        municipality="Test municipality",
        pin=None,
        ward=None,
        latitude=28.6,
        longitude=77.2,
    )
    assert client.post("/complaints", headers=headers, json=body).status_code == 201


def test_upload(client):
    owner = account(client)
    other = account(client)
    path = submit(client, owner) + "/photo"
    data = BytesIO()
    Image.new("RGB", (12, 10)).save(data, "PNG")
    headers = owner | {"content-type": "image/png"}
    assert (
        client.post(
            path, headers=other | {"content-type": "image/png"}, content=data.getvalue()
        ).status_code
        == 404
    )
    assert client.post(path, headers=headers, content=b"bad").status_code == 422
    assert (
        client.post(
            path, headers=owner | {"content-type": "image/svg+xml"}, content=b"bad"
        ).status_code
        == 415
    )
    assert (
        client.post(path, headers=headers, content=data.getvalue()).status_code == 204
    )
    assert (
        client.post(path, headers=headers, content=data.getvalue()).status_code == 409
    )
    assert client.get(path, headers=other).status_code == 404
    picture = client.get(path, headers=owner)
    with Image.open(BytesIO(picture.content)) as decoded:
        assert decoded.format == "JPEG" and not decoded.getexif()


def test_rejection_and_duplicate_transition(client):
    citizen, admin = account(client), account(client, True)
    path = submit(client, citizen)

    def reject(_):
        return client.patch(
            path + "/status",
            headers=admin,
            json={"status": "rejected", "note": "Synthetic test"},
        ).status_code

    if client.app.state.engine.dialect.name == "postgresql":
        with ThreadPoolExecutor(max_workers=2) as pool:
            codes = list(pool.map(reject, range(2)))
    else:
        codes = [reject(0), reject(1)]
    assert sorted(codes) == [200, 409]
    assert len(client.get(path + "/history", headers=citizen).json()) == 2


def test_invalid_content_and_boundary(client):
    credentials = identity()
    response = client.post(
        "/auth/register", json=dict(credentials, password=" " * 20, name="A")
    )
    assert response.status_code == 422
    actor = account(client)
    assert (
        client.post(
            "/complaints", headers=actor, json=REPORT | {"description": "x\x00"}
        ).status_code
        == 422
    )
    assert client.get("/complaints?ward=%00", headers=actor).status_code == 422
    path = submit(client, actor)
    assert (
        client.post(
            path + "/photo",
            headers=actor | {"content-type": "image/png"},
            content=b"x" * (4 * 1024 * 1024 + 1),
        ).status_code
        == 413
    )
    assert client.get(path, headers=actor).status_code == 200


def test_missing_schema_is_not_ready():
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    with TestClient(create_app(engine, legacy=True)) as api:
        response = api.get("/health/ready")
        assert response.status_code == 503
        assert "SELECT" not in response.text
        assert api.get("/health/live").status_code == 200
    engine.dispose()
