from pathlib import Path

import pytest
from flask import Flask, g, render_template

from routes.settings import settings_bp

import database.db as db

from database.operations import (
    add_user,
    add_subject,
    add_exam,
    get_exam_by_id,
)

from routes.exams import exams_bp
from routes.auth import auth_bp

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

    app.config.update(TESTING=True, SECRET_KEY="test-only-secret")
    app.config["TEST_USER_ID"] = owner

    @app.before_request
    def provide_test_identity():
        # Test fixture only. Not production authentication.
        g.user = {"id": app.config["TEST_USER_ID"]}

    app.register_blueprint(exams_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(settings_bp)
    client = app.test_client()

    with client.session_transaction() as stored:
        stored["csrf_token"] = "test-token"

    client.environ_base["HTTP_X_CSRF_TOKEN"] = "test-token"

    return {
        "app": app,
        "client": client,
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


# =========================
# Exam HTML Form Tests
# =========================

@pytest.fixture
def exam_forms(exam_api):
    exam_api["client"].environ_base.pop("HTTP_X_CSRF_TOKEN", None)
    return exam_api


def form_url(data, action, exam_id=None):
    if exam_id is None:
        exam_id = data["exam"]

    return f"/api/exams/{exam_id}/{action}"


def get_form_token(data, action="edit"):
    response = data["client"].get(
        form_url(data, action)
    )

    assert response.status_code == 200

    with data["client"].session_transaction() as stored:
        return stored["csrf_token"]


def test_edit_form_get(exam_forms):
    response = exam_forms["client"].get(
        form_url(exam_forms, "edit")
    )

    assert response.status_code == 200
    assert b'value="Final Exam"' in response.data
    assert b'name="csrf_token"' in response.data


def test_edit_form_save(exam_forms):
    token = get_form_token(exam_forms)

    response = exam_forms["client"].post(
        form_url(exam_forms, "edit"),
        data={
            "title": "Updated Through Form",
            "exam_date": "2099-06-27",
            "csrf_token": token
        }
    )

    assert response.status_code == 303
    assert response.headers["Location"] == "/study-data"

    exam = get_exam_by_id(
        exam_forms["exam"],
        user_id=exam_forms["owner"]
    )

    assert exam["title"] == "Updated Through Form"
    assert exam["exam_date"] == "2099-06-27"


def test_edit_form_invalid_date(exam_forms):
    token = get_form_token(exam_forms)

    response = exam_forms["client"].post(
        form_url(exam_forms, "edit"),
        data={
            "title": "Invalid Update",
            "exam_date": "2099-02-30",
            "csrf_token": token
        }
    )

    assert response.status_code == 400
    assert b"Invalid Update" in response.data

    exam = get_exam_by_id(
        exam_forms["exam"],
        user_id=exam_forms["owner"]
    )

    assert exam["title"] == "Final Exam"


@pytest.mark.parametrize("action", ["edit", "delete"])
@pytest.mark.parametrize("method", ["GET", "POST"])
def test_other_users_forms_denied(exam_forms, action, method):
    token = get_form_token(exam_forms)

    response = exam_forms["client"].open(
        form_url(
            exam_forms,
            action,
            exam_forms["other_exam"]
        ),
        method=method,
        data={
            "title": "Unauthorized",
            "exam_date": "2099-06-30",
            "csrf_token": token
        }
    )

    assert response.status_code == 404


@pytest.mark.parametrize("action", ["edit", "delete"])
@pytest.mark.parametrize("token", ["", "incorrect-token"])
def test_forms_reject_invalid_csrf(exam_forms, action, token):
    get_form_token(exam_forms, action)

    response = exam_forms["client"].post(
        form_url(exam_forms, action),
        data={
            "title": "Unauthorized Update",
            "exam_date": "2099-06-30",
            "csrf_token": token
        }
    )

    assert response.status_code == 400

    exam = get_exam_by_id(
        exam_forms["exam"],
        user_id=exam_forms["owner"]
    )

    assert exam["title"] == "Final Exam"


def test_delete_confirmation_does_not_delete(exam_forms):
    response = exam_forms["client"].get(
        form_url(exam_forms, "delete")
    )

    assert response.status_code == 200
    assert b"Confirm Deletion" in response.data

    assert get_exam_by_id(
        exam_forms["exam"],
        user_id=exam_forms["owner"]
    ) is not None


def test_confirmed_deletion(exam_forms):
    token = get_form_token(exam_forms, "delete")

    response = exam_forms["client"].post(
        form_url(exam_forms, "delete"),
        data={"csrf_token": token}
    )

    assert response.status_code == 303

    assert get_exam_by_id(
        exam_forms["exam"],
        user_id=exam_forms["owner"]
    ) is None

    assert get_exam_by_id(
        exam_forms["other_exam"],
        user_id=exam_forms["other"]
    ) is not None


@pytest.mark.parametrize("action", ["edit", "delete"])
def test_forms_require_authentication(exam_forms, action):
    exam_forms["app"].config["TEST_USER_ID"] = None

    response = exam_forms["client"].get(
        form_url(exam_forms, action)
    )

    assert response.status_code == 401


def test_csrf_token_cannot_cross_users(exam_forms):
    token = get_form_token(exam_forms)

    exam_forms["app"].config["TEST_USER_ID"] = (
        exam_forms["other"]
    )

    with exam_forms["client"].session_transaction() as stored:
        stored["csrf_token"] = "new-login-token"

    response = exam_forms["client"].post(
        form_url(
            exam_forms,
            "delete",
            exam_forms["other_exam"]
        ),
        data={"csrf_token": token}
    )

    assert response.status_code == 400

    assert get_exam_by_id(
        exam_forms["other_exam"],
        user_id=exam_forms["other"]
    ) is not None


# =========================
# Exam List Navigation Tests
# =========================

def render_study_data_for_test(data, exams):
    app = data["app"]

    # Test-only URL rules for unrelated application routes.
    # No production routes are changed.
    endpoints = {
        "study_data.create_lecture": "/lectures/add",
        "study_data.create_exam": "/exams/add",
        "study_data.create_availability": "/availability/add",
        "schedule.show_schedule": "/schedule",
    }

    for endpoint, url in endpoints.items():
        app.add_url_rule(
            url,
            endpoint=endpoint,
            view_func=lambda: "",
        )

    with app.test_request_context():
        return render_template(
            "study_data.html",
            exams=exams,
            subjects=[],
            lectures=[],
            availability=[],
            error=None,
        )


def test_study_data_exam_links(exam_api):
    first = get_exam_by_id(
        exam_api["exam"],
        user_id=exam_api["owner"]
    )

    second_id = add_exam(
        exam_api["subject"],
        "Second Exam",
        "2099-06-28",
        user_id=exam_api["owner"]
    )

    second = get_exam_by_id(
        second_id,
        user_id=exam_api["owner"]
    )

    html = render_study_data_for_test(
        exam_api,
        [first, second]
    )

    for exam in (first, second):
        exam_id = exam["id"]

        assert f'href="/api/exams/{exam_id}/edit"' in html
        assert f'href="/api/exams/{exam_id}/delete"' in html

    assert "Final Exam" in html
    assert "Second Exam" in html
    assert "My Lectures" in html
    assert "My Available Times" in html


def test_study_data_empty_exam_list(exam_api):
    html = render_study_data_for_test(
        exam_api,
        []
    )

    assert "No exams added yet." in html
    assert 'href="/api/exams/' not in html


@pytest.mark.parametrize("method,path", [
    ("POST", "/api/exams"),
    ("PUT", "/api/exams/1"),
    ("DELETE", "/api/exams/1"),
])
@pytest.mark.parametrize("token", ["", "invalid-token"])
def test_exam_api_rejects_invalid_csrf(exam_api, method, path, token):
    response = exam_api["client"].open(
        path,
        method=method,
        headers={"X-CSRF-Token": token},
        json={
            "subject_id": exam_api["subject"],
            "title": "Unauthorized",
            "exam_date": "2099-06-30"
        }
    )

    assert response.status_code == 400

    exam = get_exam_by_id(
        exam_api["exam"], user_id=exam_api["owner"]
    )
    assert exam["title"] == "Final Exam"
