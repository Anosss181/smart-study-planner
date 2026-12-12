
import pytest

from datetime import date, timedelta
from flask import Flask, g

import database.db as db
from database.operations import add_subject, add_user, get_user_by_id
from routes.exams import exams_bp


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        db, "DB_PATH", tmp_path / "test_exams.db"
    )

    db.init_db()

    app = Flask(__name__)
    app.config.update(
        TESTING=True,
        SECRET_KEY="test-only-secret",
        TEST_USER_ID=add_user("Owner", "owner@example.com", "test_hash")
    )

    @app.before_request
    def provide_test_identity():
        g.user = get_user_by_id(app.config["TEST_USER_ID"])

    app.register_blueprint(exams_bp)

    with app.test_client() as client:
        with client.session_transaction() as stored:
            stored["csrf_token"] = "test-token"

        client.environ_base["HTTP_X_CSRF_TOKEN"] = "test-token"
        yield client


@pytest.fixture
def subject_id(client):
    return add_subject(
        "Software Engineering", "CSCI313",
        user_id=client.application.config["TEST_USER_ID"]
    )


def create_exam(client, subject_id, exam_date=None):
    if exam_date is None:
        exam_date = (
            date.today() + timedelta(days=10)
        ).isoformat()

    response = client.post("/api/exams", json={
        "subject_id": subject_id,
        "title": "Final Exam",
        "exam_date": exam_date
    })

    assert response.status_code == 201
    return response.get_json()["id"]


def test_add_exam(client, subject_id):
    exam_id = create_exam(client, subject_id)

    assert exam_id > 0


def test_get_exams(client, subject_id):
    create_exam(client, subject_id)

    response = client.get("/api/exams")

    assert response.status_code == 200
    assert len(response.get_json()) == 1

    exam = response.get_json()[0]

    assert exam["title"] == "Final Exam"
    assert exam["subject_id"] == subject_id
    assert exam["subject_name"] == "Software Engineering"


def test_update_exam(client, subject_id):
    exam_id = create_exam(client, subject_id)

    new_date = (
        date.today() + timedelta(days=20)
    ).isoformat()

    response = client.put(
        f"/api/exams/{exam_id}",
        json={
            "title": "Updated Final Exam",
            "exam_date": new_date
        }
    )

    assert response.status_code == 200

    exam = client.get("/api/exams").get_json()[0]

    assert exam["title"] == "Updated Final Exam"
    assert exam["exam_date"] == new_date


def test_delete_exam(client, subject_id):
    exam_id = create_exam(client, subject_id)

    response = client.delete(
        f"/api/exams/{exam_id}"
    )

    assert response.status_code == 200
    assert client.get("/api/exams").get_json() == []


def test_upcoming_exams(client, subject_id):
    past_date = (
        date.today() - timedelta(days=5)
    ).isoformat()

    future_date = (
        date.today() + timedelta(days=5)
    ).isoformat()

    create_exam(client, subject_id, past_date)

    future_id = create_exam(
        client, subject_id, future_date
    )

    response = client.get("/api/exams/upcoming")

    assert response.status_code == 200

    exams = response.get_json()

    assert len(exams) == 1
    assert exams[0]["id"] == future_id


def test_today_exam_is_upcoming(client, subject_id):
    exam_id = create_exam(
        client, subject_id, date.today().isoformat()
    )

    response = client.get("/api/exams/upcoming")

    assert response.status_code == 200
    assert response.get_json()[0]["id"] == exam_id


def test_exams_sorted_by_date(client, subject_id):
    later = (
        date.today() + timedelta(days=20)
    ).isoformat()

    earlier = (
        date.today() + timedelta(days=5)
    ).isoformat()

    create_exam(client, subject_id, later)
    create_exam(client, subject_id, earlier)

    exams = client.get("/api/exams").get_json()

    assert exams[0]["exam_date"] == earlier
    assert exams[1]["exam_date"] == later


@pytest.mark.parametrize("exam_date", [
    "2027-02-30",
    "2027-13-01",
    "2027-00-01",
    "15/01/2027",
    "20270115",
    "invalid-date",
    "",
    None,
    20270115
])
def test_invalid_exam_date(client, subject_id, exam_date):
    response = client.post("/api/exams", json={
        "subject_id": subject_id,
        "title": "Final Exam",
        "exam_date": exam_date
    })

    assert response.status_code == 400
    assert client.get("/api/exams").get_json() == []


@pytest.mark.parametrize("invalid_id", [
    0, -1, True, "1", 1.5, None
])
def test_invalid_subject_id(client, invalid_id):
    response = client.post("/api/exams", json={
        "subject_id": invalid_id,
        "title": "Final Exam",
        "exam_date": "2027-01-15"
    })

    assert response.status_code == 400
    assert client.get("/api/exams").get_json() == []


def test_empty_exam_title(client, subject_id):
    response = client.post("/api/exams", json={
        "subject_id": subject_id,
        "title": "   ",
        "exam_date": "2027-01-15"
    })

    assert response.status_code == 400


def test_missing_fields(client):
    response = client.post("/api/exams", json={})

    assert response.status_code == 400


def test_invalid_json(client):
    response = client.post("/api/exams", json=[])

    assert response.status_code == 400


def test_subject_not_found(client):
    response = client.post("/api/exams", json={
        "subject_id": 99999,
        "title": "Final Exam",
        "exam_date": "2027-01-15"
    })

    assert response.status_code == 404


def test_update_missing_exam(client):
    response = client.put("/api/exams/99999", json={
        "title": "Updated Exam",
        "exam_date": "2027-01-20"
    })

    assert response.status_code == 404


def test_delete_missing_exam(client):
    response = client.delete("/api/exams/99999")

    assert response.status_code == 404


def test_update_invalid_date(client, subject_id):
    exam_id = create_exam(client, subject_id)

    original = client.get("/api/exams").get_json()[0]

    response = client.put(
        f"/api/exams/{exam_id}",
        json={
            "title": "Updated Exam",
            "exam_date": "invalid-date"
        }
    )

    assert response.status_code == 400

    current = client.get("/api/exams").get_json()[0]

    assert current == original


def test_empty_exam_list(client):
    response = client.get("/api/exams")

    assert response.status_code == 200
    assert response.get_json() == []
