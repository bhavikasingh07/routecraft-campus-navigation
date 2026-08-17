from datetime import date, timedelta


def test_report_and_search_flow(client, make_auth_headers):
    student_headers, student_id = make_auth_headers("student")

    created = client.post(
        "/api/lostfound",
        json={
            "item_type": "lost",
            "title": "Blue backpack",
            "category": "bags",
            "event_date": date.today().isoformat(),
        },
        headers=student_headers,
    )
    assert created.status_code == 201
    item = created.json()
    assert item["status"] == "open"
    assert item["reporter_id"] == student_id

    listed = client.get("/api/lostfound", params={"search": "backpack"})
    assert len(listed.json()) == 1

    filtered_type = client.get("/api/lostfound", params={"item_type": "found"})
    assert filtered_type.json() == []


def test_resolve_requires_ownership_or_admin(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")
    owner_headers, _ = make_auth_headers("student")
    other_headers, _ = make_auth_headers("student")

    item = client.post(
        "/api/lostfound",
        json={
            "item_type": "found",
            "title": "ID card",
            "category": "documents",
            "event_date": date.today().isoformat(),
        },
        headers=owner_headers,
    ).json()

    denied = client.post(f"/api/lostfound/{item['id']}/resolve", headers=other_headers)
    assert denied.status_code == 403

    resolved = client.post(f"/api/lostfound/{item['id']}/resolve", headers=owner_headers)
    assert resolved.status_code == 200
    assert resolved.json()["status"] == "resolved"

    # admin can resolve someone else's item too
    item2 = client.post(
        "/api/lostfound",
        json={
            "item_type": "lost",
            "title": "Umbrella",
            "category": "accessories",
            "event_date": date.today().isoformat(),
        },
        headers=owner_headers,
    ).json()
    resolved_by_admin = client.post(f"/api/lostfound/{item2['id']}/resolve", headers=admin_headers)
    assert resolved_by_admin.status_code == 200


def test_match_suggestions_surface_opposite_type_same_category(client, make_auth_headers):
    student_headers, _ = make_auth_headers("student")
    other_headers, _ = make_auth_headers("student")

    lost = client.post(
        "/api/lostfound",
        json={
            "item_type": "lost",
            "title": "Silver water bottle",
            "category": "accessories",
            "event_date": date.today().isoformat(),
        },
        headers=student_headers,
    ).json()

    found_match = client.post(
        "/api/lostfound",
        json={
            "item_type": "found",
            "title": "Water bottle found near gym",
            "category": "accessories",
            "event_date": (date.today() - timedelta(days=1)).isoformat(),
        },
        headers=other_headers,
    ).json()

    # different category, should not match
    client.post(
        "/api/lostfound",
        json={
            "item_type": "found",
            "title": "Found keys",
            "category": "keys",
            "event_date": date.today().isoformat(),
        },
        headers=other_headers,
    )

    matches = client.get(f"/api/lostfound/{lost['id']}/matches")
    match_ids = [m["id"] for m in matches.json()]
    assert found_match["id"] in match_ids
    assert len(match_ids) == 1


def test_admin_can_delete_item(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")
    student_headers, _ = make_auth_headers("student")

    item = client.post(
        "/api/lostfound",
        json={
            "item_type": "lost",
            "title": "Spam item",
            "category": "other",
            "event_date": date.today().isoformat(),
        },
        headers=student_headers,
    ).json()

    denied = client.delete(f"/api/lostfound/{item['id']}", headers=student_headers)
    assert denied.status_code == 403

    allowed = client.delete(f"/api/lostfound/{item['id']}", headers=admin_headers)
    assert allowed.status_code == 204


def test_image_upload_requires_ownership(client, make_auth_headers, tmp_path, monkeypatch):
    from app.services import lostfound_service

    monkeypatch.setattr(lostfound_service.settings, "uploads_dir", tmp_path)

    owner_headers, _ = make_auth_headers("student")
    other_headers, _ = make_auth_headers("student")

    item = client.post(
        "/api/lostfound",
        json={
            "item_type": "lost",
            "title": "Notebook",
            "category": "other",
            "event_date": date.today().isoformat(),
        },
        headers=owner_headers,
    ).json()

    denied = client.post(
        f"/api/lostfound/{item['id']}/image",
        files={"file": ("photo.png", b"\x89PNG\r\n\x1a\n" + b"0" * 20, "image/png")},
        headers=other_headers,
    )
    assert denied.status_code == 403

    allowed = client.post(
        f"/api/lostfound/{item['id']}/image",
        files={"file": ("photo.png", b"\x89PNG\r\n\x1a\n" + b"0" * 20, "image/png")},
        headers=owner_headers,
    )
    assert allowed.status_code == 200
    assert allowed.json()["image_url"].startswith("/uploads/lostfound/")
