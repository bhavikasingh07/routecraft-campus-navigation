from datetime import timedelta

from app.core.time import utc_now
from app.services.assistant_service import build_context


def test_build_context_includes_upcoming_events(db_session):
    from app.models import Event, User, UserRole

    organizer = User(
        email="prof@campus.edu", hashed_password="x", full_name="Prof", role=UserRole.faculty
    )
    db_session.add(organizer)
    db_session.flush()

    event = Event(
        title="Robotics Talk",
        start_time=utc_now() + timedelta(days=1),
        end_time=utc_now() + timedelta(days=1, hours=1),
        organizer_id=organizer.id,
        department="CS",
    )
    db_session.add(event)
    db_session.commit()

    context = build_context(db_session, "what's happening this week?")
    assert "Robotics Talk" in context
    assert "Upcoming events" in context


def test_build_context_matches_cafeteria_keyword(db_session):
    from app.models import Resource

    db_session.add(Resource(name="Central Cafeteria", category="cafeteria", description="Main dining hall"))
    db_session.commit()

    context = build_context(db_session, "where can I get food right now?")
    assert "Central Cafeteria" in context


def test_build_context_ignores_unrelated_keywords(db_session):
    from app.models import Resource

    db_session.add(Resource(name="Central Cafeteria", category="cafeteria"))
    db_session.commit()

    context = build_context(db_session, "how do I get to the library?")
    assert "Central Cafeteria" not in context


def test_chat_endpoint_requires_auth(client):
    response = client.post("/api/assistant/chat", json={"message": "hello"})
    assert response.status_code in (401, 403)


def test_chat_endpoint_streams_fallback_when_ollama_unreachable(client, make_auth_headers):
    headers, _ = make_auth_headers("student")
    # No Ollama server is running in the test environment, so the real
    # httpx call will fail to connect and the endpoint should degrade
    # gracefully instead of raising.
    response = client.post(
        "/api/assistant/chat", json={"message": "What's for lunch?"}, headers=headers
    )
    assert response.status_code == 200
    assert "Ollama" in response.text


def test_chat_endpoint_streams_mocked_model_output(client, make_auth_headers, monkeypatch):
    async def fake_stream_chat(messages):
        assert messages[0]["role"] == "system"
        yield "The library "
        yield "is open until 10pm."

    monkeypatch.setattr("app.api.assistant.stream_chat", fake_stream_chat)

    headers, _ = make_auth_headers("student")
    response = client.post(
        "/api/assistant/chat", json={"message": "When does the library close?"}, headers=headers
    )
    assert response.status_code == 200
    assert response.text == "The library is open until 10pm."
