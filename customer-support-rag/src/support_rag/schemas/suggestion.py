import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    limit: int = Field(default=5, ge=1, le=20)


class SimilarTicketOut(BaseModel):
    id: uuid.UUID
    title: str
    description: str
    resolution: str | None
    similarity: float
    resolved_at: datetime | None


class DebugSearchRequest(SearchRequest):
    # Overrides SIMILARITY_THRESHOLD for the above_threshold flag only; nothing is filtered out.
    threshold: float | None = Field(default=None, ge=0, le=1)


class DebugMatch(SimilarTicketOut):
    distance: float
    above_threshold: bool


class DebugSearchOut(BaseModel):
    query: str
    embedding_model: str
    threshold: float
    results: list[DebugMatch]


class SuggestionOut(BaseModel):
    suggestion_id: uuid.UUID | None
    suggested_resolution: str | None
    confidence: str | None
    matches: list[SimilarTicketOut]
    generation_error: bool = False


class FeedbackIn(BaseModel):
    feedback: Literal["accepted", "rejected"]
