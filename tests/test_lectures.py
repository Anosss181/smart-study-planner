from pathlib import Path

import pytest

from routes.settings import settings_bp
from flask import Flask, g

import database.db as db
from database.operations import (
    add_subject, add_user, get_user_by_id,
    add_lecture, add_study_session, get_lecture_by_id
)
from routes.lectures import lectures_bp
from routes.auth import auth_bp

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        db, "DB_PATH", tmp_path / "test_lectures.db"
    )

    db.init_db()

    app = Flask(__name__, template_folder=str(Path(__file__).resolve().parents[1] / "templates"))
    app.config.update(
        TESTING=True,
        SECRET_KEY="test-only-secret",
        TEST_USER_ID=add_user("Owner", "owner@example.com", "test_hash")
    )

    @app.before_request
    def test_identity():
        user_id = app.config["TEST_USER_ID"]
        g.user = get_user_by_id(user_id) if user_id else None

    app.register_blueprint(lectures_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(settings_bp)

    with app.test_client() as client:
        with client.session_transaction() as session:
            session["csrf_token"] = "test-token"

        client.environ_base["HTTP_X_CSRF_TOKEN"] = "test-token"
        yield client


@pytest.fixture
def subject_id(client):
    return add_subject(
        "Software Engineering", "CSCI313",
        user_id=client.application.config["TEST_USER_ID"]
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
    second_subject = add_subject("Database", "CSCI305", user_id=client.application.config["TEST_USER_ID"])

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

def test_lecture_details(client, subject_id):
    lecture = create_lecture(client, subject_id)
    response = client.get(f"/api/lectures/{lecture}")
    assert response.status_code == 200
    assert response.get_json()["title"] == "Lecture 1"


def test_authentication_required(client):
    client.application.config["TEST_USER_ID"] = None
    assert client.get("/api/lectures").status_code == 401


def test_invalid_csrf(client, subject_id):
    lecture = create_lecture(client, subject_id)

    response = client.delete(
        f"/api/lectures/{lecture}",
        headers={"X-CSRF-Token": "invalid"}
    )

    assert response.status_code == 400
    assert client.get(f"/api/lectures/{lecture}").status_code == 200


@pytest.mark.parametrize("method,suffix", [
    ("GET", ""), ("PUT", ""), ("DELETE", ""), ("PATCH", "/complete")
])
def test_other_users_lecture_denied(client, method, suffix):
    other = add_user("Other", "other@example.com", "test_hash")
    subject = add_subject("Private Course", "PRIVATE", user_id=other)
    lecture = add_lecture(subject, "Private Lecture", 60, user_id=other)

    response = client.open(
        f"/api/lectures/{lecture}{suffix}",
        method=method,
        json={"title": "Changed", "duration": 90, "user_id": other}
    )

    assert response.status_code == 404
    assert get_lecture_by_id(lecture, user_id=other)["title"] == "Private Lecture"


def test_linked_session_prevents_deletion(client, subject_id):
    lecture = create_lecture(client, subject_id)
    owner = client.application.config["TEST_USER_ID"]

    add_study_session(
        lecture, "2099-06-15", "09:00", "10:00",
        user_id=owner
    )

    assert client.delete(f"/api/lectures/{lecture}").status_code == 409
    assert client.get(f"/api/lectures/{lecture}").status_code == 200


def test_edit_lecture_form(client, subject_id):
    lecture = create_lecture(client, subject_id)
    response = client.get(f"/api/lectures/{lecture}/edit")

    assert response.status_code == 200
    assert b'value="Lecture 1"' in response.data
    assert b'value="60"' in response.data


def test_save_lecture_form(client, subject_id):
    lecture = create_lecture(client, subject_id)

    response = client.post(
        f"/api/lectures/{lecture}/edit",
        headers={"X-CSRF-Token": ""},
        data={"title": "Updated Lecture", "duration": "90",
              "csrf_token": "test-token"}
    )

    assert response.status_code == 303

    result = client.get(f"/api/lectures/{lecture}").get_json()
    assert result["title"] == "Updated Lecture"
    assert result["duration"] == 90


@pytest.mark.parametrize("duration", ["0", "-1", "abc", "1.5"])
def test_invalid_lecture_form(client, subject_id, duration):
    lecture = create_lecture(client, subject_id)

    response = client.post(
        f"/api/lectures/{lecture}/edit",
        data={"title": "Changed", "duration": duration}
    )

    assert response.status_code == 400
    assert client.get(f"/api/lectures/{lecture}").get_json()["duration"] == 60


def test_delete_confirmation(client, subject_id):
    lecture = create_lecture(client, subject_id)

    response = client.get(f"/api/lectures/{lecture}/delete")
    assert response.status_code == 200
    assert b"Are you sure" in response.data
    assert client.get(f"/api/lectures/{lecture}").status_code == 200

    response = client.post(
        f"/api/lectures/{lecture}/delete",
        headers={"X-CSRF-Token": ""},
        data={"csrf_token": "test-token"}
    )

    assert response.status_code == 303
    assert client.get(f"/api/lectures/{lecture}").status_code == 404


def test_delete_form_linked_session(client, subject_id):
    lecture = create_lecture(client, subject_id)
    owner = client.application.config["TEST_USER_ID"]

    add_study_session(
        lecture, "2099-06-15", "09:00", "10:00",
        user_id=owner
    )

    response = client.post(f"/api/lectures/{lecture}/delete")
    assert response.status_code == 409
    assert client.get(f"/api/lectures/{lecture}").status_code == 200


@pytest.mark.parametrize("action", ["edit", "delete"])
def test_form_requires_csrf(client, subject_id, action):
    lecture = create_lecture(client, subject_id)

    response = client.post(
        f"/api/lectures/{lecture}/{action}",
        headers={"X-CSRF-Token": ""},
        data={"title": "Changed", "duration": "90"}
    )

    assert response.status_code == 400
    assert client.get(f"/api/lectures/{lecture}").get_json()["title"] == "Lecture 1"


@pytest.mark.parametrize("action", ["edit", "delete"])
@pytest.mark.parametrize("method", ["GET", "POST"])
def test_other_users_lecture_form_denied(client, action, method):
    other = add_user("Other", "other@example.com", "test_hash")
    subject = add_subject("Private", "PRIVATE", user_id=other)
    lecture = add_lecture(subject, "Private Lecture", 60, user_id=other)

    response = client.open(
        f"/api/lectures/{lecture}/{action}",
        method=method,
        data={"title": "Changed", "duration": "90"}
    )

    assert response.status_code == 404
    assert get_lecture_by_id(lecture, user_id=other)["title"] == "Private Lecture"


def render_study_data(client, lectures):
    from flask import render_template

    app = client.application

    with app.test_request_context():
        return render_template(
            "study_data.html",
            lectures=lectures,
            subjects=[],
            exams=[],
            availability=[],
            error=None
        )


@pytest.fixture
def navigation_client(client):
    endpoints = {
        "study_data.create_lecture": "/lectures/add",
        "study_data.create_exam": "/exams/add",
        "study_data.create_availability": "/availability/add",
        "schedule.show_schedule": "/schedule",
    }

    # Test-only URL rules; no production routes are modified.
    app = client.application

    # Register rules before the first request.
    for endpoint, url in endpoints.items():
        app.add_url_rule(
            url, endpoint=endpoint, view_func=lambda: ""
        )

    return client


def test_lecture_navigation_links(navigation_client, subject_id):
    client = navigation_client
    lecture_id = create_lecture(client, subject_id)
    second_id = create_lecture(client, subject_id)

    lectures = client.get("/api/lectures").get_json()
    html = render_study_data(client, lectures)

    for item in (lecture_id, second_id):
        assert f'href="/api/lectures/{item}/edit"' in html
        assert f'href="/api/lectures/{item}/delete"' in html

    assert "My Exams" in html
    assert "My Available Times" in html


def test_empty_lecture_navigation(navigation_client):
    html = render_study_data(navigation_client, [])

    assert "No lectures added yet." in html
    assert 'href="/api/lectures/' not in html


@pytest.mark.parametrize("title,duration", [
    ("", 60),
    ("   ", 60),
    (None, 60),
    ("Lecture", 0),
    ("Lecture", -1),
    ("Lecture", 60.5),
    ("Lecture", True),
    ("Lecture", "60"),
    ("Lecture", 2**63),
])
def test_database_rejects_invalid_lecture_update(
    client, subject_id, title, duration
):
    from database.operations import update_lecture

    lecture = create_lecture(client, subject_id)
    owner = client.application.config["TEST_USER_ID"]

    with pytest.raises(ValueError):
        update_lecture(
            lecture, title, duration, user_id=owner
        )

    result = get_lecture_by_id(lecture, user_id=owner)
    assert result["title"] == "Lecture 1"
    assert result["duration"] == 60
