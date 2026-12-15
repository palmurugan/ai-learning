# Customer Support RAG

FastAPI + PostgreSQL (pgvector) service that stores support tickets and their resolutions,
then (in later phases) retrieves similar past tickets with Gemini embeddings to suggest resolutions.

## Setup

```bash
uv sync
cp .env.example .env          # then set GEMINI_API_KEY (never commit .env)
docker compose up -d db       # Postgres 16 + pgvector
uv run alembic upgrade head
uv run support-rag            # http://127.0.0.1:8000/docs
```

## Project structure

```
src/support_rag/
├── main.py              # app factory + uvicorn entrypoint
├── api/                 # HTTP layer only
│   ├── routes/          #   routers (tickets, health)
│   ├── deps.py          #   dependency wiring (session -> repository -> service)
│   └── error_handlers.py#   domain errors -> HTTP responses
├── services/            # business use cases (TicketService)
├── repositories/        # persistence: TicketRepository (ABC) + SqlAlchemy impl
├── models/              # SQLAlchemy entities (Ticket)
├── schemas/             # Pydantic request/response DTOs
├── db/                  # declarative Base, engine/session factory
└── core/                # settings, domain exceptions
```

Dependencies point inward: `api -> services -> repositories (interface)`. Services never
import SQLAlchemy sessions or FastAPI, so they are unit-tested with an in-memory repository.

## Tests / lint

```bash
uv run pytest
uv run ruff check . && uv run ruff format .
```

## API (Phase 1)

| Method | Path | Purpose |
|---|---|---|
| POST | `/tickets` | Create ticket (`title`, `description`) |
| GET | `/tickets`, `/tickets/{id}` | List / fetch |
| PATCH | `/tickets/{id}/resolution` | Add resolution, mark resolved |
| GET | `/health` | Liveness |

## Roadmap

1. Foundation + ticket CRUD (this phase)
2. Embeddings on resolve (Gemini `gemini-embedding-001`, 768 dims) + backfill
3. Similarity search `POST /tickets/search` (pgvector HNSW, cosine)
4. `POST /tickets/{id}/suggest` – grounded LLM answer with cited tickets
5. Retrieval evaluation (hit-rate@k on a golden set)
6. Dockerfile + CI
