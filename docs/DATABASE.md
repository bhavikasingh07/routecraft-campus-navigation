# Database

RouteCraft uses SQLite via SQLAlchemy 2.0 (typed ORM) with Alembic migrations. All datetimes are stored naive-UTC (see `app/core/time.py` and `app/schemas/common.py::NaiveUTCDatetime` — the API boundary normalizes any timezone-aware input from the client before it reaches the ORM).

## Entity-relationship diagram

```mermaid
erDiagram
    USERS ||--o{ BOOKINGS : makes
    USERS ||--o{ EVENTS : organizes
    USERS ||--o{ EVENT_REGISTRATIONS : registers
    USERS ||--o{ EVENT_FAVORITES : favorites
    USERS ||--o{ LOST_FOUND_ITEMS : reports
    USERS ||--o{ BOOKMARKS : saves
    USERS ||--o{ REFRESH_TOKENS : owns

    BUILDINGS ||--o| GRAPH_NODES : "has entrance node"
    BUILDINGS ||--o{ CLASSROOMS : contains
    BUILDINGS ||--o{ RESOURCES : hosts
    BUILDINGS ||--o{ EVENTS : venue

    GRAPH_NODES ||--o{ GRAPH_EDGES : "from / to"

    CLASSROOMS ||--o{ BOOKINGS : "booked via"

    EVENTS ||--o{ EVENT_REGISTRATIONS : has
    EVENTS ||--o{ EVENT_FAVORITES : has

    RESOURCES ||--o{ BOOKMARKS : "bookmarked as"

    USERS {
        int id PK
        string email UK
        string hashed_password
        string full_name
        enum role "student | faculty | admin"
        string department
        string profile_image_url
        bool is_active
        datetime created_at
    }

    BUILDINGS {
        int id PK
        string name
        enum category "academic|lab|library|cafeteria|auditorium|hostel|parking|sports"
        text description
        string hours
        float latitude
        float longitude
        json facilities
        json image_urls
    }

    GRAPH_NODES {
        int id PK
        string name
        enum node_type "building | junction"
        float latitude
        float longitude
        int building_id FK "nullable, unique"
    }

    GRAPH_EDGES {
        int id PK
        int from_node_id FK
        int to_node_id FK
        float distance_meters
        bool bidirectional
    }

    CLASSROOMS {
        int id PK
        int building_id FK
        string room_number
        int floor
        int capacity
        json equipment
    }

    BOOKINGS {
        int id PK
        int classroom_id FK
        int user_id FK
        datetime start_time
        datetime end_time
        string purpose
        enum status "confirmed | cancelled"
    }

    EVENTS {
        int id PK
        string title
        text description
        datetime start_time
        datetime end_time
        int building_id FK "nullable"
        string venue_name
        int organizer_id FK
        string department
        int capacity "nullable = unlimited"
        string image_url
    }

    EVENT_REGISTRATIONS {
        int id PK
        int event_id FK
        int user_id FK
        enum status "registered | cancelled"
    }

    EVENT_FAVORITES {
        int id PK
        int event_id FK
        int user_id FK
    }

    LOST_FOUND_ITEMS {
        int id PK
        int reporter_id FK
        enum item_type "lost | found"
        string title
        text description
        string category
        string image_url
        string location_description
        float latitude "nullable"
        float longitude "nullable"
        date event_date
        enum status "open | resolved"
    }

    RESOURCES {
        int id PK
        string name
        enum category "faculty_office|lab|library|cafeteria|medical|sports|other"
        int building_id FK "nullable"
        text description
        string contact_info
    }

    BOOKMARKS {
        int id PK
        int user_id FK
        int resource_id FK
    }

    REFRESH_TOKENS {
        int id PK
        int user_id FK
        string jti UK
        datetime expires_at
        bool revoked
    }
```

## Schema rationale

**`graph_nodes` / `graph_edges` are separate from `buildings`.** A building's node is just one kind of node — path junctions (`node_type = junction`) exist purely to model real walkway geometry (corners, intersections) so Dijkstra's shortest path follows an actual route instead of a straight line through walls. Every `Building` has at most one `GraphNode` (`building_id` is unique on `graph_nodes`), fetched via `Building.graph_node`. Edges store a real `distance_meters` computed with the haversine formula at seed time (`app/algorithms/graph.py`), not an arbitrary weight — this is what makes the shortest-path output meaningful (see `ARCHITECTURE.md` for the algorithm itself).

**Bookings and event registrations are soft-cancelled, not deleted.** `Booking.status` and `EventRegistration.status` flip to `cancelled`/keep a `registered`→`cancelled` history rather than removing the row. This preserves a real audit trail for the personal booking/registration history features and lets a user re-register for an event after cancelling (the existing row is reactivated rather than violating the `(event_id, user_id)` unique constraint).

**Booking conflict-safety lives at the query level, not just the UI.** `booking_service.create_booking` runs an overlap query (`existing.start_time < new.end_time AND existing.end_time > new.start_time`) against `confirmed` bookings for the same classroom inside the same DB transaction as the insert. SQLite serializes writers at the file level by default, so a second overlapping request blocks until the first transaction commits, then re-evaluates against the now-committed row — see `ARCHITECTURE.md` for the full reasoning.

**`RefreshToken` exists so logout is real, not just "forget the token client-side."** Each issued refresh token's `jti` (JWT ID) is persisted with an expiry and a `revoked` flag. Refresh rotates the token (old `jti` revoked, new one issued) and logout revokes it directly — a stolen refresh token can be invalidated server-side.

**`Bookmark` and `EventFavorite` are separate tables**, not a polymorphic "favorites" table, because they favorite different entities (`Resource` vs `Event`) with different downstream query needs (e.g., resource bookmarks back a directory view; event favorites don't currently have a dedicated view but are modeled the same way for consistency and future use).

**JSON columns** (`Building.facilities`, `Building.image_urls`, `Classroom.equipment`) hold small, display-only string lists that are never queried/filtered on individually — a normalized child table would add join overhead for no real benefit at this scale.

## Migrations

Alembic is configured in `backend/alembic.ini` / `backend/app/db/migrations/`. `env.py` imports `app.models` (registering every model on `Base.metadata`) and pulls the DB URL from `app.core.config.get_settings()`, so `alembic revision --autogenerate -m "..."` reflects the current ORM state without manual wiring. Two migrations exist: the initial schema (all tables except `refresh_tokens`) and a follow-up adding `refresh_tokens` once JWT auth was built in Phase 4.

## Seed data

`python -m app.db.seed` (see `backend/app/db/seed.py`) populates a demo campus: 14 buildings across all 8 categories, a 24-node walkable graph (14 building entrances + 10 path junctions, 27 edges), 12 classrooms, 4 users (one per role plus a second student), 5 upcoming events, 6 resources, a sample booking, and 3 lost & found items. It's idempotent — it no-ops if `buildings` already has rows.
