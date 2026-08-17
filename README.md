# RouteCraft

A smart campus navigation and resource management platform — real-time walking directions with a from-scratch Dijkstra implementation, conflict-safe classroom booking, event management, lost & found, and a locally-hosted AI campus assistant. Built as a single coherent product, not a collection of disconnected screens.

**Stack:** Next.js 16 (App Router, TypeScript, Tailwind v4, shadcn/ui) · FastAPI (Python 3.12+) · SQLAlchemy 2.0 + Alembic · SQLite · Leaflet · JWT auth · Ollama (local AI, no paid API). Everything runs 100% locally — no AWS, Firebase, Supabase, or paid service of any kind.

## Screenshots

_Add screenshots here: dashboard, campus map with an animated route, classroom booking, events, lost & found, and the AI assistant._

## Features

- **Authentication & RBAC** — JWT access + refresh tokens with server-side revocation (real logout, not just discarding a token client-side), three roles (student, faculty, admin) enforced on every mutating endpoint, profile editing, avatar upload.
- **Campus map** — interactive Leaflet map, 14 seeded buildings across 8 categories, marker clustering, category-colored icons, search-as-you-type, a slide-over detail panel per building.
- **Shortest-path routing** — Dijkstra's algorithm implemented from scratch (`backend/app/algorithms/dijkstra.py`, binary heap, O((V+E) log V)) over a real 24-node walkable graph with haversine-computed distances. The frontend draws the returned path as an animated route with a marker that walks it in real time.
- **Classroom booking** — server-side conflict detection (no double-booking, no past reservations, no overlapping ranges — verified for every overlap shape in `backend/tests/test_bookings.py`), personal booking history, admin classroom CRUD.
- **Events** — registration with server-enforced capacity limits, favorites, admin/faculty-only creation with ownership-based edit/delete.
- **Lost & Found** — report with photo upload, search/filter, resolve, and lightweight same-category match suggestions between lost and found reports.
- **Campus resource directory** — faculty offices, labs, library, cafeteria, medical, sports; bookmarkable.
- **AI campus assistant** — a local Ollama model, grounded in live database context (upcoming events, matched resources/classrooms) rather than free-floating chat; streams its response; degrades to a clear instructional message if Ollama isn't running instead of erroring.
- **Admin analytics** — KPIs and Recharts visualizations (booking/registration trends, lost & found by category, busiest classrooms) computed live from the database.

## Quick start (two dev servers — no Docker required)

### Backend

```bash
cd backend
python -m venv venv
source venv/Scripts/activate   # Windows Git Bash; use venv\Scripts\activate.bat on cmd, venv/bin/activate on macOS/Linux
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
python -m app.db.seed          # seeds buildings, graph, classrooms, users, events, resources
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs · Health check: http://localhost:8000/api/health

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

App: http://localhost:3000

### Demo accounts (from the seed script)

| Role | Email | Password |
|---|---|---|
| Admin | admin@routecraft.edu | admin123 |
| Faculty | faculty@routecraft.edu | faculty123 |
| Student | student@routecraft.edu | student123 |

## AI Assistant setup (optional but recommended)

Install [Ollama](https://ollama.com), then:

```bash
ollama pull llama3.1
ollama serve
```

The backend calls `OLLAMA_BASE_URL` (default `http://localhost:11434`, see `backend/.env`). Without Ollama running, the assistant still works end-to-end — it streams a clear "Ollama isn't reachable" message instead of failing.

## Testing

```bash
# Backend — pytest (models, CRUD, auth, booking conflict-safety, Dijkstra, routes, events, lost & found, assistant, analytics)
cd backend && source venv/Scripts/activate && pytest

# Frontend — Vitest + React Testing Library
cd frontend && npm run test

# End-to-end — Playwright, covers the full journey:
# login → dashboard → search a destination → shortest route on the map →
# book a classroom → register for an event → report a lost item → ask the AI assistant
cd frontend && npm run test:e2e
```

## Docker (optional)

```bash
docker compose up --build
```

Brings up `backend` (:8000), `frontend` (:3000), and `ollama` (:11434). Not verified in this environment (Docker wasn't installed on the machine this was built on) — the two-dev-server flow above is the tested path; the Dockerfiles follow the same install/run steps.

## Project structure

```
routecraft/
├── frontend/
│   ├── app/                 # routes (App Router) — (app)/ is the authenticated shell
│   ├── components/          # ui/ (shadcn), map/, layout/, motion/
│   ├── lib/                 # api client, map icon system, utils
│   ├── hooks/                # one TanStack Query hook file per domain
│   ├── types/                 # shared TypeScript interfaces
│   └── e2e/                   # Playwright journey test
├── backend/
│   ├── app/
│   │   ├── api/              # routers — thin, one file per domain
│   │   ├── models/            # SQLAlchemy 2.0 ORM models
│   │   ├── schemas/            # Pydantic request/response contracts
│   │   ├── services/            # business logic (conflict checks, capacity, RBAC ownership)
│   │   ├── algorithms/           # dijkstra.py, graph.py (haversine) — no DB/FastAPI imports
│   │   ├── core/                  # config, JWT/security, time helpers
│   │   └── db/                     # session, Alembic migrations, seed script
│   └── tests/                       # pytest — 60+ tests
├── docs/                               # ARCHITECTURE.md, API.md, DATABASE.md
└── docker-compose.yml
```

See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the system diagram and the reasoning behind the two features most likely to come up in review — the shortest-path algorithm and booking conflict-safety — [`docs/DATABASE.md`](docs/DATABASE.md) for the ER diagram and schema rationale, and [`docs/API.md`](docs/API.md) for the endpoint reference (or the live Swagger UI at `/docs` once the backend is running).
