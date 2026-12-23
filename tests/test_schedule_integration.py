
import pytest
from datetime import date, timedelta

from database.operations import (
    update_user_preferences,
    add_subject,
    add_lecture,
    add_exam,
    add_availability,
    add_study_session,
    get_study_sessions,
    complete_study_session,
    add_availability_exception,
    replace_weekly_availability,
)


@pytest.fixture
def client(authenticated_client):
    return authenticated_client


def test_schedule_integration(client, user_id):

    subject_id = add_subject(
        "Software Engineering",
        "CSCI313",
        user_id=user_id
    )

    lecture_id = add_lecture(
        subject_id,
        "Python Lecture",
        180,
        user_id=user_id
    )

    today = date.today()
    exam_date = today + timedelta(days=5)
    study_date = today + timedelta(days=1)

    add_exam(
        subject_id,
        "Final Exam",
        exam_date.isoformat(),
        user_id=user_id
    )

    add_availability(
        study_date.isoformat(),
        "09:00",
        "12:00",
        user_id=user_id
    )

    response = client.post("/schedule")

    assert response.status_code == 200

    sessions = get_study_sessions(user_id=user_id)

    assert len(sessions) == 3

    assert all(
        session["lecture_id"] == lecture_id
        for session in sessions
    )

    assert all(
        today.isoformat()
        <= session["study_date"]
        < exam_date.isoformat()
        for session in sessions
    )

    sessions.sort(
        key=lambda session: (
            session["study_date"],
            session["start_time"]
        )
    )

    for i in range(len(sessions) - 1):
        if sessions[i]["study_date"] == sessions[i + 1]["study_date"]:
            assert sessions[i]["end_time"] <= sessions[i + 1]["start_time"]


def test_schedule_with_invalid_stored_exam_date(client, user_id):

    subject_id = add_subject(
        "Software Engineering",
        "CSCI313",
        user_id=user_id
    )

    lecture_id = add_lecture(
        subject_id,
        "Python Lecture",
        60,
        user_id=user_id
    )

    exam_date = date.today() + timedelta(days=5)
    study_date = date.today() + timedelta(days=1)

    add_exam(
        subject_id,
        "Valid Exam",
        exam_date.isoformat(),
        user_id=user_id
    )

    add_exam(
        subject_id,
        "Invalid Exam",
        "2099-02-30",
        user_id=user_id
    )

    add_availability(
        study_date.isoformat(),
        "09:00",
        "12:00",
        user_id=user_id
    )

    response = client.post("/schedule")

    assert response.status_code == 200

    sessions = get_study_sessions(user_id=user_id)

    assert len(sessions) == 1
    assert sessions[0]["lecture_id"] == lecture_id
    assert sessions[0]["study_date"] == study_date.isoformat()


def test_weekly_calendar_shows_only_selected_week(client, user_id):

    subject_id = add_subject(
        "Software Engineering",
        "CSCI313",
        user_id=user_id
    )

    lecture_id = add_lecture(
        subject_id,
        "Current Week Lecture",
        60,
        user_id=user_id
    )

    next_lecture_id = add_lecture(
        subject_id,
        "Next Week Lecture",
        60,
        user_id=user_id
    )

    today = date.today()
    monday = today - timedelta(days=today.weekday())
    next_monday = monday + timedelta(days=7)

    add_study_session(
        lecture_id,
        monday.isoformat(),
        "09:00",
        "10:00",
        user_id=user_id
    )

    add_study_session(
        next_lecture_id,
        next_monday.isoformat(),
        "11:00",
        "12:00",
        user_id=user_id
    )

    response = client.get(
        f"/schedule?week_start={monday.isoformat()}"
    )

    assert response.status_code == 200
    assert b"Current Week Lecture" in response.data
    assert b"Next Week Lecture" not in response.data


def test_weekly_calendar_shows_session_status_and_navigation(
    client, user_id
):

    subject_id = add_subject(
        "Software Engineering",
        "CSCI313",
        user_id=user_id
    )

    lecture_id = add_lecture(
        subject_id,
        "Python Lecture",
        120,
        user_id=user_id
    )

    today = date.today()
    monday = today - timedelta(days=today.weekday())

    add_study_session(
        lecture_id,
        monday.isoformat(),
        "09:00",
        "10:00",
        user_id=user_id
    )

    add_study_session(
        lecture_id,
        (monday + timedelta(days=1)).isoformat(),
        "11:00",
        "12:00",
        user_id=user_id
    )

    sessions = get_study_sessions(user_id=user_id)

    complete_study_session(
        sessions[0]["id"],
        user_id=user_id
    )

    response = client.get(
        f"/schedule?week_start={monday.isoformat()}"
    )

    assert response.status_code == 200
    assert b"Completed" in response.data
    assert b"Incomplete" in response.data

    assert (
        f"week_start={(monday - timedelta(days=7)).isoformat()}".encode()
        in response.data
    )

    assert (
        f"week_start={(monday + timedelta(days=7)).isoformat()}".encode()
        in response.data
    )


def test_completed_session_is_preserved_when_generating_schedule(
    client, user_id
):

    subject_id = add_subject(
        "Completed Session Test",
        "CST",
        user_id=user_id
    )

    lecture_id = add_lecture(
        subject_id,
        "Python Basics",
        120,
        user_id=user_id
    )

    exam_date = (date.today() + timedelta(days=5)).isoformat()
    study_date = (date.today() + timedelta(days=1)).isoformat()

    add_exam(
        subject_id,
        "Final Exam",
        exam_date,
        user_id=user_id
    )

    add_availability(
        study_date,
        "09:00",
        "12:00",
        user_id=user_id
    )

    session_id = add_study_session(
        lecture_id,
        study_date,
        "09:00",
        "10:00",
        user_id=user_id
    )

    complete_study_session(
        session_id,
        user_id=user_id
    )

    response = client.post("/schedule")

    assert response.status_code == 200

    sessions = get_study_sessions(user_id=user_id)

    completed_session = next(
        session for session in sessions
        if session["id"] == session_id
    )

    assert completed_session["is_completed"] == 1
    assert completed_session["start_time"] == "09:00"
    assert completed_session["end_time"] == "10:00"


def test_empty_calendar_week(client):

    today = date.today()
    monday = today - timedelta(days=today.weekday())

    response = client.get(
        f"/schedule?week_start={monday.isoformat()}"
    )

    assert response.status_code == 200
    assert response.data.count(b"No sessions") == 7
    assert b"Weekly Calendar" in response.data


def test_calendar_displays_session_date_and_time(client, user_id):

    subject_id = add_subject(
        "Software Engineering",
        "CSCI313",
        user_id=user_id
    )

    lecture_id = add_lecture(
        subject_id,
        "Python Lecture",
        60,
        user_id=user_id
    )

    today = date.today()
    monday = today - timedelta(days=today.weekday())
    session_date = monday.isoformat()

    add_study_session(
        lecture_id,
        session_date,
        "09:00",
        "10:00",
        user_id=user_id
    )

    response = client.get(
        f"/schedule?week_start={session_date}"
    )

    assert response.status_code == 200
    assert b"Python Lecture" in response.data
    assert b"09:00" in response.data
    assert b"10:00" in response.data
    assert b"Incomplete" in response.data


def test_schedule_uses_saved_user_preferences(client, user_id):
    subject_id = add_subject(
        "Software Engineering",
        "CSCI313",
        user_id=user_id
    )

    lecture_id = add_lecture(
        subject_id,
        "Python Lecture",
        90,
        user_id=user_id
    )

    exam_date = date.today() + timedelta(days=5)
    study_date = date.today() + timedelta(days=1)

    add_exam(
        subject_id,
        "Final Exam",
        exam_date.isoformat(),
        user_id=user_id
    )

    add_availability(
        study_date.isoformat(),
        "09:00",
        "12:00",
        user_id=user_id
    )

    update_user_preferences(
        session_duration=45,
        break_duration=10,
        user_id=user_id
    )

    response = client.post("/schedule")

    assert response.status_code == 200

    sessions = get_study_sessions(user_id=user_id)

    sessions = sorted(
        [
            session for session in sessions
            if session["lecture_id"] == lecture_id
        ],
        key=lambda session: session["start_time"]
    )

    assert len(sessions) == 2

    assert sessions[0]["start_time"] == "09:00"
    assert sessions[0]["end_time"] == "09:45"

    assert sessions[1]["start_time"] == "09:55"
    assert sessions[1]["end_time"] == "10:40"


def test_repeated_rescheduling_does_not_create_duplicates(
    client, user_id
):
    subject_id = add_subject(
        "Software Engineering",
        "CSCI313",
        user_id=user_id
    )

    lecture_id = add_lecture(
        subject_id,
        "Python Lecture",
        120,
        user_id=user_id
    )

    today = date.today()
    exam_date = today + timedelta(days=5)
    study_date = today + timedelta(days=1)

    add_exam(
        subject_id,
        "Final Exam",
        exam_date.isoformat(),
        user_id=user_id
    )

    add_availability(
        study_date.isoformat(),
        "09:00",
        "12:00",
        user_id=user_id
    )

    first_response = client.post("/schedule")
    assert first_response.status_code == 200

    first_sessions = get_study_sessions(user_id=user_id)

    assert len(first_sessions) > 0

    second_response = client.post("/schedule")
    assert second_response.status_code == 200

    second_sessions = get_study_sessions(user_id=user_id)

    assert len(second_sessions) == len(first_sessions)

    session_times = [
        (
            session["lecture_id"],
            session["study_date"],
            session["start_time"],
            session["end_time"]
        )
        for session in second_sessions
    ]

    assert len(session_times) == len(set(session_times))

    assert all(
        session["lecture_id"] == lecture_id
        for session in second_sessions
    )


def test_rescheduling_preserves_completed_sessions(
    client, user_id
):
    subject_id = add_subject(
        "Software Engineering",
        "CSCI313",
        user_id=user_id
    )

    lecture_id = add_lecture(
        subject_id,
        "Python Lecture",
        120,
        user_id=user_id
    )

    today = date.today()
    exam_date = today + timedelta(days=5)
    study_date = today + timedelta(days=1)

    add_exam(
        subject_id,
        "Final Exam",
        exam_date.isoformat(),
        user_id=user_id
    )

    add_availability(
        study_date.isoformat(),
        "09:00",
        "12:00",
        user_id=user_id
    )

    first_response = client.post("/schedule")
    assert first_response.status_code == 200

    first_sessions = get_study_sessions(user_id=user_id)

    assert len(first_sessions) > 0

    completed_id = first_sessions[0]["id"]

    complete_study_session(
        completed_id,
        user_id=user_id
    )

    second_response = client.post("/schedule")
    assert second_response.status_code == 200

    final_sessions = get_study_sessions(user_id=user_id)

    completed_session = next(
        (
            session for session in final_sessions
            if session["id"] == completed_id
        ),
        None
    )

    assert completed_session is not None
    assert completed_session["is_completed"] == 1

    assert len(final_sessions) == len(first_sessions)

    session_times = [
        (
            session["lecture_id"],
            session["study_date"],
            session["start_time"],
            session["end_time"]
        )
        for session in final_sessions
    ]

    assert len(session_times) == len(set(session_times))


def test_unavailable_exception_blocks_all_availability(client, user_id):

    subject_id = add_subject(
        "Software Engineering",
        "CSCI313",
        user_id=user_id
    )

    add_lecture(
        subject_id,
        "Python Lecture",
        60,
        user_id=user_id
    )

    today = date.today()
    study_date = today + timedelta(days=1)
    exam_date = today + timedelta(days=3)

    add_exam(
        subject_id,
        "Final Exam",
        exam_date.isoformat(),
        user_id=user_id
    )

    add_availability(
        study_date.isoformat(),
        "09:00",
        "13:00",
        user_id=user_id
    )

    replace_weekly_availability(
        [{
            "day": study_date.strftime("%A"),
            "start_time": "09:00",
            "end_time": "13:00"
        }],
        user_id=user_id
    )

    add_availability_exception(
        study_date.isoformat(),
        "unavailable",
        user_id=user_id
    )

    response = client.post("/schedule")

    assert response.status_code == 200

    sessions = get_study_sessions(user_id=user_id)

    assert all(
        session["study_date"] != study_date.isoformat()
        for session in sessions
    )


def test_override_exception_replaces_all_normal_availability(client, user_id):

    subject_id = add_subject(
        "Software Engineering",
        "CSCI313",
        user_id=user_id
    )

    add_lecture(
        subject_id,
        "Python Lecture",
        60,
        user_id=user_id
    )

    today = date.today()
    study_date = today + timedelta(days=1)
    exam_date = today + timedelta(days=3)

    add_exam(
        subject_id,
        "Final Exam",
        exam_date.isoformat(),
        user_id=user_id
    )

    add_availability(
        study_date.isoformat(),
        "09:00",
        "10:00",
        user_id=user_id
    )

    replace_weekly_availability(
        [{
            "day": study_date.strftime("%A"),
            "start_time": "09:00",
            "end_time": "10:00"
        }],
        user_id=user_id
    )

    add_availability_exception(
        study_date.isoformat(),
        "override",
        "13:00",
        "14:00",
        user_id=user_id
    )

    response = client.post("/schedule")

    assert response.status_code == 200

    sessions = get_study_sessions(user_id=user_id)

    sessions_on_exception_date = [
        session
        for session in sessions
        if session["study_date"] == study_date.isoformat()
    ]

    assert len(sessions_on_exception_date) == 1

    assert sessions_on_exception_date[0]["start_time"] == "13:00"
    assert sessions_on_exception_date[0]["end_time"] == "14:00"
