
import pytest

from database.operations import (
    add_subject,
    get_exams,
    get_lectures,
    get_availability,
    get_weekly_availability
)


@pytest.fixture
def client(authenticated_client):
    return authenticated_client


@pytest.fixture
def subject_id(user_id):
    return add_subject(
        "Software Engineering",
        "CSCI313",
        user_id=user_id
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
    client, subject_id, exam_date, user_id
):
    response = client.post("/exams/add", data={
        "subject_id": str(subject_id),
        "title": "Final Exam",
        "exam_date": exam_date
    })

    assert response.status_code == 400
    assert get_exams(user_id=user_id) == []


def test_invalid_subject_id_not_saved(client, user_id):
    response = client.post("/exams/add", data={
        "subject_id": "abc",
        "title": "Final Exam",
        "exam_date": "2027-01-15"
    })

    assert response.status_code == 400
    assert get_exams(user_id=user_id) == []


def test_missing_exam_subject_id_not_saved(
    client, user_id
):
    response = client.post("/exams/add", data={
        "subject_id": "",
        "title": "Final Exam",
        "exam_date": "2027-01-15"
    })

    assert response.status_code == 400
    assert get_exams(user_id=user_id) == []


@pytest.mark.parametrize("invalid_subject_id", [
    "abc",
    "0",
    "-1",
    "9999"
])
def test_invalid_lecture_subject_id_not_saved(
    client, invalid_subject_id, user_id
):
    response = client.post("/lectures/add", data={
        "subject_id": invalid_subject_id,
        "title": "Introduction to Python",
        "duration": "60"
    })

    assert response.status_code == 400
    assert get_lectures(user_id=user_id) == []


@pytest.mark.parametrize("invalid_date", [
    "2027-02-30",
    "2027-13-01",
    "15/01/2027",
    "invalid-date",
    "20270115"
])
def test_invalid_availability_date_not_saved(
    client, invalid_date, user_id
):
    response = client.post("/availability/add", data={
        "study_date": invalid_date,
        "start_time": "09:00",
        "end_time": "10:00"
    })

    assert response.status_code == 400
    assert get_availability(user_id=user_id) == []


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
    client, start_time, end_time, user_id
):
    response = client.post("/availability/add", data={
        "study_date": "2027-01-15",
        "start_time": start_time,
        "end_time": end_time
    })

    assert response.status_code == 400
    assert get_availability(user_id=user_id) == []


def test_nonexistent_exam_subject_not_saved(
    client, user_id
):
    response = client.post("/exams/add", data={
        "subject_id": "99999",
        "title": "Final Exam",
        "exam_date": "2027-01-15"
    })

    assert response.status_code == 400
    assert b"Subject not found." in response.data
    assert get_exams(user_id=user_id) == []


def test_invalid_weekly_availability_day_not_saved(
    client, user_id
):
    response = client.post(
        "/weekly-availability/add",
        data={
            "day": ["Funday"],
            "start_time": ["09:00"],
            "end_time": ["12:00"]
        }
    )

    assert response.status_code == 400
    assert get_weekly_availability(user_id=user_id) == []


def test_weekly_availability_persists_after_refresh(
    client, user_id
):
    response = client.post(
        "/weekly-availability/add",
        data={
            "day": "Monday",
            "start_time": "09:00",
            "end_time": "12:00"
        }
    )

    assert response.status_code == 200

    response = client.get("/availability")

    assert response.status_code == 200
    assert b"Monday" in response.data
    assert b"09:00" in response.data
    assert b"12:00" in response.data

    saved = get_weekly_availability(user_id=user_id)

    assert len(saved) == 1
    assert saved[0]["day"] == "Monday"
    assert saved[0]["start_time"] == "09:00"
    assert saved[0]["end_time"] == "12:00"


def test_multiple_availability_slots_same_day_saved(
    client, user_id
):
    response = client.post(
        "/weekly-availability/add",
        data={
            "day": ["Monday", "Monday"],
            "start_time": ["09:00", "13:00"],
            "end_time": ["11:00", "15:00"]
        }
    )

    assert response.status_code == 200

    saved_slots = get_weekly_availability(user_id=user_id)

    actual_slots = {
        (slot["day"], slot["start_time"], slot["end_time"])
        for slot in saved_slots
    }

    assert actual_slots == {
        ("Monday", "09:00", "11:00"),
        ("Monday", "13:00", "15:00")
    }


def test_overlapping_availability_slots_not_saved(
    client, user_id
):
    response = client.post(
        "/weekly-availability/add",
        data={
            "day": ["Monday", "Monday"],
            "start_time": ["09:00", "11:00"],
            "end_time": ["12:00", "14:00"]
        }
    )

    assert response.status_code == 400
    assert get_weekly_availability(user_id=user_id) == []


def test_adjacent_availability_slots_are_allowed(
    client, user_id
):
    response = client.post(
        "/weekly-availability/add",
        data={
            "day": ["Monday", "Monday"],
            "start_time": ["09:00", "11:00"],
            "end_time": ["11:00", "13:00"]
        }
    )

    assert response.status_code == 200

    saved_slots = get_weekly_availability(user_id=user_id)

    assert len(saved_slots) == 2
