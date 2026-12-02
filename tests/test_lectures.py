
import pytest
from flask import Flask

import database.db as db
from database.operations import add_subject
from routes.lectures import lectures_bp


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        db, "DB_PATH", tmp_path / "test_lectures.db"
    )

    db.init_db()

    app = Flask(__name__)
    app.config["TESTING"] = True
    app.register_blueprint(lectures_bp)

    with app.test_client() as client:
        yield client


@pytest.fixture
def subject_id(client):
    return add_subject(
        "Software Engineering", "CSCI313"
    )


def create_lecture(client, subject_id):
    response = client.post("/api/lectures", json={
        "subject_id": subject_id,
        "title": "Lecture 1",
        "duration": 60
    })

    assert response.status_code == 201
    return response.get_json()["id"]


def test_add_lecture(client, subject_id):
    lecture_id = create_lecture(client, subject_id)
    assert lecture_id > 0


def test_get_lectures(client, subject_id):
    create_lecture(client, subject_id)

    response = client.get("/api/lectures")

    assert response.status_code == 200
    assert len(response.get_json()) == 1
    assert response.get_json()[0]["title"] == "Lecture 1"
    assert response.get_json()[0]["subject_name"] == (
        "Software Engineering"
    )


def test_filter_lectures_by_subject(client, subject_id):
    second_subject = add_subject("Database", "CSCI305")

    create_lecture(client, subject_id)
    create_lecture(client, second_subject)

    response = client.get(
        f"/api/subjects/{subject_id}/lectures"
    )

    assert response.status_code == 200
    assert len(response.get_json()) == 1
    assert response.get_json()[0]["subject_id"] == subject_id


def test_update_lecture(client, subject_id):
    lecture_id = create_lecture(client, subject_id)

    response = client.put(
        f"/api/lectures/{lecture_id}",
        json={
            "title": "Updated Lecture",
            "duration": 90
        }
    )

    assert response.status_code == 200

    lecture = client.get("/api/lectures").get_json()[0]

    assert lecture["title"] == "Updated Lecture"
    assert lecture["duration"] == 90


def test_complete_lecture(client, subject_id):
    lecture_id = create_lecture(client, subject_id)

    response = client.patch(
        f"/api/lectures/{lecture_id}/complete"
    )

    assert response.status_code == 200

    lecture = client.get("/api/lectures").get_json()[0]

    assert lecture["is_completed"] == 1


def test_delete_lecture(client, subject_id):
    lecture_id = create_lecture(client, subject_id)

    response = client.delete(
        f"/api/lectures/{lecture_id}"
    )

    assert response.status_code == 200
    assert client.get("/api/lectures").get_json() == []


@pytest.mark.parametrize(
    "duration", [0, -10, 60.5, True, "60", None]
)
def test_invalid_duration(client, subject_id, duration):
    response = client.post("/api/lectures", json={
        "subject_id": subject_id,
        "title": "Lecture 1",
        "duration": duration
    })

    assert response.status_code == 400
    assert client.get("/api/lectures").get_json() == []


def test_empty_title(client, subject_id):
    response = client.post("/api/lectures", json={
        "subject_id": subject_id,
        "title": "   ",
        "duration": 60
    })

    assert response.status_code == 400


def test_missing_fields(client):
    response = client.post("/api/lectures", json={})
    assert response.status_code == 400


def test_invalid_json(client):
    response = client.post("/api/lectures", json=[])
    assert response.status_code == 400


def test_subject_not_found(client):
    response = client.post("/api/lectures", json={
        "subject_id": 99999,
        "title": "Lecture 1",
        "duration": 60
    })

    assert response.status_code == 404


def test_filter_missing_subject(client):
    response = client.get("/api/subjects/99999/lectures")
    assert response.status_code == 404


def test_update_missing_lecture(client):
    response = client.put("/api/lectures/99999", json={
        "title": "Updated Lecture",
        "duration": 90
    })

    assert response.status_code == 404


def test_complete_missing_lecture(client):
    response = client.patch(
        "/api/lectures/99999/complete"
    )

    assert response.status_code == 404


def test_delete_missing_lecture(client):
    response = client.delete("/api/lectures/99999")
    assert response.status_code == 404
@pytest.mark.parametrize("invalid_subject_id", [
    "abc",
    0,
    -1,
    60.5,
    True,
    None
])
def test_invalid_subject_id(client, invalid_subject_id):
    response = client.post("/api/lectures", json={
        "subject_id": invalid_subject_id,
        "title": "Lecture 1",
        "duration": 60
    })

    assert response.status_code == 400
    assert client.get("/api/lectures").get_json() == []