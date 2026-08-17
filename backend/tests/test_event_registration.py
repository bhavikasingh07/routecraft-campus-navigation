from datetime import timedelta

from app.core.time import utc_now


def _make_event(client, faculty_headers, capacity=None):
    start = utc_now() + timedelta(days=1)
    end = start + timedelta(hours=1)
    payload = {
        "title": "Capacity Test Event",
        "start_time": start.isoformat(),
        "end_time": end.isoformat(),
    }
    if capacity is not None:
        payload["capacity"] = capacity
    return client.post("/api/events", json=payload, headers=faculty_headers).json()


def test_register_and_unregister_flow(client, make_auth_headers):
    faculty_headers, _ = make_auth_headers("faculty")
    student_headers, _ = make_auth_headers("student")
    event = _make_event(client, faculty_headers)

    register = client.post(f"/api/events/{event['id']}/register", headers=student_headers)
    assert register.status_code == 201

    duplicate = client.post(f"/api/events/{event['id']}/register", headers=student_headers)
    assert duplicate.status_code == 409

    updated_event = client.get(f"/api/events/{event['id']}").json()
    assert updated_event["registered_count"] == 1

    mine = client.get("/api/events/registrations/me", headers=student_headers)
    assert mine.json() == [event["id"]]

    unregister = client.post(f"/api/events/{event['id']}/unregister", headers=student_headers)
    assert unregister.status_code == 204

    after = client.get(f"/api/events/{event['id']}").json()
    assert after["registered_count"] == 0

    # re-register after unregistering should work (flips cancelled -> registered)
    again = client.post(f"/api/events/{event['id']}/register", headers=student_headers)
    assert again.status_code == 201
    assert client.get(f"/api/events/{event['id']}").json()["registered_count"] == 1


def test_capacity_enforced_server_side(client, make_auth_headers):
    faculty_headers, _ = make_auth_headers("faculty")
    event = _make_event(client, faculty_headers, capacity=2)

    students = [make_auth_headers("student") for _ in range(3)]

    first = client.post(f"/api/events/{event['id']}/register", headers=students[0][0])
    second = client.post(f"/api/events/{event['id']}/register", headers=students[1][0])
    third = client.post(f"/api/events/{event['id']}/register", headers=students[2][0])

    assert first.status_code == 201
    assert second.status_code == 201
    assert third.status_code == 409

    assert client.get(f"/api/events/{event['id']}").json()["registered_count"] == 2


def test_capacity_freed_by_unregistering(client, make_auth_headers):
    faculty_headers, _ = make_auth_headers("faculty")
    event = _make_event(client, faculty_headers, capacity=1)

    s1_headers, _ = make_auth_headers("student")
    s2_headers, _ = make_auth_headers("student")

    assert client.post(f"/api/events/{event['id']}/register", headers=s1_headers).status_code == 201
    assert client.post(f"/api/events/{event['id']}/register", headers=s2_headers).status_code == 409

    client.post(f"/api/events/{event['id']}/unregister", headers=s1_headers)
    assert client.post(f"/api/events/{event['id']}/register", headers=s2_headers).status_code == 201


def test_favorite_toggle_flow(client, make_auth_headers):
    faculty_headers, _ = make_auth_headers("faculty")
    student_headers, _ = make_auth_headers("student")
    event = _make_event(client, faculty_headers)

    add = client.post(f"/api/events/{event['id']}/favorite", headers=student_headers)
    assert add.status_code == 204

    mine = client.get("/api/events/favorites/me", headers=student_headers)
    assert mine.json() == [event["id"]]

    remove = client.delete(f"/api/events/{event['id']}/favorite", headers=student_headers)
    assert remove.status_code == 204
    assert client.get("/api/events/favorites/me", headers=student_headers).json() == []
