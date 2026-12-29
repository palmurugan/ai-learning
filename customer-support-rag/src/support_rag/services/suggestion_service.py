import logging
import uuid
from datetime import UTC, datetime

from support_rag.core.config import Settings
from support_rag.core.exceptions import GenerationError, SuggestionNotFoundError
from support_rag.models import SuggestionFeedback, TicketSuggestion
from support_rag.repositories import SuggestionRepository, TicketRepository
from support_rag.schemas import (
    DebugMatch,
    DebugSearchOut,
    SimilarTicketOut,
    SuggestionOut,
)
from support_rag.services.embedding import Embedder
from support_rag.services.generation import SuggestionGenerator
from support_rag.services.prompts import PROMPT_VERSION
from support_rag.services.ticket_service import TicketService

logger = logging.getLogger(__name__)


class SuggestionService:
    """Retrieval (similar resolved tickets) plus LLM synthesis of a suggested resolution."""

    def __init__(
        self,
        tickets: TicketService,
        repository: TicketRepository,
        suggestions: SuggestionRepository,
        embedder: Embedder,
        generator: SuggestionGenerator,
        settings: Settings,
    ) -> None:
        self._tickets = tickets
        self._repository = repository
        self._suggestions = suggestions
        self._embedder = embedder
        self._generator = generator
        self._settings = settings

    async def _search(
        self, vector: list[float], limit: int, exclude_id: uuid.UUID | None = None
    ) -> list[SimilarTicketOut]:
        hits = await self._repository.search_similar(vector, limit=limit, exclude_id=exclude_id)
        return [
            SimilarTicketOut(
                id=t.id,
                title=t.title,
                description=t.description,
                resolution=t.resolution,
                similarity=similarity,
                resolved_at=t.resolved_at,
            )
            for t, similarity in hits
            if similarity >= self._settings.similarity_threshold
        ]

    async def search(self, query: str, limit: int) -> list[SimilarTicketOut]:
        vector = await self._embedder.embed_query(query)
        return await self._search(vector, limit)

    async def debug_search(
        self, query: str, limit: int, threshold: float | None = None
    ) -> DebugSearchOut:
        """Raw top-k by cosine similarity with no threshold filtering, to validate retrieval."""
        threshold = self._settings.similarity_threshold if threshold is None else threshold
        vector = await self._embedder.embed_query(query)
        hits = await self._repository.search_similar(vector, limit=limit)
        return DebugSearchOut(
            query=query,
            embedding_model=self._embedder.model_tag,
            threshold=threshold,
            results=[
                DebugMatch(
                    id=t.id,
                    title=t.title,
                    description=t.description,
                    resolution=t.resolution,
                    similarity=similarity,
                    resolved_at=t.resolved_at,
                    distance=1 - similarity,
                    above_threshold=similarity >= threshold,
                )
                for t, similarity in hits
            ],
        )

    async def suggest(self, ticket_id: uuid.UUID) -> SuggestionOut:
        ticket = await self._tickets.get_ticket(ticket_id)
        ticket = await self._tickets.ensure_embedded(ticket)
        assert ticket.embedding is not None
        matches = await self._search(
            list(ticket.embedding), self._settings.suggestion_top_k, exclude_id=ticket.id
        )
        if not matches:
            return SuggestionOut(
                suggestion_id=None, suggested_resolution=None, confidence=None, matches=[]
            )

        generated = None
        try:
            generated = await self._generator.generate(
                ticket.title, ticket.description, matches[: self._settings.suggestion_context_k]
            )
        except GenerationError:
            logger.exception("Generation failed for ticket %s; returning matches only", ticket.id)

        suggested = generated.suggested_resolution if generated else None
        record = await self._suggestions.add(
            TicketSuggestion(
                ticket_id=ticket.id,
                suggested_resolution=suggested,
                confidence=generated.confidence if generated else None,
                source_ticket_ids=[m.id for m in matches],
                top_similarity=matches[0].similarity,
                retrieval_config={
                    "top_k": self._settings.suggestion_top_k,
                    "context_k": self._settings.suggestion_context_k,
                    "threshold": self._settings.similarity_threshold,
                    "embedding_model": self._embedder.model_tag,
                    "generation_model": self._generator.model_name,
                    "prompt_version": PROMPT_VERSION,
                },
            )
        )
        return SuggestionOut(
            suggestion_id=record.id,
            suggested_resolution=suggested,
            confidence=record.confidence,
            matches=matches,
            generation_error=generated is None,
        )

    async def record_feedback(
        self, ticket_id: uuid.UUID, suggestion_id: uuid.UUID, feedback: SuggestionFeedback
    ) -> None:
        suggestion = await self._suggestions.get(suggestion_id)
        if suggestion is None or suggestion.ticket_id != ticket_id:
            raise SuggestionNotFoundError(suggestion_id)
        suggestion.feedback = feedback
        suggestion.feedback_at = datetime.now(UTC)
        await self._suggestions.update(suggestion)
