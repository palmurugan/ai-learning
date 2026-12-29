from collections.abc import AsyncIterator
from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from support_rag.core.config import get_settings
from support_rag.db.session import SessionLocal
from support_rag.repositories import (
    SqlAlchemySuggestionRepository,
    SqlAlchemyTicketRepository,
    SuggestionRepository,
    TicketRepository,
)
from support_rag.services import (
    Embedder,
    GeminiEmbedder,
    GeminiSuggestionGenerator,
    SuggestionGenerator,
    SuggestionService,
    TicketService,
)


async def get_session() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session


def get_ticket_repository(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> TicketRepository:
    return SqlAlchemyTicketRepository(session)


@lru_cache
def get_embedder() -> Embedder:
    return GeminiEmbedder(get_settings())


@lru_cache
def get_generator() -> SuggestionGenerator:
    return GeminiSuggestionGenerator(get_settings())


def get_suggestion_repository(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> SuggestionRepository:
    return SqlAlchemySuggestionRepository(session)


def get_ticket_service(
    repository: Annotated[TicketRepository, Depends(get_ticket_repository)],
    embedder: Annotated[Embedder, Depends(get_embedder)],
    suggestions: Annotated[SuggestionRepository, Depends(get_suggestion_repository)],
) -> TicketService:
    return TicketService(repository, embedder, suggestions)


def get_suggestion_service(
    tickets: Annotated[TicketService, Depends(get_ticket_service)],
    repository: Annotated[TicketRepository, Depends(get_ticket_repository)],
    suggestions: Annotated[SuggestionRepository, Depends(get_suggestion_repository)],
    embedder: Annotated[Embedder, Depends(get_embedder)],
    generator: Annotated[SuggestionGenerator, Depends(get_generator)],
) -> SuggestionService:
    return SuggestionService(tickets, repository, suggestions, embedder, generator, get_settings())


TicketServiceDep = Annotated[TicketService, Depends(get_ticket_service)]
SuggestionServiceDep = Annotated[SuggestionService, Depends(get_suggestion_service)]
