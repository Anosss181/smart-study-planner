
from datetime import date, timedelta

import pytest

from database.operations import (
    add_subject,
    add_lecture,
    add_exam,
    add_availability,
    get_subjects,
    get_lectures,
    get_exams,
    get_weekly_availability,
    get_study_sessions,
    add_availability_exception,
    get_availability_exceptions
)

from services.auth_service import register_user


@pytest.fixture
def users(authenticated_client, user_id):

    app = authenticated_client.application

    password = "StudyPlanner2026!"

    other_id, errors = register_user(
        "Other User",
        "other@example.com",
        password,
        password
    )

    assert other_id is not None
    assert not errors

    other_client = app.test_client()

    assert other_client.get("/login").status_code == 200

    with other_client.session_transaction() as session:
        token = session["csrf_token"]

    response = other_client.post("/login", data={
        "email": "other@example.com",
        "password": password,
        "csrf_token": token
    })

    assert response.status_code == 302

    with other_client.session_transaction() as session:
        assert session["user_id"] == other_id
        token = session["csrf_token"]

    other_client.environ_base[
        "HTTP_X_CSRF_TOKEN"
    ] = token

    return (
        authenticated_client,
        other_client,
        user_id,
        other_id
    )


def test_courses_are_isolated(users):

    client_a, client_b, user_a, user_b = users

    add_subject(
        "Private Course A",
        "A101",
        user_id=user_a
    )

    add_subject(
        "Private Course B",
        "B101",
        user_id=user_b
    )

    response_a = client_a.get("/courses")
    response_b = client_b.get("/courses")

    assert response_a.status_code == 200
    assert response_b.status_code == 200

    assert b"Private Course A" in response_a.data
    assert b"Private Course B" not in response_a.data

    assert b"Private Course B" in response_b.data
    assert b"Private Course A" not in response_b.data


def test_cross_user_course_modification_blocked(users):

    client_a, client_b, user_a, user_b = users

    subject_b = add_subject(
        "Private Course B",
        "B101",
        user_id=user_b
    )

    response = client_a.post(
        f"/courses/edit/{subject_b}",
        data={
            "name": "Unauthorized Change",
            "code": "INVALID"
        }
    )

    assert response.status_code == 404

    response = client_a.post(
        f"/courses/delete/{subject_b}"
    )

    assert response.status_code == 404

    subjects = get_subjects(user_id=user_b)

    assert len(subjects) == 1
    assert subjects[0]["name"] == "Private Course B"
    assert subjects[0]["code"] == "B101"


def test_cross_user_lecture_creation_blocked(users):

    client_a, client_b, user_a, user_b = users

    subject_b = add_subject(
        "Private Course B",
        "B101",
        user_id=user_b
    )

    response = client_a.post("/lectures/add", data={
        "subject_id": str(subject_b),
        "title": "Unauthorized Lecture",
        "duration": "60"
    })

    assert response.status_code == 400

    assert get_lectures(user_id=user_a) == []
    assert get_lectures(user_id=user_b) == []


def test_cross_user_exam_creation_blocked(users):

    client_a, client_b, user_a, user_b = users

    subject_b = add_subject(
        "Private Course B",
        "B101",
        user_id=user_b
    )

    exam_date = (
        date.today() + timedelta(days=7)
    ).isoformat()

    response = client_a.post("/exams/add", data={
        "subject_id": str(subject_b),
        "title": "Unauthorized Exam",
        "exam_date": exam_date
    })

    assert response.status_code == 400

    assert get_exams(user_id=user_a) == []
    assert get_exams(user_id=user_b) == []


def test_weekly_availability_is_isolated(users):

    client_a, client_b, user_a, user_b = users

    response_a = client_a.post(
        "/weekly-availability/add",
        data={
            "day": "Monday",
            "start_time": "09:00",
            "end_time": "12:00"
        }
    )

    response_b = client_b.post(
        "/weekly-availability/add",
        data={
            "day": "Tuesday",
            "start_time": "15:00",
            "end_time": "18:00"
        }
    )

    assert response_a.status_code == 200
    assert response_b.status_code == 200

    availability_a = get_weekly_availability(
        user_id=user_a
    )

    availability_b = get_weekly_availability(
        user_id=user_b
    )

    assert len(availability_a) == 1
    assert len(availability_b) == 1

    assert availability_a[0]["day"] == "Monday"
    assert availability_a[0]["start_time"] == "09:00"

    assert availability_b[0]["day"] == "Tuesday"
    assert availability_b[0]["start_time"] == "15:00"



def test_availability_exceptions_are_isolated(users):

    client_a, client_b, user_a, user_b = users

    exception_date = "2026-12-25"

    response_a = client_a.post(
        "/availability-exceptions/add",
        data={
            "exception_date": exception_date,
            "exception_type": "unavailable"
        }
    )

    response_b = client_b.post(
        "/availability-exceptions/add",
        data={
            "exception_date": exception_date,
            "exception_type": "override",
            "start_time": "09:00",
            "end_time": "12:00"
        }
    )

    assert response_a.status_code == 200
    assert response_b.status_code == 200

    exceptions_a = get_availability_exceptions(
        user_id=user_a
    )

    exceptions_b = get_availability_exceptions(
        user_id=user_b
    )

    assert len(exceptions_a) == 1
    assert len(exceptions_b) == 1

    assert exceptions_a[0]["exception_date"] == exception_date
    assert exceptions_a[0]["exception_type"] == "unavailable"

    assert exceptions_b[0]["exception_date"] == exception_date
    assert exceptions_b[0]["exception_type"] == "override"
    assert exceptions_b[0]["start_time"] == "09:00"
    assert exceptions_b[0]["end_time"] == "12:00"


@pytest.fixture
def generated_schedules(users):

    client_a, client_b, user_a, user_b = users

    subject_a = add_subject(
        "Course A", "A101", user_id=user_a
    )

    subject_b = add_subject(
        "Course B", "B101", user_id=user_b
    )

    lecture_a = add_lecture(
        subject_a,
        "Private Lecture A",
        60,
        user_id=user_a
    )

    lecture_b = add_lecture(
        subject_b,
        "Private Lecture B",
        60,
        user_id=user_b
    )

    study_date = (
        date.today() + timedelta(days=1)
    ).isoformat()

    exam_date = (
        date.today() + timedelta(days=7)
    ).isoformat()

    add_exam(
        subject_a, "Exam A",
        exam_date, user_id=user_a
    )

    add_exam(
        subject_b, "Exam B",
        exam_date, user_id=user_b
    )

    add_availability(
        study_date,
        "09:00", "12:00",
        user_id=user_a
    )

    add_availability(
        study_date,
        "15:00", "18:00",
        user_id=user_b
    )

    assert client_a.post(
        "/schedule"
    ).status_code == 200

    assert get_study_sessions(user_id=user_b) == []

    assert client_b.post(
        "/schedule"
    ).status_code == 200

    sessions_a = get_study_sessions(user_id=user_a)
    sessions_b = get_study_sessions(user_id=user_b)

    assert sessions_a
    assert sessions_b

    return {
        "users": users,
        "lecture_a": lecture_a,
        "lecture_b": lecture_b,
        "sessions_a": sessions_a,
        "sessions_b": sessions_b,
        "study_date": study_date
    }


def test_scheduler_isolation(generated_schedules):

    data = generated_schedules

    assert all(
        item["lecture_id"] == data["lecture_a"]
        and "09:00" <= item["start_time"]
        < item["end_time"] <= "12:00"
        for item in data["sessions_a"]
    )

    assert all(
        item["lecture_id"] == data["lecture_b"]
        and "15:00" <= item["start_time"]
        < item["end_time"] <= "18:00"
        for item in data["sessions_b"]
    )


def test_calendar_isolation(generated_schedules):

    data = generated_schedules

    client_a, client_b, _, _ = data["users"]

    url = f"/schedule?week_start={data['study_date']}"

    response_a = client_a.get(url)
    response_b = client_b.get(url)

    assert response_a.status_code == 200
    assert response_b.status_code == 200

    assert b"Private Lecture A" in response_a.data
    assert b"Private Lecture B" not in response_a.data

    assert b"Private Lecture B" in response_b.data
    assert b"Private Lecture A" not in response_b.data


def test_cross_user_session_completion_blocked(
    generated_schedules
):

    data = generated_schedules

    client_a, client_b, user_a, user_b = data["users"]

    session_b = data["sessions_b"][0]["id"]

    response = client_a.post(
        f"/complete-session/{session_b}"
    )

    assert response.status_code == 404

    assert all(
        item["is_completed"] == 0
        for item in get_study_sessions(user_id=user_b)
    )


def test_missing_csrf_token_blocked(users):

    client_a, _, user_a, _ = users

    client_a.environ_base.pop(
        "HTTP_X_CSRF_TOKEN", None
    )

    response = client_a.post("/courses/add", data={
        "name": "Unauthorized Course",
        "code": "INVALID"
    })

    assert response.status_code == 400

    assert get_subjects(user_id=user_a) == []


def test_cross_user_csrf_token_blocked(users):

    client_a, client_b, user_a, user_b = users

    with client_b.session_transaction() as session:
        other_token = session["csrf_token"]

    response = client_a.post(
        "/courses/add",
        headers={"X-CSRF-Token": other_token},
        data={
            "name": "Unauthorized Course",
            "code": "INVALID"
        }
    )

    assert response.status_code == 400

    assert get_subjects(user_id=user_a) == []
    assert get_subjects(user_id=user_b) == []



def test_logout_does_not_affect_other_users(users):

    client_a, client_b, _, _ = users

    with client_a.session_transaction() as session:
        token = session["csrf_token"]

    response = client_a.post("/logout", data={
        "csrf_token": token
    })

    assert response.status_code == 302

    with client_a.session_transaction() as session:
        assert "user_id" not in session

    assert client_a.get("/dashboard").status_code == 302
    assert client_b.get("/dashboard").status_code == 200

