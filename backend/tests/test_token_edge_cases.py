from datetime import timedelta

from jose import jwt

from app.core.config import get_settings
from app.core.time import utc_now


def test_malformed_token_rejected(client):
    response = client.get(
        "/api/auth/me", headers={"Authorization": "Bearer not-a-real-token"}
    )
    assert response.status_code == 401


def test_expired_access_token_rejected(client, make_auth_headers):
    _, user_id = make_auth_headers("student")
    settings = get_settings()

    expired_payload = {
        "sub": str(user_id),
        "role": "student",
        "type": "access",
        "exp": utc_now() - timedelta(minutes=1),
    }
    expired_token = jwt.encode(
        expired_payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm
    )

    response = client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {expired_token}"}
    )
    assert response.status_code == 401


def test_refresh_token_rejected_on_access_only_endpoint(client):
    settings = get_settings()
    # A refresh-typed token should not work as an access token.
    refresh_shaped = jwt.encode(
        {"sub": "1", "jti": "fake", "type": "refresh", "exp": utc_now() + timedelta(days=1)},
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    response = client.get(
        "/api/auth/me", headers={"Authorization": f"Bearer {refresh_shaped}"}
    )
    assert response.status_code == 401


def test_token_signed_with_wrong_secret_rejected(client):
    settings = get_settings()
    bad_token = jwt.encode(
        {"sub": "1", "role": "student", "type": "access", "exp": utc_now() + timedelta(minutes=5)},
        "wrong-secret",
        algorithm=settings.jwt_algorithm,
    )
    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {bad_token}"})
    assert response.status_code == 401
