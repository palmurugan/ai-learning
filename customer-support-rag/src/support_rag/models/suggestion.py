import enum
import uuid
from datetime import datetime

from sqlalchemy import REAL, DateTime, Enum, ForeignKey, Index, Text, func
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from support_rag.db.base import Base


class SuggestionFeedback(enum.StrEnum):
    pending = "pending"
    accepted = "accepted"
    edited = "edited"
    rejected = "rejected"


class TicketSuggestion(Base):
    """Audit log of every suggestion shown; the data source for tuning and evaluation."""

    __tablename__ = "ticket_suggestions"
    __table_args__ = (
        Index("ix_ticket_suggestions_ticket_id", "ticket_id"),
        Index("ix_ticket_suggestions_feedback", "feedback"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ticket_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tickets.id", ondelete="CASCADE")
    )
    suggested_resolution: Mapped[str | None] = mapped_column(Text)
    confidence: Mapped[str | None] = mapped_column(Text)
    source_ticket_ids: Mapped[list[uuid.UUID]] = mapped_column(ARRAY(UUID(as_uuid=True)))
    top_similarity: Mapped[float] = mapped_column(REAL)
    retrieval_config: Mapped[dict] = mapped_column(JSONB)
    feedback: Mapped[SuggestionFeedback] = mapped_column(
        Enum(SuggestionFeedback, name="suggestion_feedback"), default=SuggestionFeedback.pending
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    feedback_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
