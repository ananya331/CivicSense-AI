"""Public fields are explicit. Never serialize an entire ORM object."""

from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated, Literal, Self
from uuid import UUID
from zoneinfo import ZoneInfo

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    SecretStr,
    StringConstraints,
    field_validator,
    model_validator,
)

IST = ZoneInfo("Asia/Kolkata")


def display_time(value: datetime) -> datetime:
    # SQLite fixtures drop the UTC marker.
    return (value if value.tzinfo else value.replace(tzinfo=UTC)).astimezone(IST)


Timestamp = Annotated[datetime, AfterValidator(display_time)]
Name = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", from_attributes=True)

    @field_validator("*", mode="before")
    @classmethod
    def safe_text(cls, value):
        if isinstance(value, str) and "\x00" in value:
            raise ValueError("Unsupported character")
        return value


class Credentials(Contract):
    email: EmailStr
    password: SecretStr = Field(min_length=15, max_length=128)

    @field_validator("password")
    @classmethod
    def nonblank(cls, value: SecretStr) -> SecretStr:
        if not value.get_secret_value().strip():
            raise ValueError("Blank password")
        return value


class Registration(Credentials):
    name: Name


class ProfileEdit(Contract):
    name: Name


class Profile(ProfileEdit):
    id: UUID
    email: str
    role: Literal["admin", "citizen"]


class Token(Contract):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires: Timestamp


class Category(StrEnum):
    POTHOLE = "pothole"
    ROAD = "road_damage"
    WASTE = "garbage"
    DRAIN = "drainage"
    LIGHT = "streetlight"
    OTHER = "other"


class Status(StrEnum):
    SUBMITTED = "submitted"
    REVIEW = "in_review"
    RESOLVED = "resolved"
    REJECTED = "rejected"


class Report(Contract):
    category: Category
    description: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=3000)
    ]
    region: Name = "West Bengal"
    region_type: Literal["state", "union_territory"] = "state"
    city: Name = "Kolkata"
    municipality: Name = "Kolkata Municipal Corporation"
    locality: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)
    ]
    ward: (
        Annotated[
            str, StringConstraints(strip_whitespace=True, min_length=1, max_length=32)
        ]
        | None
    ) = None
    pin: Annotated[str, Field(pattern=r"^[1-9][0-9]{5}$")] | None = None
    latitude: float | None = Field(default=None, ge=-90, le=90, strict=True)
    longitude: float | None = Field(default=None, ge=-180, le=180, strict=True)

    @model_validator(mode="after")
    def validate_location(self) -> Self:
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("Supply both coordinates or neither")
        if (
            self.city != "Kolkata"
            or self.region != "West Bengal"
            or self.region_type != "state"
            or self.municipality != "Kolkata Municipal Corporation"
        ):
            if (
                not {"region", "region_type", "city", "municipality"}
                <= self.model_fields_set
            ):
                raise ValueError(
                    "Provide all administrative fields outside the Kolkata default"
                )
        return self


class Case(Report):
    id: UUID
    created_at: Timestamp
    status: Status


class Stage(Contract):
    status: Status
    note: (
        Annotated[
            str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)
        ]
        | None
    ) = None


class Event(Stage):
    created_at: Timestamp


class Page(Contract):
    items: list[Case]
    limit: int
    offset: int
    total: int


class AuditEntry(Contract):
    id: int
    actor_id: UUID | None
    complaint_id: UUID | None
    created_at: Timestamp
    action: str
