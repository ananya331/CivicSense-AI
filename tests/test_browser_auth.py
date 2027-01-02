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


def test_guard_headers_on_early_rejection(browser):
    api, _, _, _ = browser
    response = api.post(
        "/auth/login", headers={"Origin": "https://invalid.example"}, json={}
    )
    assert response.status_code == 403
    assert response.headers["Cache-Control"] == "no-store"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]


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
    assert api.post("/reports", json=new_report()).status_code == 403
    assert api.post("/complaints", json=new_report()["report"]).status_code == 405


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


def new_report():
    return dict(
        id=str(uuid4()),
        report=dict(
            category="pothole",
            description="Synthetic report",
            locality="Test",
            ward="144",
            pin="700001",
        ),
    )


def synthetic_photo(color):
    from base64 import b64encode
    from io import BytesIO

    from PIL import Image

    buf = BytesIO()
    Image.new("RGB", (12, 12), color).save(buf, format="PNG")
    return "data:image/png;base64," + b64encode(buf.getvalue()).decode()


def test_browser_write_policy(browser):
    from backend.models import Complaint

    api, owner, _, data = browser
    signup(browser)
    api.post("/auth/login", json=data).raise_for_status()
    paths = api.get("/openapi.json").json()["paths"]
    assert "post" not in paths["/complaints"]
    assert "post" not in paths["/complaints/{case_id}/photo"]
    body = new_report()
    api.post("/reports", json=body).raise_for_status()
    path = "/complaints/" + body["id"]
    assert (
        api.post(
            path + "/photo", content=b"fixture", headers={"Content-Type": "image/jpeg"}
        ).status_code
        == 405
    )
    with Session(owner) as db:
        key = db.scalar(select(User.id).where(User.email == data["email"]))
        db.add_all(
            Complaint(
                owner_id=key,
                region="West Bengal",
                region_type="state",
                city="Kolkata",
                municipality="Kolkata Municipal Corporation",
                **body["report"],
            )
            for _ in range(99)
        )
        db.commit()
    assert api.post("/reports", json=body).status_code == 200
    assert api.post("/reports", json=new_report()).status_code == 409
    assert api.post("/complaints", json=body["report"]).status_code == 405
    assert api.get("/complaints").json()["total"] == 100


def test_browser_report_budget(browser):
    api, _, _, data = browser
    signup(browser)
    api.post("/auth/login", json=data).raise_for_status()
    body = new_report()
    for _ in range(12):
        assert api.post("/reports", json=body).status_code == 200
    assert api.post("/reports", json=new_report()).status_code == 429
    assert api.get("/complaints").json()["total"] == 1


@pytest.mark.parametrize("with_photo", [False, True])
def test_evidence_retry_identity(browser, with_photo):
    api, _, _, data = browser
    signup(browser)
    api.post("/auth/login", json=data).raise_for_status()
    image = synthetic_photo("navy") if with_photo else None
    body = dict(new_report(), image=image)
    case = "/complaints/" + body["id"]
    update = dict(id=str(uuid4()), note="Synthetic", image=image)
    for endpoint, payload, photo, success in [
        ("/reports", body, case + "/photo", 200),
        (
            case + "/observations",
            update,
            case + "/observations/" + update["id"] + "/photo",
            204,
        ),
    ]:
        assert api.post(endpoint, json=payload).status_code == success
        original = api.get(photo)
        assert original.status_code == (200 if with_photo else 404)
        assert api.post(endpoint, json=payload).status_code == success
        for replacement in (
            [None, synthetic_photo("red")] if with_photo else [synthetic_photo("red")]
        ):
            assert (
                api.post(endpoint, json=dict(payload, image=replacement)).status_code
                == 409
            )
        assert api.get(photo).content == original.content
    assert len(api.get(case + "/history").json()) == 1
    assert len(api.get(case + "/observations").json()["observations"]) == 1


def test_citizen_evidence(browser):
    api, _, _, data = browser
    signup(browser)
    api.post("/auth/login", json=data).raise_for_status()
    image = synthetic_photo("navy")
    body = new_report()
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


def test_guidance_is_optional(browser, caplog):
    from backend.ai import Suggestion
    from backend.contracts import Category

    api, _, _, data = browser
    path = "/reports/suggestion"
    assert api.get(path).status_code == 401
    signup(browser)
    api.post("/auth/login", json=data).raise_for_status()
    assert api.get(path).json() == {"available": False}
    draft = {"description": "Synthetic private narrative", "language": "bn"}
    assert api.post(path, json=draft).json() is None
    assert api.post(path, json=dict(draft, latitude=22)).status_code == 422

    class SyntheticAdapter:
        def suggest(self, description, language, jpeg):
            if jpeg:
                return Suggestion(
                    "fixture", "Synthetic only", "Test only", Category.ROAD
                )
            raise RuntimeError(description)

    api.app.state.adviser = SyntheticAdapter()
    assert api.get(path).json() == {"available": True}
    assert api.post(path, json=draft).json() is None
    assert draft["description"] not in caplog.text
    result = api.post(path, json=dict(draft, image=synthetic_photo("red"))).json()
    assert result["category"] == "road_damage" and "score" not in result
    assert api.get("/complaints").json()["total"] == 0
    assert api.post("/reports", json=new_report()).json()["category"] == "pothole"


def test_operator_erasure(browser):
    from backend.erasure import erase
    from backend.models import Audit, Change, Complaint, Observation, Photo, ReviewLink

    api, owner, _, data = browser
    signup(browser)
    api.post("/auth/login", json=data).raise_for_status()
    case = api.post(
        "/reports", json=dict(new_report(), image=synthetic_photo("navy"))
    ).json()["id"]
    from uuid import UUID

    key = UUID(case)
    ref = uuid4()
    api.post(
        f"/complaints/{case}/observations",
        json=dict(id=str(ref), note="Synthetic", image=synthetic_photo("red")),
    ).raise_for_status()
    with Session(owner) as db:
        user = db.scalar(select(User).where(User.email == data["email"]))
        other = User(
            name="Other",
            email=uuid4().hex + "@example.org",
            password_hash=user.password_hash,
            role="admin",
        )
        db.add(other)
        db.flush()
        second = Complaint(
            owner_id=other.id,
            region="West Bengal",
            region_type="state",
            city="Kolkata",
            municipality="KMC",
            **new_report()["report"],
        )
        db.add(second)
        db.flush()
        saved = second.id
        db.add(
            ReviewLink(source=saved, target=key, reviewer=other.id, reason="Fixture")
        )
        db.add(Audit(actor_id=other.id, complaint_id=saved, action="linked." + case))
        db.commit()
        with pytest.raises(ValueError):
            erase(db, other.email, data["password"])
        with pytest.raises(ValueError):
            erase(db, data["email"], "incorrect")
        assert erase(db, **data) == 1
        db.rollback()
        assert db.get(Photo, key) and db.get(Observation, ref)
        assert erase(db, **data) == 1
        db.commit()
        assert db.get(Complaint, saved)
        for model, identity in [
            (Complaint, key),
            (Photo, key),
            (Observation, ref),
            (ReviewLink, saved),
        ]:
            assert db.get(model, identity) is None
        assert db.scalar(select(Change).where(Change.complaint_id == key)) is None
        assert (
            db.scalar(select(Audit.action).where(Audit.complaint_id == saved))
            == "link_target_erased"
        )
    assert api.get("/me").status_code == 401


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
    with Session(owner) as db:
        current = db.scalars(
            select(Complaint)
            .where(Complaint.locality == "Synthetic", Complaint.municipality == "KMC")
            .order_by(Complaint.created_at.desc())
            .limit(5)
        ).all()
        source, target = current[:2]
        assert not result["recurring"]
        for index, row in enumerate(current):
            db.add(
                Complaint(
                    owner_id=row.owner_id,
                    region=row.region,
                    region_type=row.region_type,
                    city=row.city,
                    municipality=row.municipality,
                    locality=row.locality,
                    category=row.category,
                    description="Earlier fixture",
                    latitude=row.latitude,
                    longitude=row.longitude,
                    created_at=source.created_at - timedelta(days=40),
                )
            )
            if index == 3:
                db.commit()
                assert not api.post("/admin/summary", json={}).json()["recurring"]
        db.commit()
        repeat = api.post("/admin/summary", json={}).json()["recurring"]
        assert repeat == [dict(lat=22.5, lon=88.3, category="road_damage", months=2)]
        endpoint = f"/admin/matches/{source.id}"
        payload = dict(target=str(target.id), reason="Synthetic comparison")
        for field, change in [
            ("city", "Different"),
            ("region", "Different"),
            ("category", "other"),
            ("locality", "Unrelated"),
            ("created_at", source.created_at - timedelta(days=31)),
        ]:
            original = getattr(target, field)
            setattr(target, field, change)
            db.commit()
            assert api.post(endpoint, json=payload).status_code == 422
            setattr(target, field, original)
        db.commit()
        assert api.post(endpoint, json=payload).status_code == 204
        assert not api.post("/admin/summary", json={}).json()["recurring"]
