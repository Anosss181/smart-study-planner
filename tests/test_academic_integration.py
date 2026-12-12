from pathlib import Path
from contextlib import closing

import pytest
from flask import Flask, g, session, render_template

import database.db as db
from database.operations import (
    add_user, add_subject, add_lecture, add_exam,
    add_study_session, get_user_by_id
)
from routes.lectures import lectures_bp
from routes.exams import exams_bp


@pytest.fixture
def academic(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "academic.db")
    db.init_db()

    app = Flask(
        __name__,
        template_folder=str(Path(__file__).resolve().parents[1] / "templates")
    )
    app.config.update(TESTING=True, SECRET_KEY="test-only-secret")

    @app.before_request
    def test_identity():
        user_id = session.get("user_id")
        g.user = get_user_by_id(user_id) if user_id else None

    app.register_blueprint(lectures_bp)
    app.register_blueprint(exams_bp)

    for endpoint, url in {
        "study_data.create_lecture": "/lectures/add",
        "study_data.create_exam": "/exams/add",
        "study_data.create_availability": "/availability/add",
        "schedule.show_schedule": "/schedule",
    }.items():
        app.add_url_rule(url, endpoint=endpoint, view_func=lambda: "")

    users = []

    for name in ("owner", "other"):
        uid = add_user(name, f"{name}@example.com", "test_hash")
        subject = add_subject("Software Engineering", "CSCI313", user_id=uid)
        lecture = add_lecture(subject, "Lecture 1", 60, user_id=uid)
        exam = add_exam(subject, "Final Exam", "2099-06-20", user_id=uid)

        client = app.test_client()
        token = f"{name}-token"

        with client.session_transaction() as stored:
            stored["user_id"] = uid
            stored["csrf_token"] = token

        users.append({
            "client": client, "user_id": uid,
            "lecture": lecture, "exam": exam, "token": token
        })

    return app, users[0], users[1]


@pytest.mark.parametrize("resource", ["lectures", "exams"])
def test_academic_user_isolation(academic, resource):
    _, owner, other = academic
    key = "lecture" if resource == "lectures" else "exam"
    client = owner["client"]

    own_url = f"/api/{resource}/{owner[key]}"
    other_url = f"/api/{resource}/{other[key]}"

    payload = {
        "title": "Updated",
        "duration": 90,
        "exam_date": "2099-06-25",
        "csrf_token": owner["token"]
    }

    assert client.get(other_url).status_code == 404
    assert client.post(other_url + "/edit", data=payload).status_code == 404

    wrong_token = dict(payload, csrf_token=other["token"])
    assert client.post(own_url + "/edit", data=wrong_token).status_code == 400

    assert client.post(own_url + "/edit", data=payload).status_code == 303
    assert client.get(own_url).get_json()["title"] == "Updated"
    assert other["client"].get(other_url).get_json()["title"] != "Updated"


def test_combined_academic_navigation(academic):
    app, owner, _ = academic
    client = owner["client"]

    lectures = client.get("/api/lectures").get_json()
    exams = client.get("/api/exams").get_json()

    with app.test_request_context():
        html = render_template(
            "study_data.html", lectures=lectures, exams=exams,
            subjects=[], availability=[], error=None
        )

    for resource, key in [("lectures", "lecture"), ("exams", "exam")]:
        for action in ("edit", "delete"):
            assert f'/api/{resource}/{owner[key]}/{action}' in html


def test_academic_deletion_integrity(academic):
    _, owner, other = academic
    client = owner["client"]

    add_study_session(
        owner["lecture"], "2099-06-15", "09:00", "10:00",
        user_id=owner["user_id"]
    )

    payload = {"csrf_token": owner["token"]}
    lecture_url = f'/api/lectures/{owner["lecture"]}'
    exam_url = f'/api/exams/{owner["exam"]}'

    assert client.post(lecture_url + "/delete", data=payload).status_code == 409
    assert client.post(exam_url + "/delete", data=payload).status_code == 303

    assert client.get(lecture_url).status_code == 200
    assert client.get(exam_url).status_code == 404
    assert other["client"].get(f'/api/exams/{other["exam"]}').status_code == 200

    with closing(db.get_connection()) as conn:
        assert conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert conn.execute("PRAGMA foreign_key_check").fetchall() == []
