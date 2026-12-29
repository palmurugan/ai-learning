import uuid
from abc import ABC, abstractmethod

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from support_rag.models import SuggestionFeedback, TicketSuggestion


class SuggestionRepository(ABC):
    @abstractmethod
    async def add(self, suggestion: TicketSuggestion) -> TicketSuggestion: ...

    @abstractmethod
    async def get(self, suggestion_id: uuid.UUID) -> TicketSuggestion | None: ...

    @abstractmethod
    async def get_latest_pending(self, ticket_id: uuid.UUID) -> TicketSuggestion | None: ...

    @abstractmethod
    async def update(self, suggestion: TicketSuggestion) -> TicketSuggestion: ...


class SqlAlchemySuggestionRepository(SuggestionRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, suggestion: TicketSuggestion) -> TicketSuggestion:
        self._session.add(suggestion)
        await self._session.commit()
        await self._session.refresh(suggestion)
        return suggestion

    async def get(self, suggestion_id: uuid.UUID) -> TicketSuggestion | None:
        return await self._session.get(TicketSuggestion, suggestion_id)

    async def get_latest_pending(self, ticket_id: uuid.UUID) -> TicketSuggestion | None:
        query = (
            select(TicketSuggestion)
            .where(
                TicketSuggestion.ticket_id == ticket_id,
                TicketSuggestion.feedback == SuggestionFeedback.pending,
                TicketSuggestion.suggested_resolution.is_not(None),
            )
            .order_by(TicketSuggestion.created_at.desc())
            .limit(1)
        )
        return await self._session.scalar(query)

    async def update(self, suggestion: TicketSuggestion) -> TicketSuggestion:
        await self._session.commit()
        await self._session.refresh(suggestion)
        return suggestion
