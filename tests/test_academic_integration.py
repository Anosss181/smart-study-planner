from contextlib import closing

import pytest

import database.db as db
from database.operations import (
    add_subject,
    add_lecture,
    add_exam,
    add_study_session,
    get_study_sessions,
)
from services.auth_service import register_user


@pytest.fixture
def academic(authenticated_client, user_id):
    app = authenticated_client.application
    password = "StudyPlanner2026!"

    other_id, errors = register_user(
        "Other Student",
        "academic-other@example.com",
        password,
        password,
    )

    assert other_id is not None
    assert not errors

    other_client = app.test_client()
    assert other_client.get("/login").status_code == 200

    with other_client.session_transaction() as session:
        login_token = session["csrf_token"]

    response = other_client.post("/login", data={
        "email": "academic-other@example.com",
        "password": password,
        "csrf_token": login_token,
    })

    assert response.status_code == 302

    users = []

    for name, client, uid in (
        ("Owner", authenticated_client, user_id),
        ("Other", other_client, other_id),
    ):
        client.environ_base.pop("HTTP_X_CSRF_TOKEN", None)

        with client.session_transaction() as session:
            assert session["user_id"] == uid
            token = session["csrf_token"]

        subject = add_subject(
            f"{name} Course", "CSCI313", user_id=uid
        )

        lecture = add_lecture(
            subject, f"{name} Lecture", 60, user_id=uid
        )

        exam = add_exam(
            subject, f"{name} Exam",
            "2099-06-20", user_id=uid
        )

        users.append({
            "client": client,
            "user_id": uid,
            "lecture": lecture,
            "exam": exam,
            "token": token,
        })

    return users[0], users[1]


@pytest.mark.parametrize("resource", ["lectures", "exams"])
def test_academic_user_isolation(academic, resource):
    owner, other = academic
    client = owner["client"]
    key = "lecture" if resource == "lectures" else "exam"

    own_url = f"/api/{resource}/{owner[key]}"
    other_url = f"/api/{resource}/{other[key]}"

    payload = {
        "title": "Updated",
        "duration": 90,
        "exam_date": "2099-06-25",
        "csrf_token": owner["token"],
    }

    original = other["client"].get(other_url).get_json()

    assert client.get(other_url).status_code == 404
    assert client.get(other_url + "/edit").status_code == 404
    assert client.get(other_url + "/delete").status_code == 404
    assert client.post(other_url + "/edit", data=payload).status_code == 404
    assert client.post(other_url + "/delete", data=payload).status_code == 404

    wrong_token = dict(payload, csrf_token=other["token"])

    assert client.post(
        own_url + "/edit", data=wrong_token
    ).status_code == 400

    assert client.post(
        own_url + "/edit", data=payload
    ).status_code == 303

    updated = client.get(own_url).get_json()

    assert updated["title"] == "Updated"

    if resource == "lectures":
        assert updated["duration"] == 90
    else:
        assert updated["exam_date"] == "2099-06-25"

    assert other["client"].get(other_url).get_json() == original


def test_combined_academic_navigation(academic):
    owner, other = academic

    response = owner["client"].get("/study-data")
    assert response.status_code == 200

    html = response.get_data(as_text=True)

    assert "Owner Lecture" in html
    assert "Owner Exam" in html
    assert "Other Lecture" not in html
    assert "Other Exam" not in html

    for resource, key in [
        ("lectures", "lecture"),
        ("exams", "exam"),
    ]:
        for action in ("edit", "delete"):
            assert f'/api/{resource}/{owner[key]}/{action}' in html
            assert f'/api/{resource}/{other[key]}/{action}' not in html


def test_academic_deletion_integrity(academic):
    owner, other = academic
    client = owner["client"]

    add_study_session(
        owner["lecture"], "2099-06-15",
        "09:00", "10:00",
        user_id=owner["user_id"],
    )

    original_sessions = get_study_sessions(
        user_id=owner["user_id"]
    )

    assert original_sessions

    payload = {"csrf_token": owner["token"]}
    lecture_url = f'/api/lectures/{owner["lecture"]}'
    exam_url = f'/api/exams/{owner["exam"]}'

    assert client.post(
        lecture_url + "/delete", data=payload
    ).status_code == 409

    assert client.get(exam_url + "/delete").status_code == 200
    assert client.get(exam_url).status_code == 200

    assert client.post(
        exam_url + "/delete", data=payload
    ).status_code == 303

    assert client.get(lecture_url).status_code == 200
    assert client.get(exam_url).status_code == 404

    assert get_study_sessions(
        user_id=owner["user_id"]
    ) == original_sessions

    assert other["client"].get(
        f'/api/exams/{other["exam"]}'
    ).status_code == 200

    with closing(db.get_connection()) as conn:
        assert conn.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall() == []


def test_authenticated_lecture_deletion(academic):
    owner, other = academic
    client = owner["client"]
    url = f'/api/lectures/{owner["lecture"]}'

    assert client.get(url + "/delete").status_code == 200
    assert client.get(url).status_code == 200

    assert client.post(
        url + "/delete",
        data={"csrf_token": owner["token"]},
    ).status_code == 303

    assert client.get(url).status_code == 404

    assert other["client"].get(
        f'/api/lectures/{other["lecture"]}'
    ).status_code == 200
