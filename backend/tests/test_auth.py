def test_register_login_me_flow(client):
    register = client.post(
        "/api/auth/register",
        json={
            "email": "ada@campus.edu",
            "password": "supersecret1",
            "full_name": "Ada Lovelace",
            "role": "student",
        },
    )
    assert register.status_code == 201
    tokens = register.json()
    assert "access_token" in tokens and "refresh_token" in tokens

    duplicate = client.post(
        "/api/auth/register",
        json={
            "email": "ada@campus.edu",
            "password": "supersecret1",
            "full_name": "Ada Lovelace",
        },
    )
    assert duplicate.status_code == 409

    login = client.post(
        "/api/auth/login", json={"email": "ada@campus.edu", "password": "supersecret1"}
    )
    assert login.status_code == 200
    access = login.json()["access_token"]

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {access}"})
    assert me.status_code == 200
    assert me.json()["email"] == "ada@campus.edu"
    assert me.json()["role"] == "student"

    wrong_password = client.post(
        "/api/auth/login", json={"email": "ada@campus.edu", "password": "wrong"}
    )
    assert wrong_password.status_code == 401

    no_token = client.get("/api/auth/me")
    assert no_token.status_code in (401, 403)


def test_refresh_rotates_token_and_revokes_old_one(client):
    register = client.post(
        "/api/auth/register",
        json={"email": "grace@campus.edu", "password": "supersecret1", "full_name": "Grace"},
    )
    old_refresh = register.json()["refresh_token"]

    refreshed = client.post("/api/auth/refresh", json={"refresh_token": old_refresh})
    assert refreshed.status_code == 200
    new_tokens = refreshed.json()
    assert new_tokens["refresh_token"] != old_refresh

    reuse_old = client.post("/api/auth/refresh", json={"refresh_token": old_refresh})
    assert reuse_old.status_code == 401


def test_logout_revokes_refresh_token(client):
    register = client.post(
        "/api/auth/register",
        json={"email": "alan@campus.edu", "password": "supersecret1", "full_name": "Alan"},
    )
    refresh_token = register.json()["refresh_token"]

    logout = client.post("/api/auth/logout", json={"refresh_token": refresh_token})
    assert logout.status_code == 204

    after_logout = client.post("/api/auth/refresh", json={"refresh_token": refresh_token})
    assert after_logout.status_code == 401


def test_profile_update_and_avatar_upload(client, make_auth_headers, tmp_path, monkeypatch):
    from app.services import user_service

    monkeypatch.setattr(user_service.settings, "uploads_dir", tmp_path)

    headers, _ = make_auth_headers("student")

    updated = client.patch(
        "/api/users/me", json={"full_name": "New Name"}, headers=headers
    )
    assert updated.status_code == 200
    assert updated.json()["full_name"] == "New Name"

    avatar = client.post(
        "/api/users/me/avatar",
        files={"file": ("avatar.png", b"\x89PNG\r\n\x1a\n" + b"0" * 20, "image/png")},
        headers=headers,
    )
    assert avatar.status_code == 200
    assert avatar.json()["profile_image_url"].startswith("/uploads/profiles/")
    assert (tmp_path / "profiles").exists()
