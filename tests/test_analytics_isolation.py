import pytest

import database.db as db

from database.operations import (
    add_user,
    add_subject,
    add_lecture,
    add_study_session,
    complete_study_session,
    get_study_hours,
    get_session_statistics,
    get_course_progress,
)


@pytest.fixture
def analytics_data(tmp_path, monkeypatch):
    monkeypatch.setattr(
        db, "DB_PATH", tmp_path / "analytics.db"
    )

    db.init_db()

    owner = add_user(
        "Student A", "a@example.com", "test_hash"
    )

    other = add_user(
        "Student B", "b@example.com", "test_hash"
    )

    empty = add_user(
        "Student C", "c@example.com", "test_hash"
    )

    subject = add_subject(
        "Shared Course", "CSCI313", user_id=owner
    )

    other_subject = add_subject(
        "Shared Course", "CSCI313", user_id=other
    )

    empty_subject = add_subject(
        "Empty Course", "EMPTY", user_id=owner
    )

    lecture = add_lecture(
        subject, "Lecture One", 90, user_id=owner
    )

    other_lecture = add_lecture(
        other_subject, "Private Lecture", 120,
        user_id=other
    )

    first = add_study_session(
        lecture, "2099-06-15", "09:00", "10:00",
        user_id=owner
    )

    add_study_session(
        lecture, "2099-06-15", "10:00", "10:30",
        user_id=owner
    )

    private_session = add_study_session(
        other_lecture, "2099-06-15", "09:00", "11:00",
        user_id=other
    )

    complete_study_session(first, user_id=owner)

    complete_study_session(
        private_session, user_id=other
    )

    return {
        "owner": owner,
        "other": other,
        "empty": empty,
        "subject": subject,
        "other_subject": other_subject,
        "empty_subject": empty_subject,
    }


def test_study_hours_isolation(analytics_data):
    data = analytics_data

    assert get_study_hours(user_id=data["owner"]) == {
        "total_hours": 1.5,
        "completed_hours": 1.0,
        "remaining_hours": 0.5,
    }

    assert get_study_hours(user_id=data["other"]) == {
        "total_hours": 2.0,
        "completed_hours": 2.0,
        "remaining_hours": 0.0,
    }


def test_session_statistics_isolation(analytics_data):
    data = analytics_data

    assert get_session_statistics(
        user_id=data["owner"]
    ) == {
        "total_sessions": 2,
        "completed_sessions": 1,
        "incomplete_sessions": 1,
    }

    assert get_session_statistics(
        user_id=data["other"]
    ) == {
        "total_sessions": 1,
        "completed_sessions": 1,
        "incomplete_sessions": 0,
    }


def test_course_progress_isolation(analytics_data):
    data = analytics_data

    owner_courses = {
        item["subject_id"]: item
        for item in get_course_progress(
            user_id=data["owner"]
        )
    }

    assert set(owner_courses) == {
        data["subject"], data["empty_subject"]
    }

    course = owner_courses[data["subject"]]

    assert course["total_sessions"] == 2
    assert course["completed_sessions"] == 1
    assert course["progress_percentage"] == 50

    empty = owner_courses[data["empty_subject"]]

    assert empty["total_sessions"] == 0
    assert empty["completed_sessions"] == 0
    assert empty["progress_percentage"] == 0

    other_courses = get_course_progress(
        user_id=data["other"]
    )

    assert len(other_courses) == 1

    assert other_courses[0]["subject_id"] == (
        data["other_subject"]
    )

    assert other_courses[0]["progress_percentage"] == 100


def test_empty_user_analytics(analytics_data):
    user_id = analytics_data["empty"]

    assert get_study_hours(user_id=user_id) == {
        "total_hours": 0,
        "completed_hours": 0,
        "remaining_hours": 0,
    }

    assert get_session_statistics(user_id=user_id) == {
        "total_sessions": 0,
        "completed_sessions": 0,
        "incomplete_sessions": 0,
    }

    assert get_course_progress(user_id=user_id) == []


@pytest.mark.parametrize(
    "function",
    [
        get_study_hours,
        get_session_statistics,
        get_course_progress,
    ]
)
def test_analytics_requires_valid_user_id(
    analytics_data, function
):
    with pytest.raises(TypeError):
        function()

    for invalid in (0, -1, None, True, "1", 2**63):
        with pytest.raises(ValueError):
            function(user_id=invalid)
