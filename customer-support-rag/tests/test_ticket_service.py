import hashlib
import math
import uuid

import pytest

from support_rag.core.exceptions import (
    EmbeddingError,
    TicketAlreadyResolvedError,
    TicketNotFoundError,
)
from support_rag.models import Ticket, TicketStatus
from support_rag.repositories import TicketRepository
from support_rag.schemas import ResolutionUpdate, TicketCreate
from support_rag.services import Embedder, TicketService


def _cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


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

    def _filtered(self, status):
        return [t for t in self._items.values() if status is None or t.status == status]

    async def list(self, limit, offset, status=None):
        return self._filtered(status)[offset : offset + limit]

    async def count(self, status=None):
        return len(self._filtered(status))

    async def update(self, ticket: Ticket) -> Ticket:
        return ticket

    async def search_similar(self, embedding, limit, exclude_id=None):
        hits = [
            (t, _cosine(embedding, t.embedding))
            for t in self._items.values()
            if t.status == TicketStatus.resolved and t.embedding is not None and t.id != exclude_id
        ]
        return sorted(hits, key=lambda h: h[1], reverse=True)[:limit]

    async def list_needing_embedding(self, limit, current_model=None):
        return [
            t
            for t in self._items.values()
            if t.embedding is None or (current_model and t.embedding_model != current_model)
        ][:limit]


class FakeEmbedder(Embedder):
    """Deterministic bag-of-words vectors: texts sharing words are similar."""

    model_tag = "fake@16"

    def __init__(self, fail: bool = False) -> None:
        self.fail = fail

    def _vector(self, text: str) -> list[float]:
        if self.fail:
            raise EmbeddingError("boom")
        vector = [0.0] * 16
        for word in text.lower().split():
            vector[int(hashlib.md5(word.encode()).hexdigest(), 16) % 16] += 1.0
        return vector

    async def embed_documents(self, texts):
        return [self._vector(t) for t in texts]

    async def embed_query(self, text):
        return self._vector(text)


@pytest.fixture
def service() -> TicketService:
    return TicketService(InMemoryTicketRepository(), FakeEmbedder())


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


async def test_resolve_already_resolved_ticket_raises(service):
    ticket = await service.create_ticket(TicketCreate(title="Login", description="Cannot log in"))
    await service.resolve_ticket(ticket.id, ResolutionUpdate(resolution="Reset password"))
    with pytest.raises(TicketAlreadyResolvedError):
        await service.resolve_ticket(ticket.id, ResolutionUpdate(resolution="Something else"))
    assert (await service.get_ticket(ticket.id)).resolution == "Reset password"


async def test_list_tickets_returns_page_with_total_and_status_filter(service):
    first = await service.create_ticket(TicketCreate(title="A", description="a"))
    for title in ("B", "C"):
        await service.create_ticket(TicketCreate(title=title, description=title))
    await service.resolve_ticket(first.id, ResolutionUpdate(resolution="done"))

    items, total = await service.list_tickets(limit=2, offset=0)
    assert (total, len(items)) == (3, 2)

    items, total = await service.list_tickets(status=TicketStatus.resolved)
    assert total == 1
    assert [t.title for t in items] == ["A"]

    items, total = await service.list_tickets(limit=1, status=TicketStatus.open)
    assert (total, len(items)) == (2, 1)


async def test_create_ticket_stores_embedding_metadata(service):
    ticket = await service.create_ticket(TicketCreate(title="Login", description="Cannot log in"))
    assert ticket.embedding is not None and len(ticket.embedding) == 16
    assert ticket.embedding_model == "fake@16"
    assert len(ticket.embedding_text_hash) == 64
    assert ticket.embedded_at is not None


async def test_embedder_failure_does_not_block_creation():
    service = TicketService(InMemoryTicketRepository(), FakeEmbedder(fail=True))
    ticket = await service.create_ticket(TicketCreate(title="Login", description="Cannot log in"))
    assert ticket.id is not None
    assert ticket.embedding is None


async def test_resolve_embeds_ticket_missing_a_vector():
    embedder = FakeEmbedder(fail=True)
    service = TicketService(InMemoryTicketRepository(), embedder)
    ticket = await service.create_ticket(TicketCreate(title="Login", description="Cannot log in"))
    embedder.fail = False
    resolved = await service.resolve_ticket(ticket.id, ResolutionUpdate(resolution="Reset"))
    assert resolved.embedding is not None
