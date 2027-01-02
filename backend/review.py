"""Private staff tools. Fixed aggregate cells resist isolation by arbitrary filters."""

from datetime import timedelta
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import StringConstraints
from sqlalchemy import String, and_, cast, delete, func, or_, select

from backend.accounts import DB, Admin
from backend.complaints import find
from backend.contracts import Case, Contract
from backend.grid import groups
from backend.models import Audit, ReviewLink
from backend.models import Complaint as C
from backend.retrieval import rank

router = APIRouter(prefix="/admin", tags=["Platform review"])


class Pair(Contract):
    target: UUID
    reason: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)
    ]


class Matches(Contract):
    candidates: list[Case]
    linked: UUID | None
    reason: str | None


@router.get("/matches/{key}", response_model=Matches)
def matches(key: UUID, actor: Admin, db: DB):
    c = find(db, actor, key)
    link = db.get(ReviewLink, key)
    location = func.lower(C.locality) == c.locality.lower()
    if c.ward:
        location = or_(location, C.ward == c.ward)
    rows = db.scalars(
        select(C)
        .where(
            C.city == c.city,
            C.municipality == c.municipality,
            C.id != key,
            C.category == c.category,
            location,
            C.created_at.between(
                c.created_at - timedelta(days=30), c.created_at + timedelta(days=30)
            ),
        )
        .order_by(C.created_at.desc(), C.id)
        .limit(50)
    ).all()
    return dict(
        candidates=rank(c.description, rows)[:10],
        linked=link.target if link else None,
        reason=link.reason if link else None,
    )


@router.post("/matches/{key}", status_code=204)
def link(key: UUID, body: Pair, actor: Admin, db: DB):
    if key == body.target:
        raise HTTPException(422, "Select another report")
    pair = db.scalars(
        select(C).where(C.id.in_([key, body.target])).order_by(C.id).with_for_update()
    ).all()
    if (
        len(pair) != 2
        or pair[0].municipality != pair[1].municipality
        or pair[0].category != pair[1].category
    ):
        raise HTTPException(422, "Incompatible reports")
    if db.scalar(
        select(ReviewLink).where(
            or_(ReviewLink.source.in_([key, body.target]), ReviewLink.target == key)
        )
    ):
        raise HTTPException(409, "Already linked or a primary report")
    db.add(
        ReviewLink(
            source=key, target=body.target, reviewer=actor.id, reason=body.reason
        )
    )
    db.add(
        Audit(actor_id=actor.id, complaint_id=key, action="linked." + str(body.target))
    )
    db.commit()


@router.post("/matches/{key}/undo", status_code=204)
def undo(key: UUID, actor: Admin, db: DB):
    link = db.scalar(
        delete(ReviewLink).where(ReviewLink.source == key).returning(ReviewLink.target)
    )
    if not link:
        raise HTTPException(404, "No link")
    db.add(Audit(actor_id=actor.id, complaint_id=key, action="unlinked." + str(link)))
    db.commit()


class Trend(Contract):
    month: str
    category: str
    count: int


class Cell(Contract):
    group: int | None
    lat: float
    lon: float
    count: int


class Summary(Contract):
    reports: int
    links: int
    trends: list[Trend]
    cells: list[Cell]


@router.post("/summary", response_model=Summary)
def summary(actor: Admin, db: DB, export: bool = False):
    instant = (
        func.timezone("Asia/Kolkata", C.created_at)
        if db.bind.dialect.name == "postgresql"
        else func.datetime(C.created_at, "+330 minutes")
    )
    month = func.substr(cast(instant, String), 1, 7)
    trends = (
        db.execute(
            select(
                month.label("month"),
                C.category,
                func.count().label("count"),
                func.count(func.distinct(C.owner_id)).label("reporters"),
            )
            .group_by(month, C.category)
            .order_by(month.desc(), C.category)
        )
        .mappings()
        .all()
    )
    # Fixed 0.05-degree cells around Kolkata. No precise coordinates in the response.
    lat = func.floor(C.latitude * 20)
    lon = func.floor(C.longitude * 20)
    rows = db.execute(
        select(lat, lon, func.count())
        .where(
            C.city == "Kolkata",
            and_(
                C.latitude.between(22.4, 22.74999), C.longitude.between(88.2, 88.54999)
            ),
        )
        .group_by(lat, lon)
        .having(func.count(func.distinct(C.owner_id)) >= 5)
    ).all()
    cells = [dict(lat=float(y) / 20, lon=float(x) / 20, count=n) for y, x, n in rows]
    for cell, group in zip(cells, groups(cells), strict=True):
        cell["group"] = group
    links = db.scalar(select(func.count()).select_from(ReviewLink))
    if export:
        db.add(Audit(actor_id=actor.id, action="analytics_export"))
        db.commit()
    return dict(
        reports=sum(r["count"] for r in trends),
        links=links,
        trends=[
            dict(month=r["month"], category=r["category"], count=r["count"])
            for r in trends
            if r["reporters"] >= 5
        ],
        cells=cells,
    )
