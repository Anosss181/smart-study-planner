
import pytest

from database.operations import (
    add_subject,
    get_subjects,
    add_lecture
)


@pytest.fixture
def client(authenticated_client):
    return authenticated_client


def test_display_courses(client, user_id):

    add_subject(
        "Software Engineering",
        "SE101",
        user_id=user_id
    )

    response = client.get("/courses")

    assert response.status_code == 200
    assert b"Software Engineering" in response.data


def test_add_course(client, user_id):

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

    courses = get_subjects(user_id=user_id)

    assert len(courses) == 1
    assert courses[0]["code"] == "DB101"


def test_empty_course(client, user_id):

    response = client.post(
        "/courses/add",
        data={
            "name": "",
            "code": ""
        }
    )

    assert response.status_code == 400
    assert b"All fields are required" in response.data

    assert len(get_subjects(user_id=user_id)) == 0


def test_duplicate_course_code(client, user_id):

    add_subject(
        "Software Engineering",
        "SE101",
        user_id=user_id
    )

    response = client.post(
        "/courses/add",
        data={
            "name": "Another Course",
            "code": "SE101"
        }
    )

    assert response.status_code == 400
    assert b"Course code already exists" in response.data

    assert len(get_subjects(user_id=user_id)) == 1


def test_edit_course(client, user_id):

    course_id = add_subject(
        "Software Engineering",
        "SE101",
        user_id=user_id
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

    courses = get_subjects(user_id=user_id)

    assert courses[0]["name"] == (
        "Advanced Software Engineering"
    )

    assert courses[0]["code"] == "SE102"


def test_delete_course(client, user_id):

    course_id = add_subject(
        "Computer Networks",
        "CN101",
        user_id=user_id
    )

    response = client.post(
        f"/courses/delete/{course_id}",
        follow_redirects=True
    )

    assert response.status_code == 200

    assert len(get_subjects(user_id=user_id)) == 0


def test_course_not_found(client):

    response = client.get("/courses/edit/9999")

    assert response.status_code == 404


def test_delete_linked_course(client, user_id):

    course_id = add_subject(
        "Software Engineering",
        "SE101",
        user_id=user_id
    )

    add_lecture(
        course_id,
        "Introduction",
        60,
        user_id=user_id
    )

    response = client.post(
        f"/courses/delete/{course_id}"
    )

    assert response.status_code == 400

    assert len(get_subjects(user_id=user_id)) == 1
