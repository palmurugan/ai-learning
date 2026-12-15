import uuid
from abc import ABC, abstractmethod

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from support_rag.models import Ticket


class TicketRepository(ABC):
    """Persistence abstraction. Services depend on this, never on SQLAlchemy (DIP)."""

    @abstractmethod
    async def add(self, ticket: Ticket) -> Ticket: ...

    @abstractmethod
    async def get(self, ticket_id: uuid.UUID) -> Ticket | None: ...

    @abstractmethod
    async def list(self, limit: int, offset: int) -> list[Ticket]: ...

    @abstractmethod
    async def update(self, ticket: Ticket) -> Ticket: ...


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

    async def list(self, limit: int, offset: int) -> list[Ticket]:
        result = await self._session.scalars(
            select(Ticket).order_by(Ticket.created_at.desc()).limit(limit).offset(offset)
        )
        return list(result)

    async def update(self, ticket: Ticket) -> Ticket:
        await self._session.commit()
        await self._session.refresh(ticket)
        return ticket
