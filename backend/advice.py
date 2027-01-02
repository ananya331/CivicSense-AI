"""Optional category guidance. No external calls or persisted inference inputs."""

import logging
from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import Field

from backend.accounts import Actor
from backend.contracts import Category, Contract
from backend.evidence import ImageInput

router = APIRouter(prefix="/reports", tags=["Optional guidance"])
logger = logging.getLogger("civic.guidance")


class Draft(ImageInput):
    description: str = Field(max_length=3000)
    language: Literal["en", "hi", "bn"]


class Recommendation(Contract):
    category: Category
    explanation: str = Field(min_length=1, max_length=400)
    limitations: str = Field(min_length=1, max_length=400)
    version: str = Field(min_length=1, max_length=80)


def citizen(actor):
    if actor.role != "citizen":
        raise HTTPException(403, "Citizen required")


@router.get("/suggestion")
def capability(request: Request, actor: Actor) -> dict[str, bool]:
    citizen(actor)
    return {"available": request.app.state.adviser is not None}


@router.post("/suggestion")
def suggest(body: Draft, request: Request, actor: Actor) -> Recommendation | None:
    citizen(actor)
    adapter = request.app.state.adviser
    if adapter is None:
        return None
    jpeg = body.jpeg()
    if not jpeg and not body.description.strip():
        return None
    try:
        result = adapter.suggest(body.description.strip(), body.language, jpeg)
        if result is None or result.category is None:
            logger.info("category_abstained")
            return None
        response = Recommendation(
            category=result.category,
            explanation=result.explanation,
            limitations=result.limitations,
            version=result.model_version,
        )
    except Exception:
        # Adapter exceptions may contain private input. Never log their text.
        logger.warning("category_unavailable")
        return None
    logger.info("category_returned")
    return response
