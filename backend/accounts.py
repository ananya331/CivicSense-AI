"""Shared opaque sessions and isolated M5 bearer compatibility routes."""

import secrets
from datetime import timedelta
from hashlib import sha256
from typing import Annotated

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.contracts import Credentials, Profile, ProfileEdit, Registration, Token
from backend.database import database
from backend.factors import validate_factor
from backend.models import Audit, Login, User, now

router = APIRouter(tags=["Accounts"])
legacy = APIRouter(tags=["Legacy lab"])
DB = Annotated[Session, Depends(database)]
hasher = PasswordHasher(memory_cost=32768, time_cost=3, parallelism=1)
dummy = hasher.hash(secrets.token_urlsafe(32))
Bearer = Annotated[
    HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))
]


def digest(token: str) -> str:
    return sha256(token.encode()).hexdigest()


def denied() -> HTTPException:
    return HTTPException(
        401,
        "Invalid credentials or expired session",
        headers={"WWW-Authenticate": "Bearer"},
    )


def lookup(db: Session, raw: str, legacy=False):
    instant = now()
    pair = db.execute(
        select(User, Login)
        .join(Login)
        .where(
            Login.digest == digest(raw),
            Login.expires > instant,
            Login.activity > instant - timedelta(minutes=30),
        )
    ).first()
    if not pair:
        return None
    user, session = pair
    if user.role == "admin" and not legacy and not session.second_factor:
        return None
    session.activity = instant
    db.commit()
    return user


def current_user(request: Request, db: DB, bearer: Bearer) -> User:
    raw = (
        (bearer.credentials if bearer else None)
        if request.app.state.legacy
        else request.cookies.get("civic_session")
    )
    if not raw:
        raise denied()
    user = lookup(db, raw, request.app.state.legacy)
    if user is None:
        raise denied()
    return user


Actor = Annotated[User, Depends(current_user)]


def administrator(actor: Actor) -> User:
    if actor.role != "admin":
        raise HTTPException(403, "Administrator required")
    return actor


Admin = Annotated[User, Depends(administrator)]


@legacy.post("/auth/register", response_model=Profile, status_code=201)
def register(body: Registration, db: DB):
    return create_account(db, body)


def create_account(db: Session, body: Registration):
    user = User(
        email=str(body.email).lower(),
        name=body.name,
        password_hash=hasher.hash(body.password.get_secret_value()),
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Account unavailable") from None
    db.add(Audit(action="registered", actor_id=user.id))
    db.commit()
    return user


@legacy.post("/auth/login", response_model=Token)
def login(body: Credentials, db: DB):
    return authenticate(body, db, legacy=True)[0]


def authenticate(
    body: Credentials, db: Session, previous: str | None = None, *, legacy=False
):
    user = db.scalar(
        select(User).where(User.email == str(body.email).lower()).with_for_update()
    )
    password = body.password.get_secret_value()
    try:
        hasher.verify(user.password_hash if user else dummy, password)
    except VerifyMismatchError:
        db.add(Audit(action="login_failed"))
        db.commit()
        raise denied() from None
    if user is None:
        raise denied()
    if user.role == "admin" and not legacy:
        step = validate_factor(user.id, getattr(body, "otp", None))
        if step is None or (user.last_factor is not None and step <= user.last_factor):
            db.add(Audit(action="login_failed"))
            db.commit()
            raise denied()
        user.last_factor = step
    if hasher.check_needs_rehash(user.password_hash):
        user.password_hash = hasher.hash(password)
    if previous:
        db.execute(delete(Login).where(Login.digest == digest(previous)))
    raw = secrets.token_urlsafe(32)
    expiry = now() + timedelta(hours=4)
    db.execute(delete(Login).where(Login.expires <= now()))
    db.add(
        Login(
            user_id=user.id,
            digest=digest(raw),
            expires=expiry,
            second_factor=user.role == "admin" and not legacy,
        )
    )
    db.add(Audit(action="login", actor_id=user.id))
    db.commit()
    return Token(access_token=raw, expires=expiry), user


@legacy.post("/auth/logout", status_code=204)
def logout(actor: Actor, bearer: Bearer, db: DB):
    revoke(db, actor, bearer.credentials)


def revoke(db: Session, actor: User, raw: str):
    db.execute(delete(Login).where(Login.digest == digest(raw)))
    db.add(Audit(action="logout", actor_id=actor.id))
    db.commit()


@router.get("/me", response_model=Profile)
def profile(actor: Actor):
    return actor


@router.patch("/me", response_model=Profile)
def edit_profile(body: ProfileEdit, actor: Actor, db: DB):
    actor.name = body.name
    db.add(Audit(action="profile_updated", actor_id=actor.id))
    db.commit()
    return actor
