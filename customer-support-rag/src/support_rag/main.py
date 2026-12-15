import uvicorn
from fastapi import FastAPI

from support_rag.api.error_handlers import register_error_handlers
from support_rag.api.routes import health, tickets


def create_app() -> FastAPI:
    app = FastAPI(title="Customer Support RAG")
    app.include_router(health.router)
    app.include_router(tickets.router)
    register_error_handlers(app)
    return app


app = create_app()


def run() -> None:
    uvicorn.run("support_rag.main:app", reload=True)
