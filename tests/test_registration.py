
import pytest

from flask import Flask
from pathlib import Path

from database import db
from database.operations import get_user_by_email
from routes.auth import auth_bp
from services.auth_service import register_user
from utils.auth_validation import validate_registration
from werkzeug.security import check_password_hash


PASSWORD = "StudyPlanner2026!"


@pytest.fixture
def test_database(tmp_path, monkeypatch):
    monkeypatch.setattr(
        db,
        "DB_PATH",
        tmp_path / "test.db"
    )

    db.init_db()


@pytest.fixture
def client(test_database):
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

    return app.test_client()


def test_valid_registration():
    errors = validate_registration(
        "Anas",
        "anas@example.com",
        PASSWORD,
        PASSWORD
    )

    assert errors == {}


def test_empty_fields():
    errors = validate_registration("", "", "", "")

    assert "username" in errors
    assert "email" in errors
    assert "password" in errors
    assert "confirm_password" in errors


@pytest.mark.parametrize("email", [
    "invalid-email",
    "anas@gmail",
    "anas@@gmail.com",
    "anas@.com"
])
def test_invalid_email(email):
    errors = validate_registration(
        "Anas", email, PASSWORD, PASSWORD
    )

    assert "email" in errors


def test_short_password():
    errors = validate_registration(
        "Anas", "anas@example.com", "123", "123"
    )

    assert "password" in errors


def test_password_mismatch():
    errors = validate_registration(
        "Anas",
        "anas@example.com",
        PASSWORD,
        "DifferentPassword2026!"
    )

    assert "confirm_password" in errors


def test_create_user(test_database):
    user_id, errors = register_user(
        "Anas",
        "anas@example.com",
        PASSWORD,
        PASSWORD
    )

    assert user_id is not None
    assert errors == {}
    assert get_user_by_email("anas@example.com")


def test_password_is_hashed(test_database):
    register_user(
        "Anas",
        "anas@example.com",
        PASSWORD,
        PASSWORD
    )

    user = get_user_by_email("anas@example.com")

    assert user["password_hash"] != PASSWORD

    assert check_password_hash(
        user["password_hash"],
        PASSWORD
    )


def test_duplicate_email(test_database):
    register_user(
        "Anas",
        "anas@example.com",
        PASSWORD,
        PASSWORD
    )

    user_id, errors = register_user(
        "Another User",
        "ANAS@example.com",
        PASSWORD,
        PASSWORD
    )

    assert user_id is None
    assert "email" in errors


def test_invalid_user_not_saved(test_database):
    user_id, errors = register_user(
        "Anas",
        "anas@example.com",
        "123",
        "123"
    )

    assert user_id is None
    assert "password" in errors
    assert get_user_by_email("anas@example.com") is None


def test_registration_page(client):
    response = client.get("/register")

    assert response.status_code == 200
    assert b"Create Account" in response.data


def test_registration_post(client):
    client.get("/register")

    with client.session_transaction() as sess:
        token = sess["csrf_token"]

    response = client.post(
        "/register",
        data={
            "username": "Anas",
            "email": "anas@example.com",
            "password": PASSWORD,
            "confirm_password": PASSWORD,
            "csrf_token": token
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Account created successfully!" in response.data
    assert get_user_by_email("anas@example.com")


def test_missing_csrf_token(client):
    response = client.post("/register", data={})

    assert response.status_code == 400


def test_invalid_csrf_token(client):
    client.get("/register")

    response = client.post(
        "/register",
        data={"csrf_token": "invalid-token"}
    )

    assert response.status_code == 400


def test_invalid_registration_post(client):
    client.get("/register")

    with client.session_transaction() as sess:
        token = sess["csrf_token"]

    response = client.post(
        "/register",
        data={
            "username": "Anas",
            "email": "invalid-email",
            "password": "123",
            "confirm_password": "456",
            "csrf_token": token
        }
    )

    assert response.status_code == 200
    assert b"Enter a valid email address." in response.data
    assert b"Password must be at least 15 characters." in response.data
    assert b"Passwords do not match." in response.data
    assert get_user_by_email("invalid-email") is None
