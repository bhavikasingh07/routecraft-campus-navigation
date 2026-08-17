from datetime import timedelta

from app.core.time import utc_now


def _make_classroom(client, admin_headers):
    building = client.post(
        "/api/buildings",
        json={"name": "Eng Block", "category": "academic", "latitude": 1, "longitude": 1},
        headers=admin_headers,
    ).json()
    classroom = client.post(
        "/api/classrooms",
        json={"building_id": building["id"], "room_number": "E-101", "capacity": 40},
        headers=admin_headers,
    ).json()
    return classroom


def test_create_booking_success(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")
    student_headers, _ = make_auth_headers("student")
    classroom = _make_classroom(client, admin_headers)

    start = utc_now() + timedelta(days=1, hours=9)
    end = start + timedelta(hours=1)
    response = client.post(
        "/api/bookings",
        json={
            "classroom_id": classroom["id"],
            "start_time": start.isoformat(),
            "end_time": end.isoformat(),
            "purpose": "Study group",
        },
        headers=student_headers,
    )
    assert response.status_code == 201
    assert response.json()["status"] == "confirmed"


def test_exact_duplicate_booking_rejected(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")
    student_headers, _ = make_auth_headers("student")
    classroom = _make_classroom(client, admin_headers)

    start = utc_now() + timedelta(days=1, hours=9)
    end = start + timedelta(hours=1)
    payload = {
        "classroom_id": classroom["id"],
        "start_time": start.isoformat(),
        "end_time": end.isoformat(),
    }
    first = client.post("/api/bookings", json=payload, headers=student_headers)
    assert first.status_code == 201

    second = client.post("/api/bookings", json=payload, headers=student_headers)
    assert second.status_code == 409


def test_partial_overlap_rejected_both_directions(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")
    student_headers, _ = make_auth_headers("student")
    classroom = _make_classroom(client, admin_headers)

    base = utc_now() + timedelta(days=1, hours=9)
    client.post(
        "/api/bookings",
        json={
            "classroom_id": classroom["id"],
            "start_time": base.isoformat(),
            "end_time": (base + timedelta(hours=2)).isoformat(),
        },
        headers=student_headers,
    )

    # Overlaps the tail of the existing booking.
    overlap_start_before = client.post(
        "/api/bookings",
        json={
            "classroom_id": classroom["id"],
            "start_time": (base - timedelta(hours=1)).isoformat(),
            "end_time": (base + timedelta(minutes=30)).isoformat(),
        },
        headers=student_headers,
    )
    assert overlap_start_before.status_code == 409

    # Overlaps the head of the existing booking.
    overlap_end_after = client.post(
        "/api/bookings",
        json={
            "classroom_id": classroom["id"],
            "start_time": (base + timedelta(hours=1, minutes=30)).isoformat(),
            "end_time": (base + timedelta(hours=3)).isoformat(),
        },
        headers=student_headers,
    )
    assert overlap_end_after.status_code == 409

    # Fully contained within the existing booking.
    fully_contained = client.post(
        "/api/bookings",
        json={
            "classroom_id": classroom["id"],
            "start_time": (base + timedelta(minutes=15)).isoformat(),
            "end_time": (base + timedelta(minutes=45)).isoformat(),
        },
        headers=student_headers,
    )
    assert fully_contained.status_code == 409

    # Fully contains the existing booking.
    fully_contains = client.post(
        "/api/bookings",
        json={
            "classroom_id": classroom["id"],
            "start_time": (base - timedelta(hours=1)).isoformat(),
            "end_time": (base + timedelta(hours=4)).isoformat(),
        },
        headers=student_headers,
    )
    assert fully_contains.status_code == 409


def test_adjacent_bookings_are_allowed(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")
    student_headers, _ = make_auth_headers("student")
    classroom = _make_classroom(client, admin_headers)

    base = utc_now() + timedelta(days=1, hours=9)
    first = client.post(
        "/api/bookings",
        json={
            "classroom_id": classroom["id"],
            "start_time": base.isoformat(),
            "end_time": (base + timedelta(hours=1)).isoformat(),
        },
        headers=student_headers,
    )
    assert first.status_code == 201

    # Starts exactly when the first one ends — should NOT conflict.
    back_to_back = client.post(
        "/api/bookings",
        json={
            "classroom_id": classroom["id"],
            "start_time": (base + timedelta(hours=1)).isoformat(),
            "end_time": (base + timedelta(hours=2)).isoformat(),
        },
        headers=student_headers,
    )
    assert back_to_back.status_code == 201


def test_different_classrooms_do_not_conflict(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")
    student_headers, _ = make_auth_headers("student")
    classroom_a = _make_classroom(client, admin_headers)
    building_b = client.post(
        "/api/buildings",
        json={"name": "CS Block", "category": "academic", "latitude": 2, "longitude": 2},
        headers=admin_headers,
    ).json()
    classroom_b = client.post(
        "/api/classrooms",
        json={"building_id": building_b["id"], "room_number": "CS-101", "capacity": 30},
        headers=admin_headers,
    ).json()

    start = utc_now() + timedelta(days=1, hours=9)
    end = start + timedelta(hours=1)
    for classroom in (classroom_a, classroom_b):
        response = client.post(
            "/api/bookings",
            json={
                "classroom_id": classroom["id"],
                "start_time": start.isoformat(),
                "end_time": end.isoformat(),
            },
            headers=student_headers,
        )
        assert response.status_code == 201


def test_past_booking_rejected(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")
    student_headers, _ = make_auth_headers("student")
    classroom = _make_classroom(client, admin_headers)

    start = utc_now() - timedelta(hours=2)
    end = start + timedelta(hours=1)
    response = client.post(
        "/api/bookings",
        json={
            "classroom_id": classroom["id"],
            "start_time": start.isoformat(),
            "end_time": end.isoformat(),
        },
        headers=student_headers,
    )
    assert response.status_code == 422


def test_end_before_start_rejected(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")
    student_headers, _ = make_auth_headers("student")
    classroom = _make_classroom(client, admin_headers)

    start = utc_now() + timedelta(days=1)
    response = client.post(
        "/api/bookings",
        json={
            "classroom_id": classroom["id"],
            "start_time": start.isoformat(),
            "end_time": (start - timedelta(hours=1)).isoformat(),
        },
        headers=student_headers,
    )
    assert response.status_code == 422


def test_cancel_frees_the_slot_for_rebooking(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")
    student_headers, _ = make_auth_headers("student")
    classroom = _make_classroom(client, admin_headers)

    start = utc_now() + timedelta(days=1, hours=9)
    end = start + timedelta(hours=1)
    payload = {
        "classroom_id": classroom["id"],
        "start_time": start.isoformat(),
        "end_time": end.isoformat(),
    }
    booking = client.post("/api/bookings", json=payload, headers=student_headers).json()

    still_conflicts = client.post("/api/bookings", json=payload, headers=student_headers)
    assert still_conflicts.status_code == 409

    cancel = client.post(f"/api/bookings/{booking['id']}/cancel", headers=student_headers)
    assert cancel.status_code == 200
    assert cancel.json()["status"] == "cancelled"

    now_allowed = client.post("/api/bookings", json=payload, headers=student_headers)
    assert now_allowed.status_code == 201


def test_cancel_requires_ownership_or_admin(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")
    owner_headers, _ = make_auth_headers("student")
    other_headers, _ = make_auth_headers("student")
    classroom = _make_classroom(client, admin_headers)

    start = utc_now() + timedelta(days=1, hours=9)
    booking = client.post(
        "/api/bookings",
        json={
            "classroom_id": classroom["id"],
            "start_time": start.isoformat(),
            "end_time": (start + timedelta(hours=1)).isoformat(),
        },
        headers=owner_headers,
    ).json()

    denied = client.post(f"/api/bookings/{booking['id']}/cancel", headers=other_headers)
    assert denied.status_code == 403

    allowed_by_admin = client.post(f"/api/bookings/{booking['id']}/cancel", headers=admin_headers)
    assert allowed_by_admin.status_code == 200


def test_my_bookings_and_classroom_schedule_endpoints(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")
    student_headers, _ = make_auth_headers("student")
    classroom = _make_classroom(client, admin_headers)

    start = utc_now() + timedelta(days=1, hours=9)
    client.post(
        "/api/bookings",
        json={
            "classroom_id": classroom["id"],
            "start_time": start.isoformat(),
            "end_time": (start + timedelta(hours=1)).isoformat(),
        },
        headers=student_headers,
    )

    mine = client.get("/api/bookings/me", headers=student_headers)
    assert len(mine.json()) == 1

    schedule = client.get("/api/bookings", params={"classroom_id": classroom["id"]})
    assert len(schedule.json()) == 1
