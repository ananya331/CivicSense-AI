"""Local HTTP tests with temporary SQLite and synthetic workflow fixtures only."""

import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

import pytest
from PIL import Image
from tornado.testing import AsyncHTTPTestCase

from ml import review
from ml.review_web import State, app, bind_address, paired_network


def fixture():
    return dict(
        id="fixture", split="train", boxes=[], jpg="test", xml="test", split_hash="test"
    )


class TestHTTP(AsyncHTTPTestCase):
    def get_app(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = review.database(Path(self.temp.name))
        self.state = State(
            self.db, [fixture()], "fixture-A", "", lambda row: Image.new("RGB", (8, 8))
        )
        return app(self.state)

    def setUp(self):
        super().setUp()
        self.state.origin = self.get_url("/").rstrip("/")
        self.headers = {
            "Origin": self.state.origin,
            "X-Review": "1",
            "Content-Type": "application/json",
        }

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()
        super().tearDown()

    def post(self, name, **data):
        return self.fetch(
            "/api/" + name, method="POST", headers=self.headers, body=json.dumps(data)
        )

    def login(self):
        response = self.post("login", code=self.state.code)
        assert response.code == 200
        cookie = response.headers["Set-Cookie"]
        assert "httponly" in cookie.lower() and "samesite=strict" in cookie.lower()
        self.headers["Cookie"] = cookie.split(";")[0]
        response = self.fetch("/api/session", headers=self.headers)
        self.headers["X-CSRF"] = json.loads(response.body)["csrf"]

    def open_view(self):
        return json.loads(self.post("open").body)["view"]

    def test_auth(self):
        for path in ("/", "/app.js", "/app.css"):
            response = self.fetch(path)
            assert (
                response.code == 200 and self.state.code.encode() not in response.body
            )
            assert "no-store" in response.headers["Cache-Control"]
            assert (
                "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
            )
        assert self.fetch("/api/session").code == 401
        assert self.fetch("/image/0").code == 401
        assert self.post("login", code="bad").code == 401
        assert self.fetch("/", headers={"Host": "evil.invalid"}).code == 403

    def test_csrf(self):
        self.login()
        self.headers["Origin"] = "https://untrusted.invalid"
        assert self.post("open").code == 403
        self.headers["Origin"] = self.state.origin
        self.headers["X-CSRF"] = "wrong"
        assert self.post("open").code == 403

    def test_limits(self):
        for _ in range(8):
            assert self.post("login", code="bad").code == 401
        assert self.post("login", code="bad").code == 429

    def test_disclosure(self):
        self.login()
        for path in [
            "/image/../test.json",
            "/image/%2e%2e%2Freviews.sqlite3",
            "/test.json",
            "/raw/India.jpg",
            "/quarantine.json",
            "/image/1234",
        ]:
            assert self.fetch(path, headers=self.headers).code == 404
        for i in (-1, 1, True, "../", "test", "quarantine"):
            assert self.post("open", index=i).code == 400
        assert self.post("open", junk="a" * 5000).code == 413
        result = json.loads(self.post("open").body)
        assert "boxes" not in result and "id" not in result
        image = self.fetch("/image/" + result["view"], headers=self.headers)
        assert (
            image.headers["Content-Type"] == "image/png"
            and "no-store" in image.headers["Cache-Control"]
        )
        self.login()
        assert self.fetch("/image/" + result["view"], headers=self.headers).code == 404

    def test_expiry_logout(self):
        self.login()
        next(iter(self.state.sessions.values()))["until"] = 0
        assert self.post("open").code == 401
        self.login()
        assert self.post("logout").code == 200
        assert self.post("open").code == 401
        self.state.deadline = 0
        assert self.post("login", code=self.state.code).code == 401

    def test_workflow(self):
        self.login()
        view = self.open_view()
        args = dict(view=view, choice=review.DECISIONS[0])
        assert self.post("save", **args).code == 400
        assert self.post("reveal", view=view, choice="<script>").code == 400
        assert self.post("reveal", **args).code == 200
        assert self.post("save", **args).code == 400
        assert self.post("save", **args, note="a" * 501).code == 400
        assert self.post("save", **args, note="fixture", reviewer="other").code == 200
        assert self.post("save", **args, note="fixture").code == 409
        assert json.loads(self.post("open").body)["count"] == 1
        assert review.latest(self.db, "other") == {}
        view = json.loads(self.post("open", index=0).body)["view"]
        for endpoint in ["reveal", "save"]:
            assert (
                self.post(endpoint, view=view, choice=review.DECISIONS[2]).code == 200
            )
        assert self.db.execute("SELECT count(*) FROM events").fetchone()[0] == 2

    def test_stale_web_after_desktop(self):
        self.login()
        args = dict(view=self.open_view(), choice=review.DECISIONS[2])
        self.post("reveal", **args)
        other = review.database(Path(self.temp.name))
        try:
            review.record(
                other,
                "fixture-A",
                fixture(),
                args["choice"],
                args["choice"],
                "",
                expected=0,
            )
        finally:
            other.close()
        assert self.post("save", **args).code == 409

    def test_paired_sessions(self):
        state = self._app.settings["state"]
        rows = [fixture() | {"id": str(i)} for i in range(4)]
        state = State(self.db, rows, "one", state.origin, partner="two")
        self._app.settings["state"] = state
        sessions = []
        for alias in ("one", "two"):
            self.headers = {
                "Origin": state.origin,
                "Content-Type": "application/json",
                "X-Review": "1",
            }
            code = state.codes[alias].lower().replace("-", " ")
            result = self.post("login", code=code)
            assert result.code == 200
            self.headers["Cookie"] = result.headers["Set-Cookie"].split(";")[0]
            user = json.loads(self.fetch("/api/session", headers=self.headers).body)
            assert user["alias"] == alias
            self.headers["X-CSRF"] = user["csrf"]
            assert self.post("open", index=2).code == 400
            view = self.open_view()
            sessions.append((self.headers, view))
        for i, (headers, view) in enumerate(sessions):
            self.headers = headers
            assert (
                self.post(
                    "reveal", view=sessions[1 - i][1], choice=review.DECISIONS[2]
                ).code
                == 409
            )
            for action in ("reveal", "save"):
                assert (
                    self.post(action, view=view, choice=review.DECISIONS[2]).code == 200
                )
        for headers, _ in sessions:
            self.headers = headers
            status = json.loads(self.post("open").body)
            assert (
                status["count"],
                status["total"],
                status["combined"],
                status["overall"],
            ) == (1, 2, 2, 4)
        other = review.database(Path(self.temp.name))
        try:
            restarted = State(other, rows, "one", state.origin, partner="two")
            assert set(review.latest(other, "one")) == {"0"}
            assert set(review.latest(other, "two")) == {"1"}
            assert restarted.codes != state.codes
            with pytest.raises(review.Conflict):
                review.record(
                    other,
                    "two",
                    rows[0],
                    review.DECISIONS[2],
                    review.DECISIONS[2],
                    "",
                    exclusive=True,
                )
        finally:
            other.close()

    def test_device_restriction(self):
        self.state.clients = {self.state.alias: "192.168.1.2"}
        assert self.post("login", code=self.state.code).code == 403


@pytest.mark.parametrize("split", ["test", "quarantine"])
def test_block_sealed_queues(split):
    with pytest.raises(ValueError):
        State(None, [fixture() | {"split": split}], "fixture", "http://127.0.0.1")


def test_private_binding():
    assert bind_address(None) == "127.0.0.1"
    assert bind_address("192.168.0.4") == "192.168.0.4"
    for ip in ("0.0.0.0", "8.8.8.8", "::", "169.254.0.1"):
        with pytest.raises(ValueError):
            bind_address(ip)


def test_paired_wifi_requires_tls_and_two_local_phones():
    host = "192.168.1.8"
    phones = ["192.168.1.2", "192.168.1.3"]
    assert str(paired_network(host, 24, phones, True)) == "192.168.1.0/24"
    assert (
        str(paired_network(host, 24, phones[:1] * 2, True, shared=True))
        == "192.168.1.0/24"
    )
    with pytest.raises(ValueError):
        paired_network(host, 24, phones, False)
    for pair in (None, phones[:1] * 2, [host, phones[0]], [phones[0], "192.168.2.1"]):
        with pytest.raises(ValueError):
            paired_network(host, 24, pair, True)


def test_two_writers(tmp_path):
    review.database(tmp_path).close()
    ready = Barrier(2)

    def writer(value):
        db = review.database(tmp_path)
        try:
            ready.wait(timeout=4)
            review.record(db, "fixture", fixture(), value, value, "", expected=0)
            return "saved"
        except review.Conflict:
            return "stale"
        finally:
            db.close()

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(writer, review.DECISIONS[2:4])) == ["saved", "stale"]


def test_paired_concurrent_commits(tmp_path):
    review.database(tmp_path).close()
    barrier = Barrier(2)

    def save(alias):
        db = review.database(tmp_path)
        try:
            barrier.wait(timeout=5)
            review.record(
                db,
                alias,
                fixture() | {"id": alias},
                review.DECISIONS[2],
                review.DECISIONS[2],
                "",
                expected=0,
                exclusive=True,
            )
        finally:
            db.close()

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(save, ("first", "second")))
    db = review.database(tmp_path)
    try:
        assert db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
        assert db.execute("SELECT count(DISTINCT image) FROM events").fetchone() == (2,)
        for name in ("first", "second"):
            assert list(review.latest(db, name)) == [name]
    finally:
        db.close()
