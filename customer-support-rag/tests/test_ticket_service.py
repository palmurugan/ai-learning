import uuid

import pytest

from support_rag.core.exceptions import TicketNotFoundError
from support_rag.models import Ticket, TicketStatus
from support_rag.repositories import TicketRepository
from support_rag.schemas import ResolutionUpdate, TicketCreate
from support_rag.services import TicketService


class InMemoryTicketRepository(TicketRepository):
    """Test double: the service depends only on the TicketRepository abstraction."""

    def __init__(self) -> None:
        self._items: dict[uuid.UUID, Ticket] = {}

    async def add(self, ticket: Ticket) -> Ticket:
        ticket.id = uuid.uuid4()
        ticket.status = TicketStatus.open
        self._items[ticket.id] = ticket
        return ticket

    async def get(self, ticket_id):
        return self._items.get(ticket_id)

    async def list(self, limit, offset):
        return list(self._items.values())[offset : offset + limit]

    async def update(self, ticket: Ticket) -> Ticket:
        return ticket


@pytest.fixture
def service() -> TicketService:
    return TicketService(InMemoryTicketRepository())


async def test_create_ticket_is_open(service):
    ticket = await service.create_ticket(TicketCreate(title="Login", description="Cannot log in"))
    assert ticket.status == TicketStatus.open
    assert ticket.resolution is None


async def test_resolve_ticket(service):
    ticket = await service.create_ticket(TicketCreate(title="Login", description="Cannot log in"))
    resolved = await service.resolve_ticket(
        ticket.id, ResolutionUpdate(resolution="Reset password")
    )
    assert resolved.status == TicketStatus.resolved
    assert resolved.resolution == "Reset password"
    assert resolved.resolved_at is not None


async def test_get_missing_ticket_raises(service):
    with pytest.raises(TicketNotFoundError):
        await service.get_ticket(uuid.uuid4())
