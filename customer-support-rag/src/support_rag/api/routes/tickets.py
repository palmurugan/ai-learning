import uuid
from typing import Annotated

from fastapi import APIRouter, Query, status

from support_rag.api.deps import SuggestionServiceDep, TicketServiceDep
from support_rag.models import SuggestionFeedback, Ticket, TicketStatus
from support_rag.schemas import (
    DebugSearchOut,
    DebugSearchRequest,
    FeedbackIn,
    ResolutionUpdate,
    SearchRequest,
    SimilarTicketOut,
    SuggestionOut,
    TicketCreate,
    TicketOut,
    TicketPage,
)

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", response_model=TicketOut, status_code=status.HTTP_201_CREATED)
async def create_ticket(payload: TicketCreate, service: TicketServiceDep) -> Ticket:
    return await service.create_ticket(payload)


@router.get("", response_model=TicketPage)
async def list_tickets(
    service: TicketServiceDep,
    status: TicketStatus | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> TicketPage:
    items, total = await service.list_tickets(limit=limit, offset=offset, status=status)
    return TicketPage(items=items, total=total, limit=limit, offset=offset)


@router.post("/search", response_model=list[SimilarTicketOut])
async def search_tickets(
    payload: SearchRequest, service: SuggestionServiceDep
) -> list[SimilarTicketOut]:
    return await service.search(payload.query, payload.limit)


@router.post("/search/debug", response_model=DebugSearchOut)
async def debug_search(
    payload: DebugSearchRequest, service: SuggestionServiceDep
) -> DebugSearchOut:
    """Validate vector search: unfiltered top-k with similarity, distance and threshold flag."""
    return await service.debug_search(payload.query, payload.limit, payload.threshold)


@router.get("/{ticket_id}", response_model=TicketOut)
async def get_ticket(ticket_id: uuid.UUID, service: TicketServiceDep) -> Ticket:
    return await service.get_ticket(ticket_id)


@router.patch("/{ticket_id}/resolution", response_model=TicketOut)
async def update_resolution(
    ticket_id: uuid.UUID, payload: ResolutionUpdate, service: TicketServiceDep
) -> Ticket:
    return await service.resolve_ticket(ticket_id, payload)


@router.get("/{ticket_id}/suggestions", response_model=SuggestionOut)
async def get_suggestions(ticket_id: uuid.UUID, service: SuggestionServiceDep) -> SuggestionOut:
    return await service.suggest(ticket_id)


@router.post(
    "/{ticket_id}/suggestions/{suggestion_id}/feedback", status_code=status.HTTP_204_NO_CONTENT
)
async def suggestion_feedback(
    ticket_id: uuid.UUID,
    suggestion_id: uuid.UUID,
    payload: FeedbackIn,
    service: SuggestionServiceDep,
) -> None:
    await service.record_feedback(ticket_id, suggestion_id, SuggestionFeedback(payload.feedback))
