
import uuid
import os
from urllib.parse import urlparse

import pytest

from database import db
from database.operations import (
    add_user,
    get_user_preferences,
    update_user_preferences,
)


@pytest.fixture
def postgres_connection(monkeypatch):
    database_url = os.environ.get("TEST_DATABASE_URL")

    if not database_url:
        pytest.skip("TEST_DATABASE_URL is not configured.")

    parsed_url = urlparse(database_url)
    database_name = parsed_url.path.lstrip("/")

    if "test" not in database_name.lower():
        pytest.fail(
            "TEST_DATABASE_URL must point to a dedicated test database "
            "whose name contains 'test'."
        )

    production_url = os.environ.get("DATABASE_URL")

    if production_url and database_url == production_url:
        pytest.fail(
            "Refusing to run tests against the production database."
        )

    monkeypatch.setenv("DATABASE_URL", database_url)

    db.init_postgres_db()

    yield


def test_postgres_connection(postgres_connection):
    with db.get_connection() as conn:
        result = conn.execute("SELECT 1 AS value").fetchone()

    assert result["value"] == 1


def test_postgres_schema_tables(postgres_connection):
    with db.get_connection() as conn:
        rows = conn.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = current_schema()
              AND table_type = 'BASE TABLE'
        """).fetchall()

    table_names = {row["table_name"] for row in rows}

    expected_tables = {
        "users",
        "user_preferences",
        "subjects",
        "lectures",
        "exams",
        "availability",
        "study_sessions",
        "weekly_availability",
    }

    assert expected_tables.issubset(table_names)


def test_postgres_add_user_creates_default_preferences(
    postgres_connection
):
    user_id = add_user(
        "Preferences Test User",
        f"preferences-{uuid.uuid4()}@example.com",
        "test-hash"
    )

    preferences = get_user_preferences(user_id=user_id)

    assert preferences["session_duration"] == 60
    assert preferences["break_duration"] == 10


def test_postgres_update_user_preferences(postgres_connection):
    user_id = add_user(
        "Update Preferences User",
        f"update-preferences-{uuid.uuid4()}@example.com",
        "test-hash"
    )

    update_user_preferences(
        session_duration=45,
        break_duration=15,
        user_id=user_id
    )

    preferences = get_user_preferences(user_id=user_id)

    assert preferences["session_duration"] == 45
    assert preferences["break_duration"] == 15


def test_postgres_insert_and_read(postgres_connection):
    with db.get_connection() as conn:
        conn.execute("""
            INSERT INTO users (username, email, password_hash)
            VALUES (%s, %s, %s)
        """, ("Test User", "postgres-test@example.com", "test-hash"))

        user = conn.execute("""
            SELECT username, email
            FROM users
            WHERE email = %s
        """, ("postgres-test@example.com",)).fetchone()

        assert user["username"] == "Test User"
        assert user["email"] == "postgres-test@example.com"

        conn.rollback()


def test_postgres_foreign_key_constraint(postgres_connection):
    with db.get_connection() as conn:
        with pytest.raises(Exception):
            conn.execute("""
                INSERT INTO subjects (user_id, name, code)
                VALUES (%s, %s, %s)
            """, (999999999, "Invalid Subject", "INVALID"))

        conn.rollback()
