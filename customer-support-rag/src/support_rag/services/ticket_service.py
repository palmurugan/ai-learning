import logging
import uuid
from datetime import UTC, datetime

from support_rag.core.exceptions import (
    DomainError,
    TicketAlreadyResolvedError,
    TicketNotFoundError,
)
from support_rag.models import Ticket, TicketStatus
from support_rag.repositories import SuggestionRepository, TicketRepository
from support_rag.schemas import ResolutionUpdate, TicketCreate
from support_rag.services.embedding import Embedder, apply_embedding, build_ticket_text
from support_rag.services.feedback import classify_feedback

logger = logging.getLogger(__name__)


class TicketService:
    """Ticket use cases. Knows nothing about HTTP or the database engine."""

    def __init__(
        self,
        repository: TicketRepository,
        embedder: Embedder,
        suggestion_repository: SuggestionRepository | None = None,
    ) -> None:
        self._repository = repository
        self._embedder = embedder
        self._suggestions = suggestion_repository

    async def create_ticket(self, payload: TicketCreate) -> Ticket:
        ticket = await self._repository.add(Ticket(**payload.model_dump()))
        # Embedding must never block ticket creation; a NULL vector is picked up by backfill.
        try:
            return await self.embed_ticket(ticket)
        except DomainError:
            logger.exception("Embedding failed for ticket %s; left for backfill", ticket.id)
            return ticket

    async def embed_ticket(self, ticket: Ticket) -> Ticket:
        """Compute and persist the ticket's vector. Raises EmbeddingError on provider failure."""
        text = build_ticket_text(ticket.title, ticket.description)
        vector = await self._embedder.embed_document(text)
        apply_embedding(ticket, text, vector, self._embedder.model_tag)
        return await self._repository.update(ticket)

    async def ensure_embedded(self, ticket: Ticket) -> Ticket:
        if ticket.embedding is None:
            return await self.embed_ticket(ticket)
        return ticket

    async def get_ticket(self, ticket_id: uuid.UUID) -> Ticket:
        ticket = await self._repository.get(ticket_id)
        if ticket is None:
            raise TicketNotFoundError(ticket_id)
        return ticket

    async def list_tickets(
        self, limit: int = 20, offset: int = 0, status: TicketStatus | None = None
    ) -> tuple[list[Ticket], int]:
        """Return one page of tickets plus the total number matching the filter."""
        items = await self._repository.list(limit=limit, offset=offset, status=status)
        total = await self._repository.count(status=status)
        return items, total

    async def resolve_ticket(self, ticket_id: uuid.UUID, payload: ResolutionUpdate) -> Ticket:
        ticket = await self.get_ticket(ticket_id)
        if ticket.status == TicketStatus.resolved:
            raise TicketAlreadyResolvedError(ticket_id)
        ticket.resolve(payload.resolution)
        ticket = await self._repository.update(ticket)
        await self._record_suggestion_feedback(ticket)
        # Self-heal: make sure a resolved ticket is searchable.
        try:
            return await self.ensure_embedded(ticket)
        except DomainError:
            logger.exception("Embedding failed for ticket %s; left for backfill", ticket.id)
            return ticket

    async def _record_suggestion_feedback(self, ticket: Ticket) -> None:
        if self._suggestions is None or ticket.resolution is None:
            return
        suggestion = await self._suggestions.get_latest_pending(ticket.id)
        if suggestion is None or suggestion.suggested_resolution is None:
            return
        suggestion.feedback = classify_feedback(suggestion.suggested_resolution, ticket.resolution)
        suggestion.feedback_at = datetime.now(UTC)
        await self._suggestions.update(suggestion)
