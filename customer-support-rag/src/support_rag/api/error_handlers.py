from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from support_rag.core.exceptions import TicketNotFoundError


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(TicketNotFoundError)
    async def _ticket_not_found(_: Request, exc: TicketNotFoundError) -> JSONResponse:
        return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(exc)})
