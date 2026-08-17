from datetime import timedelta

from app.core.time import utc_now


def test_booking_accepts_timezone_aware_iso_string_like_the_frontend_sends(
    client, make_auth_headers
):
    """Regression test: the frontend sends `Date.toISOString()`, which is
    timezone-aware (suffixed with "Z"). Comparing that directly against the
    naive `utc_now()` used internally used to raise TypeError.
    """
    admin_headers, _ = make_auth_headers("admin")
    student_headers, _ = make_auth_headers("student")

    building = client.post(
        "/api/buildings",
        json={"name": "TZ Block", "category": "academic", "latitude": 1, "longitude": 1},
        headers=admin_headers,
    ).json()
    classroom = client.post(
        "/api/classrooms",
        json={"building_id": building["id"], "room_number": "TZ-101", "capacity": 20},
        headers=admin_headers,
    ).json()

    start = utc_now() + timedelta(days=1)
    end = start + timedelta(hours=1)
    # Explicit "Z" suffix, exactly like `new Date(...).toISOString()`.
    response = client.post(
        "/api/bookings",
        json={
            "classroom_id": classroom["id"],
            "start_time": start.isoformat() + "Z",
            "end_time": end.isoformat() + "Z",
        },
        headers=student_headers,
    )
    assert response.status_code == 201


def test_booking_accepts_explicit_utc_offset(client, make_auth_headers):
    _, _ = make_auth_headers("admin")
    admin_headers, _ = make_auth_headers("admin")
    student_headers, _ = make_auth_headers("student")

    building = client.post(
        "/api/buildings",
        json={"name": "TZ Block 2", "category": "academic", "latitude": 1, "longitude": 1},
        headers=admin_headers,
    ).json()
    classroom = client.post(
        "/api/classrooms",
        json={"building_id": building["id"], "room_number": "TZ-102", "capacity": 20},
        headers=admin_headers,
    ).json()

    start = utc_now() + timedelta(days=1)
    end = start + timedelta(hours=1)
    response = client.post(
        "/api/bookings",
        json={
            "classroom_id": classroom["id"],
            "start_time": start.isoformat() + "+00:00",
            "end_time": end.isoformat() + "+00:00",
        },
        headers=student_headers,
    )
    assert response.status_code == 201


def test_event_create_accepts_timezone_aware_iso_string(client, make_auth_headers):
    faculty_headers, _ = make_auth_headers("faculty")
    start = utc_now() + timedelta(days=1)
    end = start + timedelta(hours=1)

    response = client.post(
        "/api/events",
        json={
            "title": "TZ Event",
            "start_time": start.isoformat() + "Z",
            "end_time": end.isoformat() + "Z",
        },
        headers=faculty_headers,
    )
    assert response.status_code == 201
