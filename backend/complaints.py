from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, HTTPException, Query, Request, Response
from sqlalchemy import String, cast, func, or_, select

from backend.accounts import DB, Actor, Admin
from backend.contracts import (
    AuditEntry,
    Case,
    Category,
    Event,
    Page,
    Report,
    Stage,
    Status,
)
from backend.models import Audit, Change, Complaint, Photo, User
from backend.photos import clean_photo

router = APIRouter(tags=["Independent civic reporting"])
legacy = APIRouter(tags=["M5 fixture writes"])
Limit = Annotated[int, Query(ge=1, le=50)]
Offset = Annotated[int, Query(ge=0, le=100000)]
NEXT = {
    Status.SUBMITTED: {Status.REVIEW, Status.REJECTED},
    Status.REVIEW: {Status.RESOLVED, Status.REJECTED},
}


def owned(actor: User):
    query = select(Complaint)
    return (
        query if actor.role == "admin" else query.where(Complaint.owner_id == actor.id)
    )


def find(db: DB, actor: User, case_id: UUID, *, lock: bool = False) -> Complaint:
    query = owned(actor).where(Complaint.id == case_id)
    item = db.scalar(query.with_for_update() if lock else query)
    if not item:
        raise HTTPException(404, "Complaint unavailable")
    return item


def record(db: DB, actor: User, item: Complaint, note: str | None = None):
    db.add(
        Change(complaint_id=item.id, actor_id=actor.id, status=item.status, note=note)
    )
    db.add(
        Audit(complaint_id=item.id, actor_id=actor.id, action="status." + item.status)
    )
    db.commit()


@router.get("/categories")
def categories() -> list[Category]:
    return list(Category)


@legacy.post("/complaints", response_model=Case, status_code=201)
def submit(body: Report, actor: Actor, db: DB):
    item = Complaint(owner_id=actor.id, **body.model_dump())
    db.add(item)
    db.flush()
    record(db, actor, item)
    return item


@router.get("/complaints", response_model=Page)
def listing(
    actor: Actor,
    db: DB,
    limit: Limit = 20,
    offset: Offset = 0,
    q: Annotated[str | None, Query(max_length=100, pattern=r"^[^\x00]+$")] = None,
    status: Status | None = None,
    category: Category | None = None,
    city: Annotated[str | None, Query(max_length=100, pattern=r"^[^\x00]+$")] = None,
    ward: Annotated[str | None, Query(max_length=32, pattern=r"^[^\x00]+$")] = None,
):
    query = owned(actor)
    if q:
        term = q.strip().lower().removeprefix("cs-")
        query = query.where(
            or_(
                func.lower(Complaint.locality).contains(term, autoescape=True),
                func.lower(Complaint.description).contains(term, autoescape=True),
                cast(Complaint.id, String).contains(
                    term.replace("-", ""), autoescape=True
                ),
                cast(Complaint.id, String).contains(term, autoescape=True),
            )
        )
    for column, value in [
        (Complaint.status, status),
        (Complaint.category, category),
        (Complaint.city, city),
        (Complaint.ward, ward),
    ]:
        if value is not None:
            query = query.where(column == value)
    count = db.scalar(select(func.count()).select_from(query.subquery()))
    items = db.scalars(
        query.order_by(Complaint.created_at.desc(), Complaint.id)
        .limit(limit)
        .offset(offset)
    ).all()
    return dict(items=items, total=count, limit=limit, offset=offset)


@router.get("/complaints/{case_id}", response_model=Case)
def detail(case_id: UUID, actor: Actor, db: DB):
    return find(db, actor, case_id)


@router.get("/complaints/{case_id}/history", response_model=list[Event])
def history(case_id: UUID, actor: Actor, db: DB):
    find(db, actor, case_id)
    return db.scalars(
        select(Change).where(Change.complaint_id == case_id).order_by(Change.id)
    ).all()


@router.patch("/complaints/{case_id}/status", response_model=Case)
def update(case_id: UUID, body: Stage, actor: Admin, db: DB):
    item = find(db, actor, case_id, lock=True)
    if body.status not in NEXT.get(item.status, set()):
        raise HTTPException(409, "Invalid status transition")
    if body.status == Status.REJECTED and not body.note:
        raise HTTPException(422, "Give a reason for rejection")
    item.status = body.status
    record(db, actor, item, body.note)
    return item


@legacy.post(
    "/complaints/{case_id}/photo",
    status_code=204,
    openapi_extra={
        "requestBody": {
            "content": {"image/png": {"schema": {"type": "string", "format": "binary"}}}
        }
    },
)
def upload(
    case_id: UUID,
    request: Request,
    actor: Actor,
    db: DB,
    raw: Annotated[bytes, Body(media_type="image/jpeg")],
):
    item = find(db, actor, case_id, lock=True)
    if actor.id != item.owner_id:
        raise HTTPException(403, "Only the submitter can attach a photograph")
    if item.status != "submitted" or db.get(Photo, case_id):
        raise HTTPException(409, "Photo upload unavailable")
    data = clean_photo(raw, request.headers.get("content-type", ""))
    db.add(Photo(complaint_id=case_id, jpeg=data))
    db.add(Audit(actor_id=actor.id, complaint_id=case_id, action="photo_added"))
    db.commit()


@router.get(
    "/complaints/{case_id}/photo",
    response_class=Response,
    responses={200: {"content": {"image/jpeg": {}}}},
)
def download(case_id: UUID, actor: Actor, db: DB):
    find(db, actor, case_id)
    photo = db.get(Photo, case_id)
    if not photo:
        raise HTTPException(404, "Photograph unavailable")
    db.add(Audit(actor_id=actor.id, complaint_id=case_id, action="photo_read"))
    db.commit()
    return Response(photo.jpeg, media_type="image/jpeg")


@router.get("/admin/audit", response_model=list[AuditEntry])
def audit(actor: Admin, db: DB, limit: Limit = 20, offset: Offset = 0):
    return db.scalars(
        select(Audit).order_by(Audit.id.desc()).offset(offset).limit(limit)
    ).all()
