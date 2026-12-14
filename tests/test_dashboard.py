
import pytest

from database.operations import (
    add_subject,
    add_lecture,
    add_study_session,
    complete_study_session,
    get_study_hours,
    get_session_statistics,
    get_course_progress
)


@pytest.fixture
def client(authenticated_client):
    return authenticated_client


def create_test_sessions(user_id):

    subject_id = add_subject(
        "Software Engineering",
        "SE101",
        user_id=user_id
    )

    lecture_id = add_lecture(
        subject_id,
        "Introduction",
        60,
        user_id=user_id
    )

    first_session = add_study_session(
        lecture_id,
        "2026-12-10",
        "10:00",
        "11:00",
        user_id=user_id
    )

    second_session = add_study_session(
        lecture_id,
        "2026-12-11",
        "12:00",
        "14:00",
        user_id=user_id
    )

    return first_session, second_session


def test_dashboard_loads(client):

    response = client.get("/dashboard")

    assert response.status_code == 200
    assert b"Total Study Hours" in response.data
    assert b"Progress by Course" in response.data


def test_study_hours_calculation(client, user_id):

    first_session, second_session = create_test_sessions(
        user_id
    )

    complete_study_session(
        first_session,
        user_id=user_id
    )

    result = get_study_hours(user_id=user_id)

    assert result["total_hours"] == 3.0
    assert result["completed_hours"] == 1.0
    assert result["remaining_hours"] == 2.0


def test_session_statistics(client, user_id):

    first_session, second_session = create_test_sessions(
        user_id
    )

    complete_study_session(
        first_session,
        user_id=user_id
    )

    result = get_session_statistics(user_id=user_id)

    assert result["total_sessions"] == 2
    assert result["completed_sessions"] == 1
    assert result["incomplete_sessions"] == 1


def test_course_progress(client, user_id):

    first_session, second_session = create_test_sessions(
        user_id
    )

    complete_study_session(
        first_session,
        user_id=user_id
    )

    result = get_course_progress(user_id=user_id)

    assert len(result) == 1

    assert result[0]["subject_name"] == (
        "Software Engineering"
    )

    assert result[0]["total_sessions"] == 2
    assert result[0]["completed_sessions"] == 1
    assert result[0]["progress_percentage"] == 50.0


def test_empty_dashboard_analytics(client, user_id):

    response = client.get("/dashboard")

    assert response.status_code == 200

    hours = get_study_hours(user_id=user_id)
    stats = get_session_statistics(user_id=user_id)
    courses = get_course_progress(user_id=user_id)

    assert hours["total_hours"] == 0
    assert hours["completed_hours"] == 0
    assert hours["remaining_hours"] == 0

    assert stats["total_sessions"] == 0
    assert stats["completed_sessions"] == 0
    assert stats["incomplete_sessions"] == 0

    assert courses == []


def test_complete_session_updates_analytics(
    client, user_id
):

    first_session, second_session = create_test_sessions(
        user_id
    )

    response = client.post(
        f"/complete-session/{first_session}"
    )

    assert response.status_code == 200
    assert response.json["success"] is True

    stats = get_session_statistics(user_id=user_id)

    assert stats["completed_sessions"] == 1
    assert stats["incomplete_sessions"] == 1


def test_duplicate_session_completion_requests(
    client, user_id
):

    first_session, second_session = create_test_sessions(
        user_id
    )

    first_response = client.post(
        f"/complete-session/{first_session}"
    )

    second_response = client.post(
        f"/complete-session/{first_session}"
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    assert first_response.json["success"] is True
    assert second_response.json["success"] is True

    stats = get_session_statistics(user_id=user_id)

    assert stats["completed_sessions"] == 1
    assert stats["incomplete_sessions"] == 1
