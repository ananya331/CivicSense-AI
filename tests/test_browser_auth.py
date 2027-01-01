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


def test_expirations_and_roles(browser):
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
    api.post("/auth/login", json=data).raise_for_status()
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
