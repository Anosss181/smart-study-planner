from services.auth_service import register_user
from database.operations import get_user_preferences


def test_settings_page_loads(authenticated_client):
    response = authenticated_client.get("/settings")

    assert response.status_code == 200
    assert b"Study Preferences" in response.data
    assert b"60" in response.data
    assert b"10" in response.data


def test_update_settings(authenticated_client):
    response = authenticated_client.post(
        "/settings",
        data={
            "session_duration": "90",
            "break_duration": "15"
        }
    )

    assert response.status_code == 302

    response = authenticated_client.get("/settings")

    assert response.status_code == 200
    assert b'value="90"' in response.data
    assert b'value="15"' in response.data


def test_invalid_session_duration(authenticated_client):
    response = authenticated_client.post(
        "/settings",
        data={
            "session_duration": "10",
            "break_duration": "15"
        }
    )

    assert response.status_code == 400
    assert b"Please enter valid session and break durations." in response.data


def test_invalid_break_duration(authenticated_client):
    response = authenticated_client.post(
        "/settings",
        data={
            "session_duration": "60",
            "break_duration": "70"
        }
    )

    assert response.status_code == 400
    assert b"Please enter valid session and break durations." in response.data


def test_settings_requires_authentication(authenticated_client):
    with authenticated_client.session_transaction() as session:
        session.clear()

    response = authenticated_client.get("/settings")

    assert response.status_code == 302
    assert "/login" in response.location
def test_user_preferences_are_independent(authenticated_client):
    app = authenticated_client.application

    first_user = app.config["TEST_USER_ID"]

    second_user, errors = register_user(
        "Second User",
        "second@example.com",
        "StudyPlanner2026!",
        "StudyPlanner2026!"
    )

    assert second_user is not None
    assert errors == {}

    authenticated_client.post(
        "/settings",
        data={
            "session_duration": "90",
            "break_duration": "15"
        }
    )

    first_preferences = get_user_preferences(
        user_id=first_user
    )

    second_preferences = get_user_preferences(
        user_id=second_user
    )

    assert first_preferences["session_duration"] == 90
    assert first_preferences["break_duration"] == 15

    assert second_preferences["session_duration"] == 60
    assert second_preferences["break_duration"] == 10
