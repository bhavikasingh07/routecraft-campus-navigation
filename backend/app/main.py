from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import (
    analytics,
    assistant,
    auth,
    bookings,
    buildings,
    classrooms,
    events,
    lostfound,
    resources,
    routes,
    users,
)
from app.core.config import get_settings

settings = get_settings()
settings.uploads_dir.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="RouteCraft — smart campus navigation and resource management platform.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=settings.uploads_dir), name="uploads")

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(buildings.router)
app.include_router(classrooms.router)
app.include_router(events.router)
app.include_router(resources.router)
app.include_router(routes.router)
app.include_router(bookings.router)
app.include_router(lostfound.router)
app.include_router(assistant.router)
app.include_router(analytics.router)


@app.get("/api/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "environment": settings.environment}
