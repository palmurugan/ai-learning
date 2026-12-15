from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from support_rag.db.session import SessionLocal
from support_rag.repositories import SqlAlchemyTicketRepository, TicketRepository
from support_rag.services import TicketService


async def get_session() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session


def get_ticket_repository(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> TicketRepository:
    return SqlAlchemyTicketRepository(session)


def get_ticket_service(
    repository: Annotated[TicketRepository, Depends(get_ticket_repository)],
) -> TicketService:
    return TicketService(repository)


TicketServiceDep = Annotated[TicketService, Depends(get_ticket_service)]
