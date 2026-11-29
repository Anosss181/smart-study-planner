
import pytest

from app import app
from database import db
from database.operations import (
    add_subject,
    get_subjects,
    add_lecture
)


@pytest.fixture
def client(tmp_path, monkeypatch):

    test_db = tmp_path / "test_courses.db"

    monkeypatch.setattr(db, "DB_PATH", test_db)

    db.init_db()

    monkeypatch.setitem(app.config, "TESTING", True)

    with app.test_client() as client:
        yield client


def test_display_courses(client):

    add_subject("Software Engineering", "SE101")

    response = client.get("/courses")

    assert response.status_code == 200
    assert b"Software Engineering" in response.data




def test_add_course(client):

    response = client.post(
        "/courses/add",
        data={
            "name": "Database Systems",
            "code": "DB101"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Database Systems" in response.data

    courses = get_subjects()

    assert len(courses) == 1
    assert courses[0]["code"] == "DB101"




def test_empty_course(client):

    response = client.post(
        "/courses/add",
        data={
            "name": "",
            "code": ""
        }
    )

    assert response.status_code == 400
    assert b"All fields are required" in response.data
    assert len(get_subjects()) == 0




def test_duplicate_course_code(client):

    add_subject("Software Engineering", "SE101")

    response = client.post(
        "/courses/add",
        data={
            "name": "Another Course",
            "code": "SE101"
        }
    )

    assert response.status_code == 400
    assert b"Course code already exists" in response.data
    assert len(get_subjects()) == 1




def test_edit_course(client):

    course_id = add_subject(
        "Software Engineering",
        "SE101"
    )

    response = client.post(
        f"/courses/edit/{course_id}",
        data={
            "name": "Advanced Software Engineering",
            "code": "SE102"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    courses = get_subjects()

    assert courses[0]["name"] == "Advanced Software Engineering"
    assert courses[0]["code"] == "SE102"




def test_delete_course(client):

    course_id = add_subject(
        "Computer Networks",
        "CN101"
    )

    response = client.post(
        f"/courses/delete/{course_id}",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert len(get_subjects()) == 0




def test_course_not_found(client):

    response = client.get("/courses/edit/9999")

    assert response.status_code == 404






def test_delete_linked_course(client):

    course_id = add_subject(
        "Software Engineering",
        "SE101"
    )

    add_lecture(course_id, "Introduction", 60)

    response = client.post(
        f"/courses/delete/{course_id}"
    )

    assert response.status_code == 400
    assert len(get_subjects()) == 1
