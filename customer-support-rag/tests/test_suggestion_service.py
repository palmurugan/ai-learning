import uuid

import pytest
from test_ticket_service import FakeEmbedder, InMemoryTicketRepository

from support_rag.core.config import Settings
from support_rag.core.exceptions import GenerationError, SuggestionNotFoundError
from support_rag.models import SuggestionFeedback
from support_rag.repositories import SuggestionRepository
from support_rag.schemas import ResolutionUpdate, TicketCreate
from support_rag.services import SuggestionGenerator, SuggestionService, TicketService
from support_rag.services.feedback import classify_feedback
from support_rag.services.generation import GeneratedSuggestion


class InMemorySuggestionRepository(SuggestionRepository):
    def __init__(self) -> None:
        self.items: dict = {}

    async def add(self, suggestion):
        suggestion.id = uuid.uuid4()
        suggestion.feedback = SuggestionFeedback.pending
        self.items[suggestion.id] = suggestion
        return suggestion

    async def get(self, suggestion_id):
        return self.items.get(suggestion_id)

    async def get_latest_pending(self, ticket_id):
        pending = [
            s
            for s in self.items.values()
            if s.ticket_id == ticket_id
            and s.feedback == SuggestionFeedback.pending
            and s.suggested_resolution is not None
        ]
        return pending[-1] if pending else None

    async def update(self, suggestion):
        return suggestion


class FakeGenerator(SuggestionGenerator):
    model_name = "fake-llm"

    def __init__(self, fail: bool = False) -> None:
        self.fail = fail
        self.calls = 0

    async def generate(self, title, description, matches):
        self.calls += 1
        if self.fail:
            raise GenerationError("boom")
        return GeneratedSuggestion(
            suggested_resolution="Reset the password",
            confidence="high",
            used_ticket_ids=[m.id for m in matches],
        )


def build(generator=None, threshold=0.5):
    repo = InMemoryTicketRepository()
    suggestions = InMemorySuggestionRepository()
    embedder = FakeEmbedder()
    tickets = TicketService(repo, embedder, suggestions)
    generator = generator or FakeGenerator()
    settings = Settings(similarity_threshold=threshold)
    service = SuggestionService(tickets, repo, suggestions, embedder, generator, settings)
    return tickets, service, suggestions, generator


async def make_resolved(tickets, title, description, resolution):
    ticket = await tickets.create_ticket(TicketCreate(title=title, description=description))
    return await tickets.resolve_ticket(ticket.id, ResolutionUpdate(resolution=resolution))


async def make_open(tickets, title, description):
    return await tickets.create_ticket(TicketCreate(title=title, description=description))


async def test_suggests_from_similar_resolved_ticket():
    tickets, service, suggestions, _ = build()
    past = await make_resolved(tickets, "login fails after reset", "cannot sign in", "Clear cache")
    new = await make_open(tickets, "login fails after reset", "cannot sign in")
    result = await service.suggest(new.id)
    assert [m.id for m in result.matches] == [past.id]
    assert result.suggested_resolution == "Reset the password"
    assert result.suggestion_id in suggestions.items
    assert not result.generation_error


async def test_open_and_self_tickets_are_not_matched():
    tickets, service, _, generator = build()
    await make_open(tickets, "printer jams", "paper stuck")
    new = await make_open(tickets, "printer jams", "paper stuck")
    result = await service.suggest(new.id)
    assert result.matches == [] and result.suggested_resolution is None
    assert generator.calls == 0


async def test_below_threshold_returns_no_suggestion():
    tickets, service, _, _ = build(threshold=0.99)
    await make_resolved(tickets, "wifi drops", "connection lost nightly", "Update driver")
    new = await make_open(tickets, "vpn slow", "speed low")
    result = await service.suggest(new.id)
    assert result.matches == [] and result.suggestion_id is None


async def test_generator_failure_returns_matches_only():
    tickets, service, _, _ = build(generator=FakeGenerator(fail=True))
    await make_resolved(tickets, "wifi drops", "connection lost", "Update driver")
    new = await make_open(tickets, "wifi drops", "connection lost")
    result = await service.suggest(new.id)
    assert len(result.matches) == 1
    assert result.suggested_resolution is None and result.generation_error


async def test_search_by_text_returns_resolved_matches():
    tickets, service, _, _ = build()
    past = await make_resolved(tickets, "wifi drops", "connection lost", "Update driver")
    hits = await service.search("Title: wifi drops\nDescription: connection lost", limit=5)
    assert [h.id for h in hits] == [past.id]


async def test_resolving_with_suggestion_records_feedback():
    tickets, service, suggestions, _ = build()
    await make_resolved(tickets, "wifi drops", "connection lost", "Update driver")
    new = await make_open(tickets, "wifi drops", "connection lost")
    result = await service.suggest(new.id)
    await tickets.resolve_ticket(new.id, ResolutionUpdate(resolution="Reset the password"))
    assert suggestions.items[result.suggestion_id].feedback == SuggestionFeedback.accepted


async def test_explicit_feedback_and_wrong_ticket():
    tickets, service, suggestions, _ = build()
    await make_resolved(tickets, "wifi drops", "connection lost", "Update driver")
    new = await make_open(tickets, "wifi drops", "connection lost")
    result = await service.suggest(new.id)
    await service.record_feedback(new.id, result.suggestion_id, SuggestionFeedback.rejected)
    stored = suggestions.items[result.suggestion_id]
    assert stored.feedback == SuggestionFeedback.rejected and stored.feedback_at is not None
    other = await make_open(tickets, "x", "y")
    with pytest.raises(SuggestionNotFoundError):
        await service.record_feedback(other.id, result.suggestion_id, SuggestionFeedback.rejected)


def test_classify_feedback():
    assert classify_feedback("Reset  password", "reset password") == SuggestionFeedback.accepted
    assert classify_feedback("Reset password", "Reset password and clear cache") == (
        SuggestionFeedback.edited
    )
    assert classify_feedback("Reset password", "Replace the router") == SuggestionFeedback.rejected


async def test_debug_search_returns_unfiltered_results_with_threshold_flag():
    tickets, service, _, _ = build(threshold=0.9)
    near = await make_resolved(tickets, "wifi drops", "connection lost", "Update driver")
    far = await make_resolved(tickets, "printer jams", "paper stuck", "Open tray")
    await make_open(tickets, "wifi drops", "connection lost")
    out = await service.debug_search("Title: wifi drops\nDescription: connection lost", limit=5)
    assert out.embedding_model == "fake@16" and out.threshold == 0.9
    assert [r.id for r in out.results] == [near.id, far.id]  # open ticket excluded, nothing dropped
    assert out.results[0].above_threshold and not out.results[1].above_threshold
    assert out.results[0].distance == pytest.approx(1 - out.results[0].similarity)
    assert (await service.debug_search("wifi", limit=5, threshold=0.0)).results[1].above_threshold
