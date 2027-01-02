"""Citizen records only. No dependency on the annotation store."""

from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    null,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def now() -> datetime:
    return datetime.now(UTC)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "accounts"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    password_hash: Mapped[str]
    last_factor: Mapped[int | None] = mapped_column(server_default=null())
    role: Mapped[str] = mapped_column(String(12), server_default="citizen")
    __table_args__ = (
        CheckConstraint("role IN ('citizen','admin')", name="valid_role"),
    )


class Challenge(Base):
    __tablename__ = "challenges"
    digest: Mapped[str] = mapped_column(String(64), primary_key=True)
    email: Mapped[str] = mapped_column(String(254))
    purpose: Mapped[str] = mapped_column(String(8))
    expires: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    __table_args__ = (UniqueConstraint("email", "purpose"),)


class ReviewLink(Base):
    __tablename__ = "review_links"
    source: Mapped[UUID] = mapped_column(ForeignKey("complaints.id"), primary_key=True)
    target: Mapped[UUID] = mapped_column(ForeignKey("complaints.id"))
    reviewer: Mapped[UUID] = mapped_column(ForeignKey("accounts.id"))
    reason: Mapped[str] = mapped_column(String(300))


class Login(Base):
    activity: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    second_factor: Mapped[bool] = mapped_column(default=False)
    __tablename__ = "sessions"
    digest: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("accounts.id"), index=True)
    expires: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)


class Complaint(Base):
    __tablename__ = "complaints"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    owner_id: Mapped[UUID] = mapped_column(ForeignKey("accounts.id"))
    category: Mapped[str] = mapped_column(String(32))
    description: Mapped[str] = mapped_column(String(3000))
    status: Mapped[str] = mapped_column(String(20), default="submitted")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    region: Mapped[str] = mapped_column(String(100))
    region_type: Mapped[str] = mapped_column(String(20))
    city: Mapped[str] = mapped_column(String(100))
    municipality: Mapped[str] = mapped_column(String(100))
    locality: Mapped[str] = mapped_column(String(120))
    ward: Mapped[str | None] = mapped_column(String(32))
    pin: Mapped[str | None] = mapped_column(String(6))
    latitude: Mapped[float | None]
    longitude: Mapped[float | None]
    __table_args__ = (
        Index("owner_created", "owner_id", "created_at"),
        Index("queue_status", "status", "category", "created_at"),
        Index("city_ward", "city", "ward"),
        CheckConstraint(
            "status IN ('submitted','in_review','resolved','rejected')",
            name="valid_status",
        ),
        CheckConstraint(
            "region_type IN ('state','union_territory')", name="valid_region"
        ),
        CheckConstraint(
            "category IN ('pothole','road_damage','garbage','drainage','streetlight','other')",
            name="valid_category",
        ),
        CheckConstraint(
            "(latitude IS NULL AND longitude IS NULL) OR (latitude IS NOT NULL AND longitude IS NOT NULL AND latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180)",
            name="coordinate_pair",
        ),
        CheckConstraint("pin IS NULL OR length(pin)=6", name="pin_length"),
    )


class Change(Base):
    __tablename__ = "status_history"
    id: Mapped[int] = mapped_column(primary_key=True)
    complaint_id: Mapped[UUID] = mapped_column(ForeignKey("complaints.id"), index=True)
    actor_id: Mapped[UUID] = mapped_column(ForeignKey("accounts.id"))
    status: Mapped[str] = mapped_column(String(20))
    note: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    __table_args__ = (
        UniqueConstraint("complaint_id", "status", name="once_per_stage"),
    )


class Photo(Base):
    __tablename__ = "photos"
    complaint_id: Mapped[UUID] = mapped_column(
        ForeignKey("complaints.id"), primary_key=True
    )
    jpeg: Mapped[bytes]


class Audit(Base):
    __tablename__ = "audit_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    actor_id: Mapped[UUID | None] = mapped_column(ForeignKey("accounts.id"))
    complaint_id: Mapped[UUID | None] = mapped_column(ForeignKey("complaints.id"))
    action: Mapped[str] = mapped_column(String(48))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=now, index=True
    )


class Observation(Base):
    __tablename__ = "observations"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    complaint_id: Mapped[UUID] = mapped_column(ForeignKey("complaints.id"), index=True)
    note: Mapped[str] = mapped_column(String(1000))
    reference: Mapped[str | None] = mapped_column(String(100))
    jpeg: Mapped[bytes | None] = mapped_column(deferred=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
