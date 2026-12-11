
import pytest
from database.operations import complete_study_session
from datetime import date, timedelta
from flask import Flask

import database.db as db

from database.operations import (
    add_subject,
    add_lecture,
    add_exam,
    add_availability,
    add_study_session,
    get_study_sessions,
    complete_study_session
)

from routes.schedule import schedule_bp


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        db, "DB_PATH", tmp_path / "test_schedule.db"
    )

    db.init_db()

    app = Flask(
        __name__,
        template_folder="../templates"
    )
    app.config["TESTING"] = True
    app.register_blueprint(schedule_bp)

    with app.test_client() as client:
        yield client


def test_schedule_integration(client):
    subject_id = add_subject(
        "Software Engineering", "CSCI313"
    )

    lecture_id = add_lecture(
        subject_id, "Python Lecture", 180
    )

    today = date.today()

    exam_date = today + timedelta(days=5)
    study_date = today + timedelta(days=1)

    add_exam(
        subject_id,
        "Final Exam",
        exam_date.isoformat()
    )

    add_availability(
        study_date.isoformat(),
        "09:00",
        "12:00"
    )

    response = client.post("/schedule")

    assert response.status_code == 200

    sessions = get_study_sessions()

    # Check that sessions were generated and saved
    assert len(sessions) == 3

    # Check that all sessions belong to the lecture
    assert all(
        session["lecture_id"] == lecture_id
        for session in sessions
    )

    # Check that no session is on or after the exam
    assert all(
        session["study_date"] >= today.isoformat()
        for session in sessions
    )

    # Check that sessions do not overlap
    sessions.sort(
        key=lambda session: (
            session["study_date"],
            session["start_time"]
        )
    )

    for i in range(len(sessions) - 1):
        if sessions[i]["study_date"] == sessions[i + 1]["study_date"]:
            assert sessions[i]["end_time"] <= (
                sessions[i + 1]["start_time"]
            )



def test_schedule_with_invalid_stored_exam_date(client):
    subject_id = add_subject(
        "Software Engineering", "CSCI313"
    )

    lecture_id = add_lecture(
        subject_id, "Python Lecture", 60
    )

    today = date.today()
    exam_date = today + timedelta(days=5)
    study_date = today + timedelta(days=1)

    add_exam(
        subject_id,
        "Valid Exam",
        exam_date.isoformat()
    )

    add_exam(
        subject_id,
        "Invalid Exam",
        "2099-02-30"
    )

    add_availability(
        study_date.isoformat(),
        "09:00",
        "12:00"
    )

    response = client.post("/schedule")

    assert response.status_code == 200

    sessions = get_study_sessions()

    assert len(sessions) == 1
    assert sessions[0]["lecture_id"] == lecture_id
    assert sessions[0]["study_date"] == study_date.isoformat()


def test_weekly_calendar_shows_only_selected_week(client):
    subject_id = add_subject(
        "Software Engineering", "CSCI313"
    )

    lecture_id = add_lecture(
        subject_id, "Current Week Lecture", 60
    )

    next_lecture_id = add_lecture(
        subject_id, "Next Week Lecture", 60
    )

    today = date.today()
    monday = today - timedelta(days=today.weekday())
    next_monday = monday + timedelta(days=7)

    add_study_session(
        lecture_id,
        monday.isoformat(),
        "09:00",
        "10:00"
    )

    add_study_session(
        next_lecture_id,
        next_monday.isoformat(),
        "11:00",
        "12:00"
    )

    response = client.get(
        f"/schedule?week_start={monday.isoformat()}"
    )

    assert response.status_code == 200
    assert b"Current Week Lecture" in response.data
    assert b"Next Week Lecture" not in response.data


def test_weekly_calendar_shows_session_status_and_navigation(client):
    subject_id = add_subject(
        "Software Engineering", "CSCI313"
    )

    lecture_id = add_lecture(
        subject_id, "Python Lecture", 120
    )

    today = date.today()
    monday = today - timedelta(days=today.weekday())

    add_study_session(
        lecture_id,
        monday.isoformat(),
        "09:00",
        "10:00"
    )

    add_study_session(
        lecture_id,
        (monday + timedelta(days=1)).isoformat(),
        "11:00",
        "12:00"
    )

    sessions = get_study_sessions()

    complete_study_session(sessions[0]["id"])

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
    client
):
    subject_id = add_subject("Completed Session Test")
    lecture_id = add_lecture(
        subject_id,
        "Python Basics",
        120
    )

    exam_date = (date.today() + timedelta(days=5)).isoformat()
    study_date = (date.today() + timedelta(days=1)).isoformat()

    add_exam(subject_id, "Final Exam", exam_date)

    add_availability(study_date, "09:00", "12:00")

    session_id = add_study_session(
        lecture_id,
        study_date,
        "09:00",
        "10:00"
    )

    complete_study_session(session_id)

    response = client.post("/schedule")

    assert response.status_code == 200

    sessions = get_study_sessions()

    completed_session = next(
        session for session in sessions
        if session["id"] == session_id
    )

    assert completed_session["is_completed"] == 1
    assert completed_session["start_time"] == "09:00"
    assert completed_session["end_time"] == "10:00"
