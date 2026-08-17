import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db
from app.db.base import Base
import app.models  # noqa: F401  (registers models on Base.metadata)
from app.main import app


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session: Session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture()
def client(db_session):
    def _get_db_override():
        yield db_session

    app.dependency_overrides[get_db] = _get_db_override
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def make_auth_headers(client):
    """Registers a user with the given role and returns (headers, user_id)."""

    counter = {"n": 0}

    def _make(role: str = "student"):
        counter["n"] += 1
        email = f"{role}{counter['n']}@campus.edu"
        response = client.post(
            "/api/auth/register",
            json={
                "email": email,
                "password": "password123",
                "full_name": f"Test {role.title()}",
                "role": role,
            },
        )
        assert response.status_code == 201, response.text
        token = response.json()["access_token"]
        me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        return {"Authorization": f"Bearer {token}"}, me.json()["id"]

    return _make
