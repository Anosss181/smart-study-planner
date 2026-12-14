
import pytest

from app import create_app
from database import db
from services.auth_service import register_user


@pytest.fixture
def authenticated_client(tmp_path, monkeypatch):

    monkeypatch.setattr(
        db,
        "DB_PATH",
        tmp_path / "integration_test.db"
    )

    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "testing-only-secret",
        "SESSION_COOKIE_SECURE": False
    })

    password = "StudyPlanner2026!"

    user_id, errors = register_user(
        "Test User",
        "test@example.com",
        password,
        password
    )

    assert user_id is not None
    assert errors == {}

    app.config["TEST_USER_ID"] = user_id

    client = app.test_client()

    response = client.get("/login")
    assert response.status_code == 200

    with client.session_transaction() as session:
        token = session["csrf_token"]

    response = client.post("/login", data={
        "email": "test@example.com",
        "password": password,
        "csrf_token": token
    })

    assert response.status_code == 302

    with client.session_transaction() as session:
        assert session["user_id"] == user_id
        token = session["csrf_token"]

    client.environ_base["HTTP_X_CSRF_TOKEN"] = token

    return client


@pytest.fixture
def user_id(authenticated_client):

    return authenticated_client.application.config[
        "TEST_USER_ID"
    ]

