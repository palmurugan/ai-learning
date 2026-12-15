import uuid


class DomainError(Exception):
    """Base class for errors raised by the service layer; mapped to HTTP in the API layer."""


class TicketNotFoundError(DomainError):
    def __init__(self, ticket_id: uuid.UUID) -> None:
        super().__init__(f"Ticket {ticket_id} not found")
        self.ticket_id = ticket_id
