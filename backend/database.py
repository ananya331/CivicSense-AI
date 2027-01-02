"""One unit of work per request, shared by routes and authentication."""

import os

from fastapi import Request
from sqlalchemy import Engine, create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from backend.config import get_environment


def configured_engine() -> Engine:
    get_environment()
    url = make_url(os.environ["CIVICSENSE_DATABASE_URL"])
    if url.drivername != "postgresql+psycopg" or url.host not in (
        "localhost",
        "127.0.0.1",
    ):
        raise ValueError("Set a loopback PostgreSQL psycopg URL")
    return create_engine(
        url,
        pool_pre_ping=True,
        pool_timeout=5,
        pool_size=3,
        max_overflow=1,
        hide_parameters=True,
        connect_args={"connect_timeout": 6},
    )


def database(request: Request):
    with Session(request.app.state.engine, expire_on_commit=False) as db:
        yield db
