
import pytest

from datetime import date, timedelta
from flask import Flask

import database.db as db

from database.operations import (
    add_subject,
    add_lecture,
    add_exam,
    add_availability,
    replace_weekly_availability,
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

    assert len(sessions) == 3

    assert all(
        session["lecture_id"] == lecture_id
        for session in sessions
    )

    assert all(
        session["study_date"] >= today.isoformat()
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
            assert sessions[i]["end_time"] <= (
                sessions[i + 1]["start_time"]
            )


def test_schedule_uses_weekly_availability(client):
    subject_id = add_subject(
        "Software Engineering", "CSCI313"
    )

    lecture_id = add_lecture(
        subject_id, "Python Lecture", 120
    )

    today = date.today()

    # Find the next Wednesday
    days_until_wednesday = (
        2 - today.weekday()
    ) % 7

    if days_until_wednesday == 0:
        days_until_wednesday = 7

    exam_date = today + timedelta(days=days_until_wednesday + 7)

    add_exam(
        subject_id,
        "Final Exam",
        exam_date.isoformat()
    )

    replace_weekly_availability([
        {
            "day": "Wednesday",
            "start_time": "09:00",
            "end_time": "12:00"
        }
    ])

    response = client.post("/schedule")

    assert response.status_code == 200

    sessions = get_study_sessions()

    assert len(sessions) == 2

    assert all(
        session["lecture_id"] == lecture_id
        for session in sessions
    )

    assert all(
        date.fromisoformat(session["study_date"]).weekday() == 2
        for session in sessions
    )

    assert all(
        "09:00" <= session["start_time"] < "12:00"
        and "09:00" < session["end_time"] <= "12:00"
        for session in sessions
    )
