# Customer Support RAG

FastAPI + PostgreSQL (pgvector) service that stores support tickets and their resolutions,
embeds each ticket with Gemini, and suggests resolutions from similar resolved tickets.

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

## API

| Method | Path | Purpose |
|---|---|---|
| POST | `/tickets` | Create ticket (`title`, `description`); the ticket is embedded on create |
| GET | `/tickets?status&limit&offset` | Page of tickets: `{items, total, limit, offset}`; `status` is `open` or `resolved` |
| GET | `/tickets/{id}` | Fetch one (404 if missing) |
| PATCH | `/tickets/{id}/resolution` | Add resolution, mark resolved (409 if already resolved) |
| POST | `/tickets/search` | Resolved tickets similar to free text: `{query, limit}` |
| GET | `/tickets/{id}/suggestions` | Suggested resolution + cited similar tickets (logged in `ticket_suggestions`) |
| POST | `/tickets/{id}/suggestions/{suggestion_id}/feedback` | `{feedback: accepted \| rejected}` |
| GET | `/health` | Liveness |

Embedding or LLM failures never block ticket creation; tickets without a vector are picked up by:

```bash
uv run support-rag-cli backfill-embeddings [--batch 50] [--all]
```

New settings (see `.env.example`): `GENERATION_MODEL`, `SIMILARITY_THRESHOLD`,
`SUGGESTION_TOP_K`, `SUGGESTION_CONTEXT_K`.

## RAG design

Full design, DB schema and tuning levers: [docs/plans/rag-resolution-suggestions.md](docs/plans/rag-resolution-suggestions.md).

## Roadmap

1. Foundation + ticket CRUD (done)
2. Embeddings on create (Gemini `gemini-embedding-001`, 768 dims) + backfill (done)
3. Similarity search `POST /tickets/search` (pgvector HNSW, cosine) (done)
4. `GET /tickets/{id}/suggestions` � grounded LLM answer with cited tickets + feedback log (done)
5. Retrieval evaluation (hit-rate@k on a golden set)
6. Dockerfile + CI
