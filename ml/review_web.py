"""Private, single-reviewer local server. Default binding is IPv4 loopback."""

import argparse
import asyncio
import ipaddress
import json
import secrets
import sqlite3
import ssl
import time
from collections import Counter, deque
from io import BytesIO
from pathlib import Path

from PIL import Image
from tornado.httpserver import HTTPServer
from tornado.web import Application, HTTPError, RequestHandler

from ml import review
from ml.road_source import folder

ASSETS = Path(__file__).with_name("review_assets")
IDLE = 1800
LIFETIME = 14400
MAX_BODY = 4096
COOKIE = "civic_review"


def bind_address(lan):
    if not lan:
        return "127.0.0.1"
    ip = ipaddress.IPv4Address(lan)
    if not any(
        ip in ipaddress.ip_network(cidr)
        for cidr in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")
    ):
        raise ValueError("Use the laptop's private Wi-Fi IPv4 address.")
    return str(ip)


class State:
    def __init__(self, db, rows, alias, origin, photo=review.photograph):
        if not rows or any(row["split"] not in review.ALLOWED for row in rows):
            raise ValueError("Unexpected queue")
        self.db, self.rows, self.alias = db, rows, review.identity(alias)
        self.origin, self.photo = origin, photo
        self.secure = origin.startswith("https://")
        self.code = secrets.token_urlsafe(18)
        self.deadline = time.monotonic() + LIFETIME
        self.sessions = {}
        self.hits = {}

    def limit(self, key, maximum, now):
        events = self.hits.setdefault(key, deque())
        while events and events[0] <= now - 60:
            events.popleft()
        if len(events) >= maximum:
            raise HTTPError(429, reason="Too many requests. Wait one minute.")
        events.append(now)

    def prune(self, now):
        self.sessions = {
            k: v
            for k, v in self.sessions.items()
            if v["until"] > now and self.deadline > now
        }


class Handler(RequestHandler):
    def set_default_headers(self):
        self.set_header("Cache-Control", "private, no-store, max-age=0")
        self.set_header("X-Content-Type-Options", "nosniff")
        self.set_header("Referrer-Policy", "no-referrer")
        self.set_header("X-Frame-Options", "DENY")
        self.set_header(
            "Permissions-Policy", "camera=(), microphone=(), geolocation=()"
        )
        self.set_header(
            "Content-Security-Policy",
            "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' blob:; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'",
        )

    def log_exception(self, *args, **kwargs):
        # No request bodies, credentials, URLs or private filesystem details in logs.
        pass

    def write_error(self, status_code, **kwargs):
        message = (
            self._reason
            if status_code < 500
            else "Review storage unavailable. Retry or check the laptop."
        )
        self.finish({"error": message})

    def prepare(self):
        self.s = self.settings["state"]
        self.now = time.monotonic()
        if self.request.host != self.s.origin.split("://")[1] or self.request.query:
            raise HTTPError(403)
        self.s.limit(("requests", self.request.remote_ip), 240, self.now)
        self.s.prune(self.now)
        self.sid = self.get_cookie(COOKIE, "")
        self.session = self.s.sessions.get(self.sid)

    def authorize(self):
        if not self.session:
            raise HTTPError(401, reason="Sign in again. Your saved reviews are safe.")
        self.session["until"] = min(self.s.deadline, self.now + IDLE)

    def get(self, path):
        if path in ("", "app.css", "app.js"):
            self.set_header(
                "Content-Type",
                {"": "text/html", "app.css": "text/css", "app.js": "text/javascript"}[
                    path
                ]
                + "; charset=utf-8",
            )
            self.finish((ASSETS / (path or "index.html")).read_bytes())
            return
        self.authorize()
        if path == "api/session":
            self.finish(
                {
                    "alias": self.s.alias,
                    "csrf": self.session["csrf"],
                    "choices": review.DECISIONS,
                }
            )
        elif path.startswith("image/"):
            view = self.session["views"].get(path[6:])
            if not view:
                raise HTTPError(404)
            row = self.s.rows[view["index"]]
            if row["split"] not in review.ALLOWED:
                raise HTTPError(403)
            original = self.s.photo(row)
            # Only RGB pixels cross the network, without EXIF or original file names.
            clean = Image.frombytes("RGB", original.size, original.tobytes())
            buffer = BytesIO()
            clean.save(buffer, "PNG", compress_level=1)
            self.set_header("Content-Type", "image/png")
            self.finish(buffer.getvalue())
        else:
            raise HTTPError(404)

    def post(self, path):
        if (
            self.request.headers.get("Origin") != self.s.origin
            or self.request.headers.get("X-Review") != "1"
        ):
            raise HTTPError(403)
        if len(self.request.body) > MAX_BODY:
            raise HTTPError(413)
        if self.request.headers.get("Content-Type") != "application/json":
            raise HTTPError(415)
        try:
            obj = json.loads(self.request.body)
        except (ValueError, RecursionError):
            raise HTTPError(400) from None
        if type(obj) is not dict:
            raise HTTPError(400)
        if path == "api/login":
            self.s.limit(("login", self.request.remote_ip), 8, self.now)
            code = obj.get("code")
            if self.now >= self.s.deadline:
                raise HTTPError(401, reason="Code expired. Restart the laptop server.")
            if not isinstance(code, str) or not secrets.compare_digest(
                code.encode(), self.s.code.encode()
            ):
                raise HTTPError(401, reason="Incorrect access code.")
            self.s.sessions.pop(self.sid, None)
            sid = secrets.token_urlsafe(32)
            self.s.sessions[sid] = dict(
                csrf=secrets.token_urlsafe(24), views={}, until=self.now + IDLE
            )
            self.set_cookie(
                COOKIE, sid, httponly=True, samesite="Strict", secure=self.s.secure
            )
            self.finish({"ok": True})
            return
        self.authorize()
        if not secrets.compare_digest(
            self.request.headers.get("X-CSRF", "").encode(),
            self.session["csrf"].encode(),
        ):
            raise HTTPError(403)
        if path == "api/logout":
            self.s.sessions.pop(self.sid, None)
            self.clear_cookie(COOKIE)
            self.finish({"ok": True})
            return
        views = self.session["views"]
        db, alias, rows = self.s.db, self.s.alias, self.s.rows
        if path == "api/open":
            pos = obj.get("index")
            if pos is not None and (type(pos) is not int or not 0 <= pos < len(rows)):
                raise HTTPError(400)
            with db:
                db.execute("BEGIN")
                done = review.latest(db, alias)
                if pos is None:
                    pos = review.pending(rows, done)
                stats = dict(
                    count=len(done), total=len(rows), counts=Counter(done.values())
                )
                if pos is None:
                    self.finish(stats)
                    return
                row = rows[pos]
                expected = review.revision(db, alias, row)
            token = secrets.token_urlsafe(18)
            if len(views) >= 12:
                del views[next(iter(views))]
            views[token] = dict(index=pos, expected=expected, first=None)
            self.finish(
                dict(
                    stats, view=token, index=pos, split=row["split"], saved=expected > 0
                )
            )
            return
        token = obj.get("view")
        current = views.get(token) if isinstance(token, str) else None
        if not current:
            raise HTTPError(409, reason="Expired view. Reload this image.")
        row = rows[current["index"]]
        choice = obj.get("choice")
        if choice not in review.DECISIONS:
            raise HTTPError(400, reason="Select a decision first.")
        if path == "api/reveal":
            if current["first"] is None:
                current["first"] = choice
            self.finish({"boxes": row["boxes"], "first": current["first"]})
        elif path == "api/save":
            note = obj.get("note", "")
            if not current["first"] or not isinstance(note, str) or len(note) > 500:
                raise HTTPError(
                    400,
                    reason="Compare boxes first. Notes must be at most 500 characters.",
                )
            try:
                review.record(
                    db,
                    alias,
                    row,
                    current["first"],
                    choice,
                    note,
                    expected=current["expected"],
                )
            except review.Conflict as error:
                raise HTTPError(409, reason=str(error)) from None
            except ValueError as error:
                raise HTTPError(400, reason=str(error)) from None
            except sqlite3.OperationalError:
                raise HTTPError(503) from None
            del views[token]
            self.finish({"ok": True})
        else:
            raise HTTPError(404)


def app(state):
    return Application(
        [(r"/(.*)", Handler)], state=state, log_function=lambda handler: None
    )


async def serve(args):
    host = bind_address(args.lan)
    context = None
    if args.cert:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(args.cert, args.key)
    origin = f"{'https' if context else 'http'}://{host}:{args.port}"
    rows = review.inventory()
    db = review.database(folder() / "human-review")
    state = State(db, rows, args.reviewer, origin)
    server = HTTPServer(
        app(state),
        ssl_options=context,
        max_body_size=MAX_BODY,
        max_header_size=8192,
        body_timeout=15,
        idle_connection_timeout=60,
    )
    server.listen(args.port, address=host)
    if args.lan and not context:
        print("Unencrypted HTTP. Trusted private Wi-Fi only. Never forward this port.")
    print(
        f"Open {origin}/  |  Ctrl+C to stop\nPrivate access code (4 hours): {state.code}",
        flush=True,
    )
    try:
        await asyncio.Event().wait()
    finally:
        server.stop()
        db.close()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reviewer", required=True, type=review.identity)
    cli.add_argument("--lan", metavar="PRIVATE_IPV4")
    cli.add_argument("--port", type=int, default=8765)
    cli.add_argument("--cert")
    cli.add_argument("--key")
    args = cli.parse_args()
    if bool(args.cert) != bool(args.key) or not 1024 <= args.port <= 65535:
        cli.error("Use --cert and --key together and a port in 1024–65535.")
    try:
        asyncio.run(serve(args))
    except KeyboardInterrupt:
        print("Stopped.")
    except (ValueError, OSError) as error:
        cli.error(str(error))
