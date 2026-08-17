# Architecture

## System overview

```mermaid
flowchart LR
    subgraph Client["Browser"]
        UI["Next.js App Router\n(client components)"]
    end

    subgraph Frontend["frontend/ — Next.js 16"]
        Pages["app/(app)/*/page.tsx"]
        Hooks["hooks/* — TanStack Query"]
        API_Client["lib/api-client.ts\naxios + JWT interceptor"]
        Auth_Ctx["contexts/auth-context.tsx"]
    end

    subgraph Backend["backend/ — FastAPI"]
        Routers["app/api/*.py\n(thin routers)"]
        Services["app/services/*.py\n(business logic)"]
        Algorithms["app/algorithms/\ndijkstra.py, graph.py"]
        Models["app/models/*.py\n(SQLAlchemy ORM)"]
        DB[("SQLite\nroutecraft.db")]
    end

    Ollama["Ollama\n(local LLM daemon)"]

    UI --> Pages
    Pages --> Hooks
    Hooks --> API_Client
    Pages --> Auth_Ctx
    Auth_Ctx --> API_Client
    API_Client -- "HTTP + Bearer JWT\nhttp://localhost:8000" --> Routers
    Routers --> Services
    Services --> Algorithms
    Services --> Models
    Models --> DB
    Services -- "/api/assistant/chat" --> Ollama
```

Two independent processes talk over plain HTTP: `npm run dev` (port 3000) and `uvicorn app.main:app` (port 8000). Nothing is server-rendered against the database — every page is a client component that fetches through the same REST API a browser extension or mobile app would use, which keeps the backend the single source of truth for auth and business rules.

## Backend: router → service → model

Every domain (`buildings`, `classrooms`, `events`, `bookings`, `lostfound`, `resources`, `routes`, `assistant`, `analytics`, `auth`, `users`) follows the same three-layer split:

- **`app/api/*.py`** — routers. Parse/validate the request (via Pydantic schemas), resolve `Depends(get_current_user)` / `Depends(require_roles(...))` for auth/RBAC, call exactly one service function, return its result. No SQLAlchemy imports, no business rules.
- **`app/services/*.py`** — business logic. Takes a `Session` and plain arguments, runs queries, enforces invariants (capacity limits, booking overlap, ownership checks), raises `HTTPException` for domain errors, commits. This is what gets unit/integration-tested.
- **`app/models/*.py`** — SQLAlchemy 2.0 typed ORM models (`Mapped[...]` columns), one file per domain, all sharing `TimestampMixin` for `created_at` and `Base` (`app/db/base.py`) for the declarative registry Alembic reflects.

`app/schemas/*.py` are the Pydantic request/response contracts — kept separate from ORM models so the API shape can evolve independently of storage (e.g. `EventRead` adds a computed `registered_count` and `organizer_name` that don't exist as columns, via `@property` on the `Event` model that `from_attributes=True` picks up).

## Why Dijkstra is implemented from scratch

`app/algorithms/dijkstra.py` has no dependency on the campus graph models — it takes a plain adjacency list (`dict[int, list[Edge]]`) and returns `(path, total_distance)`. `app/services/route_service.py` is the only place that touches `GraphNode`/`GraphEdge` ORM rows: it loads all edges, builds the adjacency list, calls the algorithm, then maps the resulting node-id path back to lat/lng coordinates for the frontend to draw. This separation is what makes `tests/test_dijkstra.py` a pure algorithm test (no DB, no FastAPI) — it covers the binary-heap correctness (ties, no-path, directed edges, a 5×5 grid) independent of how the graph got into memory. Binary-heap complexity is O((V + E) log V); see the module docstring for the full accounting.

## Why booking conflicts are checked at the query level

`booking_service.create_booking` (Phase 7) runs the overlap test as a `WHERE` clause —
`existing.start_time < new.end_time AND existing.end_time > new.start_time` — against `confirmed` bookings for the same classroom, inside the same transaction as the insert. This is deliberate: a UI-only check (disable already-booked slots in a picker) can't stop two simultaneous requests from both succeeding, and a naive "check then insert" without transactional scoping has the same race. SQLite's default journal mode serializes writers at the database-file level, so a second overlapping `POST /api/bookings` genuinely blocks behind the first until it commits or rolls back — the query-level check is therefore both correct and sufficient for this deployment target. `tests/test_bookings.py` exercises every overlap shape (exact duplicate, partial-before, partial-after, fully-contained, fully-containing) plus the one case that must **not** conflict — back-to-back bookings sharing an exact boundary.

## AI assistant grounding, not a general chatbot

`app/services/assistant_service.py::build_context` runs a lightweight keyword match against the user's message (e.g. "food"/"cafeteria" → fetch matching `Resource` rows; "room"/"book" → sample `Classroom` rows) and always includes the next 7 days of `Event` rows, then prepends all of it as a `CONTEXT` block ahead of a system prompt that instructs the model to answer only from that context and stay on-topic. `app/services/ollama_client.py` streams the response from a local Ollama instance (`POST {OLLAMA_BASE_URL}/api/chat`, `stream: true`) chunk-by-chunk through a FastAPI `StreamingResponse`; the frontend (`app/(app)/assistant/page.tsx`) reads it with the native `fetch` streaming reader (axios doesn't expose a browser streaming body cleanly) and appends tokens into the last message as they arrive. If Ollama isn't reachable, `OllamaUnavailableError` is caught and a plain-language fallback message is streamed instead of a 500 — verified in `tests/test_assistant.py` by mocking `stream_chat` to raise, and again for real (no mocking) since this environment has no Ollama daemon running.

## Frontend: providers, then pages

`app/layout.tsx` nests four providers around every route: `ThemeProvider` (next-themes, class-based dark mode), `QueryProvider` (a single `QueryClient` per session), `AuthProvider` (JWT bootstrap from `localStorage` + `/api/auth/me`), `TooltipProvider`. `app/(app)/layout.tsx` is the actual app shell — it redirects to `/login` when unauthenticated, renders the sidebar (`components/layout/sidebar.tsx`, which also contains the mobile `Sheet`-based nav for small viewports), and wraps page content in `PageTransition` (Framer Motion fade/slide on route change).

Server state is never held in `useState` — every list/detail fetch goes through a `hooks/use-*.ts` TanStack Query hook keyed by its filters, so cache invalidation after a mutation (`hooks/use-bookings.ts::useCreateBooking` invalidates `["my-bookings"]` and `["classroom-schedule", classroomId]`) is explicit and colocated with the mutation that causes it.

`lib/api-client.ts` is the single axios instance every hook goes through: a request interceptor attaches the access token, a response interceptor catches `401`s and transparently refreshes (`POST /api/auth/refresh`, single in-flight refresh promise shared across concurrent 401s) before retrying the original request once.

## Map rendering

`components/map/campus-map.tsx` wraps `react-leaflet` and is loaded via `next/dynamic({ ssr: false })` from `app/(app)/map/page.tsx`, since Leaflet touches `window` at import time and cannot run during Next's server render. Building markers cluster via `react-leaflet-cluster`; category colors come from a fixed palette in `lib/map-icons.tsx` (deliberately *not* theme tokens — map pins read consistently over map tiles regardless of light/dark mode, matching how Google Maps pins behave). `components/map/animated-route.tsx` renders the returned path as a static + CSS-animated dashed polyline plus a marker that walks the path on a `requestAnimationFrame` loop, interpolating between the real lat/lng points Dijkstra returned — the "live routing" feel is real geometry, not a canned animation.
