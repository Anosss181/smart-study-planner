
from pathlib import Path

import pytest

from flask import Flask, g, session

from database import db
from routes.auth import auth_bp
from services.auth_service import (
    register_user,
    authenticate_user
)
from utils.auth_validation import validate_login
from utils.auth_guard import login_required


EMAIL = "anas@example.com"
PASSWORD = "StudyPlanner2026!"


@pytest.fixture
def user_id(tmp_path, monkeypatch):

    monkeypatch.setattr(
        db,
        "DB_PATH",
        tmp_path / "test.db"
    )

    db.init_db()

    registered_id, errors = register_user(
        "Anas",
        EMAIL,
        PASSWORD,
        PASSWORD
    )

    assert registered_id is not None
    assert errors == {}

    return registered_id


@pytest.fixture
def client(user_id):

    root = Path(__file__).resolve().parents[1]

    app = Flask(
        __name__,
        template_folder=str(root / "templates"),
        static_folder=str(root / "static")
    )

    app.config.update(
        TESTING=True,
        SECRET_KEY="testing-only"
    )

    app.register_blueprint(auth_bp)

    @app.route("/")
    @app.route("/dashboard")
    @login_required
    def home():
        return str(g.user["id"])

    return app.test_client()


def get_csrf_token(client):

    client.get("/login")

    with client.session_transaction() as sess:
        return sess["csrf_token"]


def login(client):

    token = get_csrf_token(client)

    return client.post(
        "/login",
        data={
            "email": EMAIL,
            "password": PASSWORD,
            "csrf_token": token
        }
    )


# =========================
# Login Validation Tests
# =========================

def test_valid_login_input():

    assert validate_login(EMAIL, PASSWORD) == {}


def test_empty_login_fields():

    errors = validate_login("", "")

    assert "email" in errors
    assert "password" in errors


def test_invalid_login_email():

    errors = validate_login(
        "invalid-email", PASSWORD
    )

    assert "email" in errors


def test_excessive_password_length():

    errors = validate_login(EMAIL, "a" * 129)

    assert "password" in errors


# =========================
# Authentication Service
# =========================

def test_valid_credentials(user_id):

    result, errors = authenticate_user(
        EMAIL, PASSWORD
    )

    assert result == user_id
    assert errors == {}


def test_wrong_password(user_id):

    result, errors = authenticate_user(
        EMAIL, "WrongPassword"
    )

    assert result is None
    assert "login" in errors


def test_unknown_email(user_id):

    result, errors = authenticate_user(
        "unknown@example.com", PASSWORD
    )

    assert result is None
    assert "login" in errors


def test_email_normalization(user_id):

    result, errors = authenticate_user(
        " ANAS@EXAMPLE.COM ", PASSWORD
    )

    assert result == user_id
    assert errors == {}


# =========================
# Login Route and Session
# =========================

def test_login_page(client):

    response = client.get("/login")

    assert response.status_code == 200
    assert b"Welcome Back" in response.data


def test_successful_login(client, user_id):

    response = login(client)

    assert response.status_code == 302

    with client.session_transaction() as sess:
        assert sess["user_id"] == user_id


def test_failed_login(client):

    token = get_csrf_token(client)

    response = client.post(
        "/login",
        data={
            "email": EMAIL,
            "password": "WrongPassword",
            "csrf_token": token
        }
    )

    assert response.status_code == 200
    assert b"Invalid email or password." in response.data

    with client.session_transaction() as sess:
        assert "user_id" not in sess


def test_login_missing_csrf(client):

    response = client.post(
        "/login",
        data={
            "email": EMAIL,
            "password": PASSWORD
        }
    )

    assert response.status_code == 400


def test_login_invalid_csrf(client):

    get_csrf_token(client)

    response = client.post(
        "/login",
        data={
            "email": EMAIL,
            "password": PASSWORD,
            "csrf_token": "invalid-token"
        }
    )

    assert response.status_code == 400


def test_session_does_not_store_password(client):

    login(client)

    with client.session_transaction() as sess:
        assert "password" not in sess
        assert "password_hash" not in sess


def test_csrf_token_rotated_after_login(client):

    old_token = get_csrf_token(client)

    login(client)

    with client.session_transaction() as sess:
        assert sess["csrf_token"] != old_token


def test_session_persistence(client, user_id):

    login(client)

    response = client.get("/dashboard")

    assert response.status_code == 200
    assert response.data == str(user_id).encode()


# =========================
# Protected Routes
# =========================

def test_unauthenticated_access(client):

    response = client.get("/dashboard")

    assert response.status_code == 302
    assert response.location == "/login"


def test_nonexistent_user_session(client):

    with client.session_transaction() as sess:
        sess["user_id"] = 999999

    response = client.get("/dashboard")

    assert response.status_code == 302

    with client.session_transaction() as sess:
        assert "user_id" not in sess


def test_invalid_user_session(client):

    with client.session_transaction() as sess:
        sess["user_id"] = "invalid"

    response = client.get("/dashboard")

    assert response.status_code == 302

    with client.session_transaction() as sess:
        assert "user_id" not in sess


# =========================
# Logout Tests
# =========================

def test_logout_rejects_get(client):

    login(client)

    response = client.get("/logout")

    assert response.status_code == 405


def test_logout_invalid_csrf(client):

    login(client)

    response = client.post(
        "/logout",
        data={"csrf_token": "invalid-token"}
    )

    assert response.status_code == 400

    with client.session_transaction() as sess:
        assert "user_id" in sess


def test_logout_missing_csrf(client):

    login(client)

    response = client.post("/logout")

    assert response.status_code == 400

    with client.session_transaction() as sess:
        assert "user_id" in sess


def test_successful_logout(client):

    login(client)

    with client.session_transaction() as sess:
        token = sess["csrf_token"]

    response = client.post(
        "/logout",
        data={"csrf_token": token}
    )

    assert response.status_code == 302
    assert response.location == "/login"

    with client.session_transaction() as sess:
        assert len(sess) == 0


def test_protected_access_after_logout(client):

    login(client)

    with client.session_transaction() as sess:
        token = sess["csrf_token"]

    client.post(
        "/logout",
        data={"csrf_token": token}
    )

    response = client.get("/dashboard")

    assert response.status_code == 302
    assert response.location == "/login"
