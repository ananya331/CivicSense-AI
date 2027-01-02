"""Same-origin development sessions and a private synthetic mailbox."""

import os
import secrets
from collections import deque
from datetime import datetime, timedelta
from pathlib import Path
from threading import Lock
from time import monotonic

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import EmailStr, Field, SecretStr, field_validator
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError

from backend.accounts import (
    DB,
    Actor,
    Admin,
    authenticate,
    create_account,
    digest,
    hasher,
    lookup,
    revoke,
)
from backend.contracts import Contract, Credentials, Name, Profile, Registration
from backend.factors import blocked
from backend.models import Audit, Challenge, Login, User, now

router = APIRouter(tags=["Browser accounts"])
COOKIE = "civic_session"


def permitted(request: Request) -> bool:
    # Only explicit development origins. Custom header requires a CORS preflight.
    origin = request.headers.get("origin")
    return (
        (
            origin in {"http://127.0.0.1:5173", "http://127.0.0.1:4317"}
            or (
                request.url.scheme == "https"
                and origin == f"https://{request.url.netloc}"
            )
        )
        and request.headers.get("x-civic-request") == "1"
        and request.headers.get("sec-fetch-site", "same-origin") == "same-origin"
    )


def local_delivery(email: str, purpose: str, code: str):
    root = Path(os.environ["LOCALAPPDATA"]) / "CivicSense-AI" / "mail"
    root.mkdir(parents=True, exist_ok=True)
    target = root / (digest(email) + "-" + purpose + ".txt")
    target.write_text(code, encoding="ascii")


class AccountLimits:
    """Per-process complement to the IP budget. Drop inactive keys."""

    def __init__(self):
        self.lock = Lock()
        self.attempts = {}

    def check(self, email: str, kind: str):
        with self.lock:
            instant = monotonic()
            self.attempts = {
                k: v for k, v in self.attempts.items() if v[-1] > instant - 60
            }
            hits = self.attempts.setdefault((digest(email.lower()), kind), deque())
            while hits and hits[0] <= instant - 60:
                hits.popleft()
            if len(hits) >= (6 if kind == "login" else 3):
                raise HTTPException(
                    429, "Try again in one minute", headers={"Retry-After": "60"}
                )
            hits.append(instant)


class Address(Contract):
    email: EmailStr

    @field_validator("email")
    @classmethod
    def synthetic(cls, value):
        if not value.lower().endswith("@example.org") or len(value) > 254:
            raise ValueError("Development addresses only")
        return value.lower()


class Redeem(Contract):
    code: SecretStr = Field(min_length=43, max_length=43)
    password: SecretStr = Field(min_length=15, max_length=128)

    @field_validator("password")
    @classmethod
    def strong(cls, v):
        raw = v.get_secret_value().strip().lower()
        if (
            blocked(v.get_secret_value())
            or len(raw) < 15
            or len(set(raw)) < 5
            or raw
            in {"password123456789", "123456789012345", "correct horse battery staple"}
        ):
            raise ValueError("Choose a less predictable passphrase")
        return v


class Verify(Redeem):
    name: Name


class SignIn(Credentials):
    otp: SecretStr | None = Field(default=None, max_length=6)


class Identity(Contract):
    user: Profile
    expires: datetime


def issue(body: Address, request: Request, db: DB, purpose: str):
    email = str(body.email)
    request.app.state.limits.check(email, purpose)
    code = secrets.token_urlsafe(32)
    role = db.scalar(select(User.role).where(User.email == email))
    db.execute(
        delete(Challenge).where(
            (Challenge.expires <= now())
            | ((Challenge.email == email) & (Challenge.purpose == purpose))
        )
    )
    # Identical database work even for ineligible addresses. Never send a reset for an absent user.
    db.add(
        Challenge(
            digest=digest(code),
            email=email,
            purpose=purpose,
            expires=now() + timedelta(minutes=15),
        )
    )
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return
    eligible = (purpose == "verify" and role is None) or (
        purpose == "reset" and role == "citizen"
    )
    if eligible:
        request.app.state.deliver(email, purpose, code)


@router.post("/auth/register", status_code=202)
def register(body: Address, request: Request, db: DB):
    issue(body, request, db, "verify")


@router.post("/auth/forgot", status_code=202)
def forgot(body: Address, request: Request, db: DB):
    issue(body, request, db, "reset")


def consume(db: DB, body: Redeem, purpose: str):
    email = db.scalar(
        delete(Challenge)
        .where(
            Challenge.digest == digest(body.code.get_secret_value()),
            Challenge.purpose == purpose,
            Challenge.expires > now(),
        )
        .returning(Challenge.email)
    )
    if not email:
        raise HTTPException(400, "Invalid or expired code")
    return email


@router.post("/auth/verify", status_code=204)
def verify(body: Verify, db: DB):
    email = consume(db, body, "verify")
    create_account(
        db, Registration(email=email, name=body.name, password=body.password)
    )


@router.post("/auth/reset", status_code=204)
def reset(body: Redeem, db: DB):
    email = consume(db, body, "reset")
    user = db.scalar(
        select(User)
        .where(User.email == email, User.role == "citizen")
        .with_for_update()
    )
    if not user:
        raise HTTPException(400, "Invalid or expired code")
    user.password_hash = hasher.hash(body.password.get_secret_value())
    db.execute(delete(Login).where(Login.user_id == user.id))
    db.add(Audit(action="password_reset", actor_id=user.id))
    db.commit()


@router.post("/auth/login", response_model=Identity)
def login(body: SignIn, request: Request, response: Response, db: DB):
    request.app.state.limits.check(str(body.email), "login")
    token, user = authenticate(body, db, request.cookies.get(COOKIE))
    response.set_cookie(
        COOKIE,
        token.access_token,
        httponly=True,
        secure=request.url.scheme == "https",
        samesite="strict",
        max_age=14400,
    )
    return Identity(user=user, expires=token.expires)


@router.get("/auth/session", response_model=Identity | None)
def session(request: Request, db: DB):
    raw = request.cookies.get(COOKIE)
    if not raw:
        return None
    user = lookup(db, raw)
    if user:
        login = db.get(Login, digest(raw))
        if login:
            return Identity(user=user, expires=login.expires)
    return None


@router.post("/auth/logout", status_code=204)
def logout(actor: Actor, request: Request, response: Response, db: DB):
    revoke(db, actor, request.cookies[COOKIE])
    response.delete_cookie(
        COOKIE, httponly=True, secure=request.url.scheme == "https", samesite="strict"
    )


@router.get("/auth/admin", response_model=Profile)
def admin_workspace(actor: Admin):
    return actor


@router.get("/auth/citizen", response_model=Profile)
def citizen_workspace(actor: Actor):
    if actor.role != "citizen":
        raise HTTPException(403, "Citizen required")
    return actor
