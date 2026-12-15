import uuid

from support_rag.core.exceptions import TicketNotFoundError
from support_rag.models import Ticket
from support_rag.repositories import TicketRepository
from support_rag.schemas import ResolutionUpdate, TicketCreate


class TicketService:
    """Ticket use cases. Knows nothing about HTTP or the database engine."""

    def __init__(self, repository: TicketRepository) -> None:
        self._repository = repository

    async def create_ticket(self, payload: TicketCreate) -> Ticket:
        return await self._repository.add(Ticket(**payload.model_dump()))

    async def get_ticket(self, ticket_id: uuid.UUID) -> Ticket:
        ticket = await self._repository.get(ticket_id)
        if ticket is None:
            raise TicketNotFoundError(ticket_id)
        return ticket

    async def list_tickets(self, limit: int = 20, offset: int = 0) -> list[Ticket]:
        return await self._repository.list(limit=limit, offset=offset)

    async def resolve_ticket(self, ticket_id: uuid.UUID, payload: ResolutionUpdate) -> Ticket:
        ticket = await self.get_ticket(ticket_id)
        ticket.resolve(payload.resolution)
        return await self._repository.update(ticket)
