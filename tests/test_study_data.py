
import pytest

from flask import Flask

import database.db as db
from database.operations import (
    add_subject,
    get_exams,
    get_lectures,
    get_availability,
    get_weekly_availability
)
from routes.study_data import study_data_bp
from routes.schedule import schedule_bp


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        db, "DB_PATH", tmp_path / "test_study_data.db"
    )

    db.init_db()

    app = Flask(
        __name__,
        template_folder="../templates"
    )
    app.config["TESTING"] = True
    app.register_blueprint(study_data_bp)
    app.register_blueprint(schedule_bp)

    with app.test_client() as client:
        yield client


@pytest.fixture
def subject_id():
    return add_subject(
        "Software Engineering", "CSCI313"
    )


@pytest.mark.parametrize("exam_date", [
    "2027-02-30",
    "2027-13-01",
    "15/01/2027",
    "invalid-date",
    "",
    "20270115"
])
def test_invalid_exam_date_not_saved(
    client, subject_id, exam_date
):
    response = client.post("/exams/add", data={
        "subject_id": str(subject_id),
        "title": "Final Exam",
        "exam_date": exam_date
    })

    assert response.status_code == 400
    assert get_exams() == []


def test_invalid_subject_id_not_saved(client):
    response = client.post("/exams/add", data={
        "subject_id": "abc",
        "title": "Final Exam",
        "exam_date": "2027-01-15"
    })

    assert response.status_code == 400
    assert get_exams() == []


def test_missing_exam_subject_id_not_saved(client):
    response = client.post("/exams/add", data={
        "subject_id": "",
        "title": "Final Exam",
        "exam_date": "2027-01-15"
    })

    assert response.status_code == 400
    assert get_exams() == []


@pytest.mark.parametrize("invalid_subject_id", [
    "abc",
    "0",
    "-1",
    "9999"
])
def test_invalid_lecture_subject_id_not_saved(
    client, invalid_subject_id
):
    response = client.post("/lectures/add", data={
        "subject_id": invalid_subject_id,
        "title": "Introduction to Python",
        "duration": "60"
    })

    assert response.status_code == 400
    assert get_lectures() == []


@pytest.mark.parametrize("invalid_date", [
    "2027-02-30",
    "2027-13-01",
    "15/01/2027",
    "invalid-date",
    "20270115"
])
def test_invalid_availability_date_not_saved(
    client, invalid_date
):
    response = client.post("/availability/add", data={
        "study_date": invalid_date,
        "start_time": "09:00",
        "end_time": "10:00"
    })

    assert response.status_code == 400
    assert get_availability() == []


@pytest.mark.parametrize("start_time, end_time", [
    ("25:00", "26:00"),
    ("09:75", "10:00"),
    ("abc", "10:00"),
    ("09:00", "24:00"),
    ("9:00", "10:00"),
    ("10:00", "09:00"),
    ("10:00", "10:00")
])
def test_invalid_availability_times_not_saved(
    client, start_time, end_time
):
    response = client.post("/availability/add", data={
        "study_date": "2027-01-15",
        "start_time": start_time,
        "end_time": end_time
    })

    assert response.status_code == 400
    assert get_availability() == []


def test_nonexistent_exam_subject_not_saved(client):
    response = client.post("/exams/add", data={
        "subject_id": "99999",
        "title": "Final Exam",
        "exam_date": "2027-01-15"
    })

    assert response.status_code == 400
    assert b"Subject not found." in response.data
    assert get_exams() == []


# Weekly Availability Regression Tests

def test_weekly_availability_is_saved_successfully(client):
    response = client.post(
        "/weekly-availability/add",
        data={
            "day": ["Wednesday"],
            "start_time": ["09:00"],
            "end_time": ["12:00"]
        }
    )

    assert response.status_code == 200

    saved_availability = get_weekly_availability()

    assert len(saved_availability) == 1
    assert saved_availability[0]["day"] == "Wednesday"
    assert saved_availability[0]["start_time"] == "09:00"
    assert saved_availability[0]["end_time"] == "12:00"


def test_saved_weekly_availability_is_displayed_again(client):
    save_response = client.post(
        "/weekly-availability/add",
        data={
            "day": ["Wednesday"],
            "start_time": ["09:00"],
            "end_time": ["12:00"]
        }
    )

    assert save_response.status_code == 200

    response = client.get("/availability")

    assert response.status_code == 200
    assert b"Wednesday" in response.data
    assert b"09:00" in response.data
    assert b"12:00" in response.data
