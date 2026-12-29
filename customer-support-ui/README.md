# Customer Support UI

Next.js (App Router) + shadcn/ui frontend for the [`customer-support-rag`](../customer-support-rag)
backend. Flow: create a ticket (title + description), then open it and record the resolution.

## Stack

Next.js 16 · TypeScript · Tailwind v4 · shadcn/ui (base-ui) · TanStack Query · react-hook-form + zod · Vitest

## Run

```bash
# 1. backend (see ../customer-support-rag/README.md): db + migrations, then
uv run support-rag                 # http://127.0.0.1:8000

# 2. UI
npm install
cp .env.example .env.local         # BACKEND_URL, defaults to http://127.0.0.1:8000
npm run dev                        # http://localhost:3000
```

The browser only talks to `/api/*`, which Next.js rewrites to `BACKEND_URL` (see `next.config.ts`),
so the backend needs no CORS configuration.

## Scripts

| Command | Purpose |
|---|---|
| `npm run dev` / `build` / `start` | Next.js |
| `npm run lint` / `typecheck` | ESLint / `tsc --noEmit` |
| `npm test` | Vitest |

## Layout

```
src/
├── app/tickets/            # /tickets (list), /tickets/new, /tickets/[id] (detail + resolve)
├── components/tickets/     # TicketList, TicketForm, ResolutionForm, TicketDetail, StatusBadge
├── components/ui/          # shadcn components
├── hooks/use-tickets.ts    # TanStack Query hooks (list, detail, create, resolve)
├── lib/api/                # fetch wrapper + ApiError (normalizes FastAPI 404/422), typed ticket calls
├── lib/schemas.ts          # zod schemas mirroring backend limits
└── types/ticket.ts
```

## Backend contract notes

- `GET /tickets` is filtered server-side (`status`) and returns `{items, total, limit, offset}`;
  the list shows "Showing X of total" and loads more by offset.
- Resolving is one-way: `PATCH /tickets/{id}/resolution` returns 409 for an already-resolved
  ticket, so resolved tickets are read-only in the UI.
