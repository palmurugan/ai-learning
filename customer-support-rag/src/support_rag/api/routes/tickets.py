import uuid
from typing import Annotated

from fastapi import APIRouter, Query, status

from support_rag.api.deps import TicketServiceDep
from support_rag.models import Ticket
from support_rag.schemas import ResolutionUpdate, TicketCreate, TicketOut

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.post("", response_model=TicketOut, status_code=status.HTTP_201_CREATED)
async def create_ticket(payload: TicketCreate, service: TicketServiceDep) -> Ticket:
    return await service.create_ticket(payload)


@router.get("", response_model=list[TicketOut])
async def list_tickets(
    service: TicketServiceDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Ticket]:
    return await service.list_tickets(limit=limit, offset=offset)


@router.get("/{ticket_id}", response_model=TicketOut)
async def get_ticket(ticket_id: uuid.UUID, service: TicketServiceDep) -> Ticket:
    return await service.get_ticket(ticket_id)


@router.patch("/{ticket_id}/resolution", response_model=TicketOut)
async def update_resolution(
    ticket_id: uuid.UUID, payload: ResolutionUpdate, service: TicketServiceDep
) -> Ticket:
    return await service.resolve_ticket(ticket_id, payload)
