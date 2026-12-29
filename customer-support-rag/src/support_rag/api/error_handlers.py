from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from support_rag.core.exceptions import (
    EmbeddingError,
    GenerationError,
    SuggestionNotFoundError,
    TicketAlreadyResolvedError,
    TicketNotFoundError,
)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(TicketNotFoundError)
    async def _ticket_not_found(_: Request, exc: TicketNotFoundError) -> JSONResponse:
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(exc)})

    @app.exception_handler(TicketAlreadyResolvedError)
    async def _ticket_already_resolved(_: Request, exc: TicketAlreadyResolvedError) -> JSONResponse:
        return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": str(exc)})

    @app.exception_handler(SuggestionNotFoundError)
    async def _suggestion_not_found(_: Request, exc: SuggestionNotFoundError) -> JSONResponse:
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(exc)})

    @app.exception_handler(EmbeddingError)
    @app.exception_handler(GenerationError)
    async def _upstream_failure(_: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(status_code=status.HTTP_502_BAD_GATEWAY, content={"detail": str(exc)})
