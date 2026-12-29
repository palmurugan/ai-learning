import uuid


class DomainError(Exception):
    """Base class for errors raised by the service layer; mapped to HTTP in the API layer."""


class TicketNotFoundError(DomainError):
    def __init__(self, ticket_id: uuid.UUID) -> None:
        super().__init__(f"Ticket {ticket_id} not found")
        self.ticket_id = ticket_id


class TicketAlreadyResolvedError(DomainError):
    def __init__(self, ticket_id: uuid.UUID) -> None:
        super().__init__(f"Ticket {ticket_id} is already resolved")
        self.ticket_id = ticket_id


class SuggestionNotFoundError(DomainError):
    def __init__(self, suggestion_id: uuid.UUID) -> None:
        super().__init__(f"Suggestion {suggestion_id} not found")
        self.suggestion_id = suggestion_id


class EmbeddingError(DomainError):
    """The embedding provider failed or returned an unusable vector."""


class GenerationError(DomainError):
    """The LLM provider failed or returned an unusable answer."""
