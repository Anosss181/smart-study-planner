
import pytest

from datetime import date, timedelta
from flask import Flask

import database.db as db

from database.operations import (
    add_subject,
    add_lecture,
    add_exam,
    add_availability,
    get_study_sessions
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