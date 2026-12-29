from __future__ import annotations

import uuid
from abc import ABC, abstractmethod

from sqlalchemy import func, or_, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from support_rag.models import Ticket, TicketStatus


class TicketRepository(ABC):
    """Persistence abstraction. Services depend on this, never on SQLAlchemy (DIP)."""

    @abstractmethod
    async def add(self, ticket: Ticket) -> Ticket: ...

    @abstractmethod
    async def get(self, ticket_id: uuid.UUID) -> Ticket | None: ...

    @abstractmethod
    async def list(
        self, limit: int, offset: int, status: TicketStatus | None = None
    ) -> list[Ticket]: ...

    @abstractmethod
    async def count(self, status: TicketStatus | None = None) -> int: ...

    @abstractmethod
    async def update(self, ticket: Ticket) -> Ticket: ...

    @abstractmethod
    async def search_similar(
        self, embedding: list[float], limit: int, exclude_id: uuid.UUID | None = None
    ) -> list[tuple[Ticket, float]]:
        """Resolved tickets closest to `embedding` as (ticket, cosine similarity), best first."""

    @abstractmethod
    async def list_needing_embedding(
        self, limit: int, current_model: str | None = None
    ) -> list[Ticket]:
        """Tickets without a vector, or (if `current_model` is set) with a stale one."""


class SqlAlchemyTicketRepository(TicketRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, ticket: Ticket) -> Ticket:
        self._session.add(ticket)
        await self._session.commit()
        await self._session.refresh(ticket)
        return ticket

    async def get(self, ticket_id: uuid.UUID) -> Ticket | None:
        return await self._session.get(Ticket, ticket_id)

    async def list(
        self, limit: int, offset: int, status: TicketStatus | None = None
    ) -> list[Ticket]:
        query = select(Ticket).order_by(Ticket.created_at.desc()).limit(limit).offset(offset)
        if status is not None:
            query = query.where(Ticket.status == status)
        return list(await self._session.scalars(query))

    async def count(self, status: TicketStatus | None = None) -> int:
        query = select(func.count()).select_from(Ticket)
        if status is not None:
            query = query.where(Ticket.status == status)
        return await self._session.scalar(query) or 0

    async def update(self, ticket: Ticket) -> Ticket:
        await self._session.commit()
        await self._session.refresh(ticket)
        return ticket

    async def search_similar(
        self, embedding: list[float], limit: int, exclude_id: uuid.UUID | None = None
    ) -> list[tuple[Ticket, float]]:
        distance = Ticket.embedding.cosine_distance(embedding)
        # The WHERE must repeat the partial HNSW index predicate for the planner to use it.
        query = (
            select(Ticket, (1 - distance).label("similarity"))
            .where(Ticket.status == TicketStatus.resolved, Ticket.embedding.is_not(None))
            .order_by(distance)
            .limit(limit)
        )
        if exclude_id is not None:
            query = query.where(Ticket.id != exclude_id)
        await self._session.execute(text("SET LOCAL hnsw.ef_search = 40"))
        rows = await self._session.execute(query)
        return [(ticket, float(similarity)) for ticket, similarity in rows]

    async def list_needing_embedding(
        self, limit: int, current_model: str | None = None
    ) -> list[Ticket]:
        condition = Ticket.embedding.is_(None)
        if current_model is not None:
            condition = or_(condition, Ticket.embedding_model != current_model)
        query = select(Ticket).where(condition).order_by(Ticket.created_at).limit(limit)
        return list(await self._session.scalars(query))
