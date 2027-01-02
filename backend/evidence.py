"""Atomic browser submissions. An observation never changes a platform status."""

from base64 import b64decode
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, HTTPException, Response
from pydantic import Field, StringConstraints
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from backend.accounts import DB, Actor
from backend.complaints import find, record
from backend.contracts import Case, Contract, Name, Report, Timestamp
from backend.models import Audit, Complaint, Observation, Photo, User
from backend.photos import MAX_UPLOAD, clean_photo

router = APIRouter(tags=["Citizen evidence"])


class ImageInput(Contract):
    image: str | None = Field(default=None, max_length=5592440)

    def jpeg(self):
        if self.image is None:
            return None
        header, _, content = self.image.partition(",")
        if header not in {"data:image/png;base64", "data:image/jpeg;base64"}:
            raise HTTPException(415, "Unsupported photograph")
        try:
            data = b64decode(content, validate=True)
        except ValueError:
            raise HTTPException(422, "Invalid encoding") from None
        if len(data) > MAX_UPLOAD:
            raise HTTPException(413, "Image too large")
        return clean_photo(data, header[5:-7])


class Upload(ImageInput):
    id: UUID


class Submission(Upload):
    report: Report


class Follow(Upload):
    note: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)
    ]
    reference: Name | None = None


class ObservationView(Contract):
    id: UUID
    note: str
    reference: str | None
    created_at: Timestamp
    photo: bool


class Evidence(Contract):
    photo: bool
    observations: list[ObservationView]


def lock_citizen(db, actor):
    if actor.role != "citizen":
        raise HTTPException(403, "Citizen required")
    db.scalar(select(User.id).where(User.id == actor.id).with_for_update())


@router.post("/reports", response_model=Case)
def create(body: Submission, db: DB, actor: Actor):
    lock_citizen(db, actor)
    prior = db.get(Complaint, body.id)
    if prior:
        if (
            prior.owner_id == actor.id
            and all(getattr(prior, k) == v for k, v in body.report.model_dump().items())
            and body.jpeg()
            == db.scalar(select(Photo.jpeg).where(Photo.complaint_id == prior.id))
        ):
            return prior
        raise HTTPException(
            409, "Submission conflict. Check your saved reports before retrying."
        )
    if (
        db.scalar(
            select(func.count())
            .select_from(Complaint)
            .where(Complaint.owner_id == actor.id)
        )
        >= 100
    ):
        raise HTTPException(409, "Local report quota reached")
    jpeg = body.jpeg()
    item = Complaint(id=body.id, owner_id=actor.id, **body.report.model_dump())
    db.add(item)
    try:
        db.flush()
        if jpeg:
            db.add(Photo(complaint_id=item.id, jpeg=jpeg))
            db.add(Audit(action="photo_added", actor_id=actor.id, complaint_id=item.id))
        record(db, actor, item)
    except IntegrityError:
        raise HTTPException(409, "Submission key conflict") from None
    return item


@router.post("/complaints/{case_id}/observations", status_code=204)
def follow(case_id: UUID, body: Follow, actor: Actor, db: DB):
    lock_citizen(db, actor)
    item = find(db, actor, case_id, lock=True)
    previous = db.get(Observation, body.id)
    if previous:
        if (
            previous.complaint_id == case_id
            and previous.note == body.note
            and previous.reference == body.reference
            and previous.jpeg == body.jpeg()
        ):
            return
        raise HTTPException(
            409, "Update conflict. Check the saved history before retrying."
        )
    if (
        db.scalar(
            select(func.count())
            .select_from(Observation)
            .where(Observation.complaint_id == case_id)
        )
        >= 20
    ):
        raise HTTPException(409, "Local update quota reached")
    db.add(
        Observation(
            id=body.id,
            complaint_id=item.id,
            note=body.note,
            reference=body.reference,
            jpeg=body.jpeg(),
        )
    )
    db.add(Audit(action="follow_up", actor_id=actor.id, complaint_id=item.id))
    try:
        db.commit()
    except IntegrityError:
        raise HTTPException(409, "Update key conflict") from None


@router.get("/complaints/{case_id}/observations", response_model=Evidence)
def observations(case_id: UUID, db: DB, actor: Actor):
    find(db, actor, case_id)
    o = Observation
    rows = (
        db.execute(
            select(
                o.id,
                o.note,
                o.reference,
                o.created_at,
                o.jpeg.is_not(None).label("photo"),
            )
            .where(o.complaint_id == case_id)
            .order_by(o.created_at.desc())
        )
        .mappings()
        .all()
    )
    return dict(
        photo=db.scalar(select(Photo.complaint_id).where(Photo.complaint_id == case_id))
        is not None,
        observations=rows,
    )


@router.get("/complaints/{case_id}/observations/{key}/photo")
def download(case_id: UUID, key: UUID, db: DB, actor: Actor):
    find(db, actor, case_id)
    jpeg = db.scalar(
        select(Observation.jpeg).where(
            Observation.id == key, Observation.complaint_id == case_id
        )
    )
    if not jpeg:
        raise HTTPException(404, "Photo unavailable")
    db.add(Audit(action="follow_photo_read", actor_id=actor.id, complaint_id=case_id))
    db.commit()
    return Response(jpeg, media_type="image/jpeg")
