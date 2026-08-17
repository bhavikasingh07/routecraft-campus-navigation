from datetime import timedelta

from app.core.time import utc_now


def test_building_crud_flow(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")

    create = client.post(
        "/api/buildings",
        json={
            "name": "Central Library",
            "category": "library",
            "latitude": 12.9,
            "longitude": 77.6,
            "facilities": ["wifi", "reading room"],
        },
        headers=admin_headers,
    )
    assert create.status_code == 201
    building_id = create.json()["id"]

    listed = client.get("/api/buildings")
    assert listed.status_code == 200
    assert any(b["id"] == building_id for b in listed.json())

    filtered = client.get("/api/buildings", params={"category": "library"})
    assert all(b["category"] == "library" for b in filtered.json())

    updated = client.patch(
        f"/api/buildings/{building_id}", json={"hours": "8am-10pm"}, headers=admin_headers
    )
    assert updated.status_code == 200
    assert updated.json()["hours"] == "8am-10pm"

    deleted = client.delete(f"/api/buildings/{building_id}", headers=admin_headers)
    assert deleted.status_code == 204
    assert client.get(f"/api/buildings/{building_id}").status_code == 404


def test_building_mutation_requires_admin(client, make_auth_headers):
    student_headers, _ = make_auth_headers("student")

    denied = client.post(
        "/api/buildings",
        json={"name": "Blocked", "category": "academic", "latitude": 1, "longitude": 1},
        headers=student_headers,
    )
    assert denied.status_code == 403

    anonymous = client.post(
        "/api/buildings",
        json={"name": "Blocked", "category": "academic", "latitude": 1, "longitude": 1},
    )
    assert anonymous.status_code == 403 or anonymous.status_code == 401


def test_classroom_requires_existing_building(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")

    building = client.post(
        "/api/buildings",
        json={"name": "Eng Block", "category": "academic", "latitude": 1, "longitude": 1},
        headers=admin_headers,
    ).json()

    created = client.post(
        "/api/classrooms",
        json={"building_id": building["id"], "room_number": "E-101", "capacity": 60},
        headers=admin_headers,
    )
    assert created.status_code == 201

    filtered = client.get(
        "/api/classrooms", params={"building_id": building["id"], "min_capacity": 50}
    )
    assert len(filtered.json()) == 1


def test_event_crud_and_registered_count(client, make_auth_headers):
    faculty_headers, faculty_id = make_auth_headers("faculty")

    start = utc_now() + timedelta(days=1)
    end = start + timedelta(hours=2)
    created = client.post(
        "/api/events",
        json={
            "title": "Hack Night",
            "start_time": start.isoformat(),
            "end_time": end.isoformat(),
            "capacity": 50,
        },
        headers=faculty_headers,
    )
    assert created.status_code == 201
    body = created.json()
    assert body["organizer_id"] == faculty_id
    assert body["registered_count"] == 0

    bad_times = client.post(
        "/api/events",
        json={"title": "Bad", "start_time": end.isoformat(), "end_time": start.isoformat()},
        headers=faculty_headers,
    )
    assert bad_times.status_code == 422


def test_event_creation_requires_faculty_or_admin(client, make_auth_headers):
    student_headers, _ = make_auth_headers("student")
    start = utc_now() + timedelta(days=1)
    end = start + timedelta(hours=1)

    denied = client.post(
        "/api/events",
        json={"title": "Nope", "start_time": start.isoformat(), "end_time": end.isoformat()},
        headers=student_headers,
    )
    assert denied.status_code == 403


def test_event_update_restricted_to_owner_or_admin(client, make_auth_headers):
    faculty_headers, _ = make_auth_headers("faculty")
    other_faculty_headers, _ = make_auth_headers("faculty")
    start = utc_now() + timedelta(days=1)
    end = start + timedelta(hours=1)

    event = client.post(
        "/api/events",
        json={"title": "Owned", "start_time": start.isoformat(), "end_time": end.isoformat()},
        headers=faculty_headers,
    ).json()

    denied = client.patch(
        f"/api/events/{event['id']}",
        json={"title": "Hijacked"},
        headers=other_faculty_headers,
    )
    assert denied.status_code == 403

    allowed = client.patch(
        f"/api/events/{event['id']}", json={"title": "Renamed"}, headers=faculty_headers
    )
    assert allowed.status_code == 200
    assert allowed.json()["title"] == "Renamed"


def test_resource_search(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")
    client.post(
        "/api/resources",
        json={"name": "Health Center", "category": "medical"},
        headers=admin_headers,
    )
    client.post(
        "/api/resources",
        json={"name": "Central Cafeteria", "category": "cafeteria"},
        headers=admin_headers,
    )

    results = client.get("/api/resources", params={"search": "health"})
    assert len(results.json()) == 1
    assert results.json()[0]["name"] == "Health Center"
