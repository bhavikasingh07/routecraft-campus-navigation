from datetime import date, timedelta

from app.core.time import utc_now


def test_analytics_requires_admin(client, make_auth_headers):
    student_headers, _ = make_auth_headers("student")
    response = client.get("/api/analytics/summary", headers=student_headers)
    assert response.status_code == 403


def test_analytics_summary_reflects_real_data(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")
    student_headers, student_id = make_auth_headers("student")
    faculty_headers, _ = make_auth_headers("faculty")

    building = client.post(
        "/api/buildings",
        json={"name": "Analytics Block", "category": "academic", "latitude": 1, "longitude": 1},
        headers=admin_headers,
    ).json()
    classroom = client.post(
        "/api/classrooms",
        json={"building_id": building["id"], "room_number": "AN-101", "capacity": 20},
        headers=admin_headers,
    ).json()

    start = utc_now() + timedelta(days=1)
    client.post(
        "/api/bookings",
        json={
            "classroom_id": classroom["id"],
            "start_time": start.isoformat(),
            "end_time": (start + timedelta(hours=1)).isoformat(),
        },
        headers=student_headers,
    )

    event = client.post(
        "/api/events",
        json={
            "title": "Analytics Event",
            "start_time": start.isoformat(),
            "end_time": (start + timedelta(hours=1)).isoformat(),
        },
        headers=faculty_headers,
    ).json()
    client.post(f"/api/events/{event['id']}/register", headers=student_headers)

    client.post(
        "/api/lostfound",
        json={
            "item_type": "lost",
            "title": "Analytics Backpack",
            "category": "bags",
            "event_date": date.today().isoformat(),
        },
        headers=student_headers,
    )
    found = client.post(
        "/api/lostfound",
        json={
            "item_type": "found",
            "title": "Analytics Wallet",
            "category": "accessories",
            "event_date": date.today().isoformat(),
        },
        headers=student_headers,
    ).json()
    client.post(f"/api/lostfound/{found['id']}/resolve", headers=student_headers)

    summary = client.get("/api/analytics/summary", headers=admin_headers).json()

    assert summary["total_users"] >= 3
    assert summary["active_users_7d"] >= 1
    assert summary["total_bookings"] >= 1
    assert summary["total_event_registrations"] >= 1
    assert summary["lost_items_count"] >= 1
    assert summary["found_items_count"] >= 1
    assert summary["resolution_rate"] > 0
    assert len(summary["bookings_over_time"]) == 15
    assert len(summary["event_registrations_over_time"]) == 15
    assert any(c["category"] == "bags" for c in summary["lost_found_by_category"])
    assert any(r["room_number"] == "AN-101" for r in summary["busiest_classrooms"])
