from pathlib import Path

import pytest

from flask import Flask, g, render_template

import database.db as db

from database.operations import (
    add_user,
    add_subject,
    add_exam,
    get_exam_by_id,
)

from routes.exams import exams_bp


@pytest.fixture
def exam_api(tmp_path, monkeypatch):
    monkeypatch.setattr(
        db, "DB_PATH", tmp_path / "exam_api.db"
    )

    db.init_db()

    owner = add_user(
        "Owner",
        "owner@example.com",
        "test_hash"
    )

    other = add_user(
        "Other",
        "other@example.com",
        "test_hash"
    )

    subject = add_subject(
        "Software Engineering",
        "CSCI313",
        user_id=owner
    )

    other_subject = add_subject(
        "Database Systems",
        "CSCI305",
        user_id=other
    )

    exam = add_exam(
        subject,
        "Final Exam",
        "2099-06-15",
        user_id=owner
    )

    other_exam = add_exam(
        other_subject,
        "Private Exam",
        "2099-06-20",
        user_id=other
    )

    template_dir = (
        Path(__file__).resolve().parents[1]
        / "templates"
    )

    app = Flask(
        __name__,
        template_folder=str(template_dir)
    )

    app.config["TESTING"] = True
    app.config["TEST_USER_ID"] = owner

    @app.before_request
    def provide_test_identity():
        # Test fixture only. Not production authentication.
        g.user_id = app.config["TEST_USER_ID"]

    app.register_blueprint(exams_bp)

    return {
        "app": app,
        "client": app.test_client(),
        "owner": owner,
        "other": other,
        "subject": subject,
        "other_subject": other_subject,
        "exam": exam,
        "other_exam": other_exam
    }


@pytest.mark.parametrize(
    "method,path",
    [
        ("GET", "/api/exams"),
        ("POST", "/api/exams"),
        ("GET", "/api/exams/upcoming"),
        ("GET", "/api/exams/1"),
        ("PUT", "/api/exams/1"),
        ("DELETE", "/api/exams/1"),
    ]
)
def test_authentication_required(exam_api, method, path):
    exam_api["app"].config["TEST_USER_ID"] = None

    response = exam_api["client"].open(
        path, method=method
    )

    assert response.status_code == 401


@pytest.mark.parametrize(
    "identity",
    [0, -1, True, "1", 2**63, 999999]
)
def test_invalid_identity(exam_api, identity):
    exam_api["app"].config["TEST_USER_ID"] = identity

    response = exam_api["client"].get("/api/exams")

    assert response.status_code == 401


def test_list_exams_isolation(exam_api):
    client = exam_api["client"]

    for url in ("/api/exams", "/api/exams/upcoming"):
        response = client.get(url)

        assert response.status_code == 200

        assert [
            item["id"] for item in response.get_json()
        ] == [exam_api["exam"]]


def test_get_owned_exam(exam_api):
    exam = exam_api["exam"]

    response = exam_api["client"].get(
        f"/api/exams/{exam}"
    )

    assert response.status_code == 200
    assert response.get_json()["title"] == "Final Exam"


@pytest.mark.parametrize(
    "method", ["GET", "PUT", "DELETE"]
)
def test_other_users_exam_hidden(exam_api, method):
    exam = exam_api["other_exam"]

    response = exam_api["client"].open(
        f"/api/exams/{exam}",
        method=method,
        json={
            "title": "Unauthorized",
            "exam_date": "2099-06-30",
            "user_id": exam_api["other"]
        }
    )

    assert response.status_code == 404

    result = get_exam_by_id(
        exam,
        user_id=exam_api["other"]
    )

    assert result["title"] == "Private Exam"


def test_update_and_delete_owned_exam(exam_api):
    client = exam_api["client"]
    exam = exam_api["exam"]

    response = client.put(
        f"/api/exams/{exam}",
        json={
            "title": " Updated Exam ",
            "exam_date": "2099-06-25"
        }
    )

    assert response.status_code == 200

    result = client.get(
        f"/api/exams/{exam}"
    ).get_json()

    assert result["title"] == "Updated Exam"
    assert result["exam_date"] == "2099-06-25"

    response = client.delete(
        f"/api/exams/{exam}"
    )

    assert response.status_code == 200

    assert client.get(
        f"/api/exams/{exam}"
    ).status_code == 404


def test_create_owned_exam(exam_api):
    response = exam_api["client"].post(
        "/api/exams",
        json={
            "subject_id": exam_api["subject"],
            "title": "Midterm",
            "exam_date": "2099-05-15"
        }
    )

    assert response.status_code == 201


def test_create_exam_for_other_user_denied(exam_api):
    response = exam_api["client"].post(
        "/api/exams",
        json={
            "subject_id": exam_api["other_subject"],
            "title": "Unauthorized",
            "exam_date": "2099-06-25",
            "user_id": exam_api["other"]
        }
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"title": "", "exam_date": "2099-06-25"},
        {"title": "Exam", "exam_date": "2099-02-30"},
        {"title": "Exam", "exam_date": "25/06/2099"}
    ]
)
def test_invalid_exam_update(exam_api, payload):
    exam = exam_api["exam"]

    response = exam_api["client"].put(
        f"/api/exams/{exam}",
        json=payload
    )

    assert response.status_code == 400

    result = get_exam_by_id(
        exam,
        user_id=exam_api["owner"]
    )

    assert result["title"] == "Final Exam"


@pytest.mark.parametrize(
    "exam_id", [0, 2**63]
)
def test_invalid_exam_id(exam_api, exam_id):
    response = exam_api["client"].get(
        f"/api/exams/{exam_id}"
    )

    assert response.status_code == 404


def test_query_user_id_cannot_change_identity(exam_api):
    response = exam_api["client"].get(
        "/api/exams",
        query_string={"user_id": exam_api["other"]}
    )

    assert response.status_code == 200

    assert [
        item["id"] for item in response.get_json()
    ] == [exam_api["exam"]]


def test_edit_exam_template_prefilled(exam_api):
    exam = get_exam_by_id(
        exam_api["exam"],
        user_id=exam_api["owner"]
    )

    with exam_api["app"].test_request_context():
        html = render_template(
            "edit_exam.html",
            exam=exam,
            error=None,
            form_action="/exams/test-edit",
            cancel_url="/study-data",
            csrf_token="test-token"
        )

    assert "Edit Exam" in html
    assert 'value="Final Exam"' in html
    assert 'value="2099-06-15"' in html
    assert 'value="Software Engineering"' in html
    assert 'name="csrf_token"' in html
    assert "Save Changes" in html


def test_edit_exam_template_preserves_input(exam_api):
    exam = get_exam_by_id(
        exam_api["exam"],
        user_id=exam_api["owner"]
    )

    with exam_api["app"].test_request_context(
        method="POST",
        data={
            "title": "My Updated Exam",
            "exam_date": "2099-06-27"
        }
    ):
        html = render_template(
            "edit_exam.html",
            exam=exam,
            error="Invalid exam information",
            form_action="/exams/test-edit",
            cancel_url="/study-data",
            csrf_token="test-token"
        )

    assert 'value="My Updated Exam"' in html
    assert 'value="2099-06-27"' in html
    assert "Invalid exam information" in html
