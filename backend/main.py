"""Local FastAPI application factory. Importing this module opens no database."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import Engine, select
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException
from starlette.middleware.trustedhost import TrustedHostMiddleware

from backend import accounts, advice, browser, complaints, evidence, review
from backend.database import configured_engine
from backend.limits import Windows
from backend.models import Base
from backend.photos import MAX_UPLOAD


def problem(status: int, message: str, headers=None, fields=None):
    return JSONResponse(
        {"error": {"status": status, "message": message, "fields": fields or []}},
        status_code=status,
        headers={"Cache-Control": "no-store", **(headers or {})},
    )


def create_app(
    engine: Engine | None = None, *, legacy: bool = False, deliver=None
) -> FastAPI:
    database = engine if engine is not None else configured_engine()

    @asynccontextmanager
    async def lifespan(app):
        yield
        if engine is None:
            database.dispose()

    app = FastAPI(
        title="CivicSense AI | Kolkata",
        version="1.0",
        description="Independent reporting only. No government submission or automated prediction.",
        lifespan=lifespan,
        swagger_ui_parameters={"persistAuthorization": False},
    )
    if legacy and engine is None:
        raise ValueError("Legacy lab requires injected fixture engine")
    app.state.limits = browser.AccountLimits()
    app.state.adviser = None
    app.state.legacy = legacy
    app.state.deliver = deliver or browser.local_delivery
    app.state.engine = database
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1"]
        + (["testserver"] if engine is not None else []),
    )
    attempts = Windows()

    @app.middleware("http")
    async def protect(request: Request, call_next):
        if not legacy and request.method not in {"GET", "HEAD", "OPTIONS"}:
            if not browser.permitted(request):
                return problem(403, "Request origin rejected")
        if request.method in {"POST", "PATCH", "PUT"}:
            path = request.url.path.rstrip("/")
            photo = path.endswith("/photo")
            evidence_write = path.endswith(
                ("/reports", "/observations", "/reports/suggestion")
            )
            limit = MAX_UPLOAD if photo else (5700000 if evidence_write else 32768)
            mime = request.headers.get("content-type", "").split(";")[0]
            if path != "/auth/logout" and mime not in (
                {"image/jpeg", "image/png"} if photo else {"application/json"}
            ):
                return problem(415, "Unsupported content type")
            length = request.headers.get("content-length", "0")
            if not length.isdecimal() or len(length) > 10 or int(length) > limit:
                return problem(413, "Request too large")
            if (path.startswith("/auth/") and path != "/auth/logout") or (
                not legacy and (photo or evidence_write)
            ):
                key = (
                    path.startswith("/auth/"),
                    request.client.host if request.client else "local",
                )
                if not attempts.allow(key, 12):
                    return problem(
                        429, "Try again in one minute", {"Retry-After": "60"}
                    )
            # Count actual chunks, including requests without Content-Length.
            data = bytearray()
            async for chunk in request.stream():
                if len(data) + len(chunk) > limit:
                    return problem(413, "Request too large")
                data.extend(chunk)
            request._body = bytes(data)
        return await call_next(request)

    @app.middleware("http")
    async def secure_response(request: Request, call_next):
        # Wrap early denials, including bad origin and oversize requests.
        response = await call_next(request)
        if request.url.path not in {"/docs", "/redoc", "/docs/oauth2-redirect"}:
            response.headers["Content-Security-Policy"] = (
                "default-src 'none'; frame-ancestors 'none'; base-uri 'none'"
            )
        response.headers["Permissions-Policy"] = (
            "camera=(), microphone=(), geolocation=()"
        )
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        return response

    @app.exception_handler(HTTPException)
    async def http_error(request, exc):
        return problem(exc.status_code, exc.detail, exc.headers)

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        fields = [
            str(error["loc"][1])
            for error in exc.errors()
            if len(error["loc"]) > 1 and error["type"] != "extra_forbidden"
        ]
        return problem(
            422, "Check required fields, lengths, location and formats", fields=fields
        )

    @app.exception_handler(SQLAlchemyError)
    async def unavailable(request, exc):
        import logging

        logging.getLogger("uvicorn.error").warning(
            "Storage unavailable: %s SQLSTATE %s",
            type(exc).__name__,
            getattr(getattr(exc, "orig", None), "sqlstate", None),
        )
        return problem(503, "Database unavailable or schema out of date")

    @app.get("/health/live", tags=["Health"])
    def live():
        return {"status": "live"}

    @app.get("/health/ready", tags=["Health"])
    def ready(db: accounts.DB):
        for table in Base.metadata.sorted_tables:
            db.execute(select(table).limit(0))
        return {"status": "ready"}

    app.include_router(accounts.legacy if legacy else browser.router)
    app.include_router(accounts.router)
    app.include_router(complaints.router)
    app.include_router(complaints.legacy if legacy else evidence.router)
    if not legacy:
        app.include_router(advice.router)
    app.include_router(review.router)
    return app
