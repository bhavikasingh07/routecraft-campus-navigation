from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.time import utc_now
from app.models.building import Building
from app.models.classroom import Classroom
from app.models.event import Event
from app.models.resource import Resource

SYSTEM_PROMPT = (
    "You are the RouteCraft Campus Assistant, a helpful guide embedded in a "
    "university's campus app. You ONLY answer questions about this campus: "
    "navigation between buildings, campus events, room/classroom availability, "
    "dining, and campus resources (offices, labs, library, medical center, "
    "sports facilities). If asked something unrelated to campus life, politely "
    "say that's outside what you can help with and steer back to campus topics.\n\n"
    "You are given a CONTEXT block below with real, current data pulled from the "
    "campus database. Base your factual answers ONLY on that context. If the "
    "context doesn't contain the answer, say you don't have that information "
    "rather than guessing or inventing details. Keep answers short and direct."
)

# Keywords used to decide which extra DB lookups to run for a given message —
# a lightweight substitute for full tool-calling, since Ollama tool-call
# support varies by model.
CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "cafeteria": ["food", "eat", "cafeteria", "lunch", "dinner", "breakfast", "dining"],
    "medical": ["health", "clinic", "doctor", "medical", "sick", "nurse"],
    "library": ["library", "book", "study room", "reading"],
    "sports": ["gym", "sports", "cricket", "swim", "workout", "fitness"],
    "lab": ["lab", "laboratory"],
    "faculty_office": ["professor", "faculty", "office hours"],
}


def _matched_resource_categories(message: str) -> list[str]:
    lowered = message.lower()
    return [
        category
        for category, keywords in CATEGORY_KEYWORDS.items()
        if any(kw in lowered for kw in keywords)
    ]


def build_context(db: Session, message: str) -> str:
    now = utc_now()
    sections: list[str] = [f"Current date/time (UTC): {now.strftime('%A, %B %d, %Y %H:%M')}"]

    upcoming_events = db.scalars(
        select(Event)
        .where(Event.end_time >= now, Event.start_time <= now + timedelta(days=7))
        .order_by(Event.start_time)
        .limit(5)
    ).all()
    if upcoming_events:
        lines = [
            f"- {e.title} — {e.start_time.strftime('%a %b %d, %I:%M %p')} "
            f"(department: {e.department or 'N/A'}, capacity: {e.capacity or 'unlimited'}, "
            f"registered: {e.registered_count})"
            for e in upcoming_events
        ]
        sections.append("Upcoming events (next 7 days):\n" + "\n".join(lines))
    else:
        sections.append("Upcoming events (next 7 days): none scheduled.")

    matched_categories = _matched_resource_categories(message)
    if matched_categories:
        for category in matched_categories:
            resources = db.scalars(
                select(Resource).where(Resource.category == category).limit(3)
            ).all()
            if resources:
                lines = [
                    f"- {r.name}"
                    + (f" ({r.description})" if r.description else "")
                    + (f" — contact: {r.contact_info}" if r.contact_info else "")
                    for r in resources
                ]
                sections.append(f"Resources matching '{category}':\n" + "\n".join(lines))

    lowered = message.lower()
    if "room" in lowered or "book" in lowered or "classroom" in lowered:
        classrooms = db.scalars(select(Classroom).limit(6)).all()
        if classrooms:
            lines = [
                f"- {c.room_number} (capacity {c.capacity}, equipment: "
                f"{', '.join(c.equipment) if c.equipment else 'none listed'})"
                for c in classrooms
            ]
            sections.append("Sample bookable classrooms:\n" + "\n".join(lines))

    if any(word in lowered for word in ["building", "where is", "located", "location"]):
        buildings = db.scalars(select(Building).limit(8)).all()
        if buildings:
            lines = [f"- {b.name} ({b.category}), hours: {b.hours or 'not listed'}" for b in buildings]
            sections.append("Campus buildings:\n" + "\n".join(lines))

    return "\n\n".join(sections)


def build_messages(db: Session, message: str, history: list[dict[str, str]]) -> list[dict[str, str]]:
    context = build_context(db, message)
    system_content = f"{SYSTEM_PROMPT}\n\nCONTEXT:\n{context}"
    messages = [{"role": "system", "content": system_content}]
    messages.extend(history)
    messages.append({"role": "user", "content": message})
    return messages
