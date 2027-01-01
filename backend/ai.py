"""Optional future adapters only. Submission never calls a predictor."""

from dataclasses import dataclass
from typing import Literal, Protocol, Sequence
from uuid import UUID

from backend.contracts import Category, Report


@dataclass(frozen=True)
class Detection:
    label: Literal["pothole", "road_damage", "garbage"]
    pixel_box: tuple[int, int, int, int]
    score: float


@dataclass(frozen=True)
class Suggestion:
    model_version: str
    explanation: str
    limitations: str
    category: Category | None = None
    detections: tuple[Detection, ...] = ()
    estimated_hours: float | None = None


class Adviser(Protocol):
    def suggest(
        self, report: Report, language: str | None, jpeg: bytes | None
    ) -> Suggestion | None:
        """Optional multilingual text, image or duration inference on intake data."""
        ...


class SpatialAnalysis(Protocol):
    def cluster(
        self, points: Sequence[tuple[UUID, float, float]]
    ) -> dict[UUID, int | None]:
        """Use authorized complaint coordinates only."""
        ...
