"""Synthetic accounts only. Also run against the disposable PostgreSQL cluster."""

import os
from datetime import timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select, update
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from backend.accounts import digest
from backend.database import configured_engine
from backend.main import create_app
from backend.models import Base, Challenge, Login, User, now


@pytest.fixture
def browser():
    if os.getenv("CIVICSENSE_RUN_PG") == "1":
        engine = configured_engine()
        assert (
            engine.url.database == "civic_test"
            and os.environ["CIVICSENSE_ENV"] == "test"
        )
        owner = create_engine(os.environ["CIVICSENSE_TEST_OWNER_URL"])
        assert (
            owner.url.database == "civic_test"
            and owner.url.port == engine.url.port
            and owner.url.host == "127.0.0.1"
        )
    else:
        engine = create_engine(
            "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
        )
        Base.metadata.create_all(engine)
        owner = engine
    inbox = []
    app = create_app(engine, deliver=lambda email, kind, code: inbox.append(code))
    with TestClient(
        app,
        base_url="https://testserver",
        headers={"Origin": "https://testserver", "X-Civic-Request": "1"},
    ) as api:
        yield (
            api,
            owner,
            inbox,
            {"email": uuid4().hex + "@example.org", "password": uuid4().hex},
        )
    owner.dispose()
    engine.dispose()


def signup(browser):
    api, owner, inbox, data = browser
    assert api.post("/auth/register", json={"email": data["email"]}).status_code == 202
    code = inbox.pop()
    with Session(owner) as db:
        assert db.get(Challenge, digest(code))
    body = dict(code=code, password=data["password"], name="Fixture")
    assert api.post("/auth/verify", json=body).status_code == 204
    assert api.post("/auth/verify", json=body).status_code == 400
    with Session(owner) as db:
        assert db.scalar(
            select(User.password_hash).where(User.email == data["email"])
        ).startswith("$argon2id$")


def test_login_and_isolation(browser):
    api, owner, inbox, data = browser
    assert api.get("/auth/citizen").status_code == 401
    unknown = api.post("/auth/login", json=data)
    signup(browser)
    assert (
        api.post("/auth/login", json=dict(data, password=uuid4().hex)).json()
        == unknown.json()
    )
    assert unknown.status_code == 401
    duplicate = api.post("/auth/register", json={"email": data["email"]})
    assert duplicate.status_code == 202 and not inbox
    assert (
        api.post(
            "/auth/register", json=dict(email=data["email"], role="admin")
        ).status_code
        == 422
    )
    result = api.post("/auth/login", json=data)
    assert result.status_code == 200 and "access_token" not in result.text
    assert all(
        v in result.headers["set-cookie"].lower()
        for v in ["httponly", "secure", "samesite=strict"]
    )
    first = api.cookies["civic_session"]
    api.post("/auth/login", json=data).raise_for_status()
    assert first != api.cookies["civic_session"]
    with Session(owner) as db:
        assert db.get(Login, digest(first)) is None
    assert api.get("/auth/citizen").is_success
    assert api.get("/auth/admin").status_code == 403
    assert api.patch("/me", json={"name": "Test", "role": "admin"}).status_code == 422
    assert (
        api.post(
            "/auth/logout", headers={"Origin": "https://other.invalid"}
        ).status_code
        == 403
    )
    assert api.post("/auth/logout", headers={"X-Civic-Request": ""}).status_code == 403
    raw = api.cookies["civic_session"]
    assert api.post("/auth/logout").status_code == 204
    assert api.get("/me", headers={"Cookie": "civic_session=" + raw}).status_code == 401


def test_reset(browser):
    api, owner, inbox, data = browser
    address = {"email": data["email"]}
    unknown = api.post("/auth/forgot", json=address)
    assert unknown.status_code == 202 and not inbox
    signup(browser)
    api.post("/auth/login", json=data).raise_for_status()
    assert api.post("/auth/forgot", json=address).content == unknown.content
    body = dict(code=inbox.pop(), password=uuid4().hex)
    assert api.post("/auth/verify", json=dict(body, name="test")).status_code == 400
    assert api.post("/auth/reset", json=body).status_code == 204
    assert api.post("/auth/reset", json=body).status_code == 400
    assert api.get("/me").status_code == 401
    assert api.post("/auth/login", json=data).status_code == 401
    assert api.post(
        "/auth/login", json=dict(data, password=body["password"])
    ).is_success


def test_expirations_and_roles(browser, monkeypatch, tmp_path):
    api, owner, inbox, data = browser
    email = data["email"]
    for request, endpoint, extra in [
        ("register", "verify", {"name": "test"}),
        ("forgot", "reset", {}),
    ]:
        api.post("/auth/" + request, json={"email": email}).raise_for_status()
        with Session(owner) as db:
            db.execute(
                update(Challenge)
                .where(Challenge.email == email)
                .values(expires=now() - timedelta(seconds=1))
            )
            db.commit()
        assert (
            api.post(
                "/auth/" + endpoint,
                json=dict(code=inbox.pop(), password=data["password"], **extra),
            ).status_code
            == 400
        )
        if request == "register":
            signup(browser)
    api.post("/auth/login", json=data).raise_for_status()
    with Session(owner) as db:
        db.execute(
            update(Login)
            .where(Login.digest == digest(api.cookies["civic_session"]))
            .values(expires=now() - timedelta(seconds=1))
        )
        db.execute(update(User).where(User.email == email).values(role="admin"))
        db.commit()
    assert api.get("/me").status_code == 401
    import pyotp

    from backend.factors import factor_path

    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    with Session(owner) as db:
        path = factor_path(db.scalar(select(User.id).where(User.email == email)))
    path.parent.mkdir(parents=True)
    seed = pyotp.random_base32()
    path.write_text(seed)
    assert api.post("/auth/login", json=data).status_code == 401
    credentials = dict(data, otp=pyotp.TOTP(seed).now())
    api.post("/auth/login", json=credentials).raise_for_status()
    assert api.post("/auth/login", json=credentials).status_code == 401
    assert api.get("/auth/admin").is_success
    assert api.get("/auth/citizen").status_code == 403


@pytest.mark.parametrize("path", ["login", "register", "forgot"])
def test_limit(browser, path):
    api, _, _, data = browser
    for _ in range(12):
        assert api.post("/auth/" + path, json={}).status_code == 422
    assert api.post("/auth/" + path, json=data).status_code == 429


def test_account_budget(browser):
    api, _, _, data = browser
    for _ in range(3):
        assert (
            api.post("/auth/register", json={"email": data["email"]}).status_code == 202
        )
    assert (
        api.post("/auth/register", json={"email": data["email"].upper()}).status_code
        == 429
    )


def test_loopback_cookie(browser):
    api, _, _, data = browser
    signup(browser)
    response = api.post(
        "http://127.0.0.1/auth/login",
        headers={"Origin": "http://127.0.0.1:5173"},
        json=data,
    )
    assert (
        response.is_success and "secure" not in response.headers["set-cookie"].lower()
    )


def test_citizen_evidence(browser):
    from base64 import b64encode
    from io import BytesIO

    from PIL import Image

    api, _, _, data = browser
    signup(browser)
    api.post("/auth/login", json=data).raise_for_status()
    buf = BytesIO()
    Image.new("RGB", (12, 12), "navy").save(buf, format="PNG")
    image = "data:image/png;base64," + b64encode(buf.getvalue()).decode()
    body = dict(
        id=str(uuid4()),
        report=dict(
            category="pothole",
            description="Synthetic report",
            locality="Test",
            ward="144",
            pin="700001",
        ),
    )
    path = "/complaints/" + body["id"]
    assert (
        api.post(
            "/reports", json=dict(body, image="data:image/png;base64,AA==")
        ).status_code
        == 422
    )
    assert api.get(path).status_code == 404
    for _ in range(2):
        assert api.post("/reports", json=dict(body, image=image)).status_code == 200
    assert api.get("/complaints").json()["total"] == 1
    assert api.get(path + "/photo").headers["content-type"] == "image/jpeg"
    assert api.post("/reports", json=dict(body, id=str(uuid4()))).is_success
    update = dict(
        id=str(uuid4()), note="Still present", reference="Test only", image=image
    )
    for _ in range(2):
        assert api.post(path + "/observations", json=update).status_code == 204
    assert len(api.get(path + "/observations").json()["observations"]) == 1
    after = path + "/observations/" + update["id"] + "/photo"
    assert api.get(after).is_success
    data["email"] = uuid4().hex + "@example.org"
    signup(browser)
    api.post("/auth/login", json=data).raise_for_status()
    for suffix in [
        path,
        path + "/history",
        path + "/photo",
        path + "/observations",
        after,
    ]:
        assert api.get(suffix).status_code == 404


def test_idle_and_password_list(browser, tmp_path, monkeypatch):
    from backend.factors import directory

    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    api, owner, _, data = browser
    signup(browser)
    api.post("/auth/login", json=data).raise_for_status()
    with Session(owner) as db:
        db.execute(
            update(Login)
            .where(Login.digest == digest(api.cookies["civic_session"]))
            .values(activity=now() - timedelta(minutes=31))
        )
        db.commit()
    assert api.get("/me").status_code == 401
    directory().mkdir(exist_ok=True)
    (directory() / "blocked.sha256").write_text(digest(data["password"]))
    assert (
        api.post(
            "/auth/reset",
            json=dict(code=uuid4().hex + "1" * 11, password=data["password"]),
        ).status_code
        == 422
    )


def test_admin_map_threshold(browser, tmp_path, monkeypatch):
    import pyotp

    from backend.factors import factor_path
    from backend.models import Complaint

    api, owner, _, data = browser
    signup(browser)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    with Session(owner) as db:
        admin = db.scalar(select(User).where(User.email == data["email"]))
        admin.role = "admin"
        seed = pyotp.random_base32()
        path = factor_path(admin.id)
        path.parent.mkdir(parents=True)
        path.write_text(seed)
        for _ in range(5):
            person = User(
                name="Fixture",
                email=uuid4().hex + "@example.org",
                password_hash=admin.password_hash,
            )
            db.add(person)
            db.flush()
            db.add(
                Complaint(
                    owner_id=person.id,
                    category="road_damage",
                    description="Synthetic",
                    locality="Synthetic",
                    region="West Bengal",
                    region_type="state",
                    city="Kolkata",
                    municipality="KMC",
                    latitude=22.513,
                    longitude=88.317,
                )
            )
        db.commit()
    api.post(
        "/auth/login", json=dict(data, otp=pyotp.TOTP(seed).now())
    ).raise_for_status()
    result = api.post("/admin/summary", json={}).json()
    assert any(
        c["lat"] == 22.5 and c["lon"] == 88.3 and c["count"] >= 5
        for c in result["cells"]
    )
    assert all(t["count"] >= 5 for t in result["trends"])
