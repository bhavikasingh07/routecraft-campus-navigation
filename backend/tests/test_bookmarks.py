def test_bookmark_toggle_flow(client, make_auth_headers):
    admin_headers, _ = make_auth_headers("admin")
    student_headers, _ = make_auth_headers("student")

    resource = client.post(
        "/api/resources",
        json={"name": "Health Center", "category": "medical"},
        headers=admin_headers,
    ).json()

    empty = client.get("/api/resources/bookmarks/me", headers=student_headers)
    assert empty.json() == []

    add = client.post(f"/api/resources/{resource['id']}/bookmark", headers=student_headers)
    assert add.status_code == 204

    listed = client.get("/api/resources/bookmarks/me", headers=student_headers)
    assert len(listed.json()) == 1
    assert listed.json()[0]["id"] == resource["id"]

    # idempotent
    add_again = client.post(f"/api/resources/{resource['id']}/bookmark", headers=student_headers)
    assert add_again.status_code == 204
    assert len(client.get("/api/resources/bookmarks/me", headers=student_headers).json()) == 1

    remove = client.delete(f"/api/resources/{resource['id']}/bookmark", headers=student_headers)
    assert remove.status_code == 204
    assert client.get("/api/resources/bookmarks/me", headers=student_headers).json() == []
