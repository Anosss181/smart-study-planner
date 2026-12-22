from datetime import date, timedelta

import pytest

from database.operations import (
    add_subject, add_lecture, add_exam, get_study_sessions,
    get_weekly_availability, get_availability_exceptions,
)


def save_slots(client, days, starts, ends):
    return client.post("/weekly-availability/add", data={
        "day": days, "start_time": starts, "end_time": ends,
    })


def slots_for(user_id):
    return {(s["day"], s["start_time"], s["end_time"])
            for s in get_weekly_availability(user_id=user_id)}


def test_edit_delete_and_clear_weekly_slots(authenticated_client, user_id):
    client = authenticated_client
    assert save_slots(client, ["Monday", "Monday"], ["09:00", "13:00"],
                      ["10:00", "14:00"]).status_code == 200
    assert save_slots(client, ["Monday", "Monday"], ["09:30", "13:00"],
                      ["10:30", "14:00"]).status_code == 200
    assert save_slots(client, ["Monday"], ["09:30"], ["10:30"]).status_code == 200
    assert slots_for(user_id) == {("Monday", "09:30", "10:30")}
    assert client.post("/weekly-availability/add", data={"clear": "1"}).status_code == 200
    assert slots_for(user_id) == set()


@pytest.mark.parametrize("days,starts,ends", [
    (["Monday", "Monday"], ["09:00", "09:30"], ["10:00", "11:00"]),
    (["Monday", "Monday"], ["09:00", "09:00"], ["10:00", "10:00"]),
    (["Monday"], ["10:00"], ["10:00"]),
    (["Monday"], ["11:00"], ["10:00"]),
    (["Monday"], ["9:00"], ["10:00"]),
    (["Monday"], ["09:00"], []),
    (["Funday"], ["09:00"], ["10:00"]),
])
def test_invalid_submission_preserves_saved_slots(authenticated_client, user_id, days, starts, ends):
    client = authenticated_client
    assert save_slots(client, ["Tuesday"], ["08:00"], ["09:00"]).status_code == 200
    assert save_slots(client, days, starts, ends).status_code == 400
    assert slots_for(user_id) == {("Tuesday", "08:00", "09:00")}


def test_weekly_slots_feed_schedule(authenticated_client, user_id):
    client = authenticated_client
    study_day = date.today() + timedelta(days=1)
    subject = add_subject("Availability integration", "AV1", user_id=user_id)
    lecture = add_lecture(subject, "Study", 120, user_id=user_id)
    add_exam(subject, "Exam", (study_day + timedelta(days=1)).isoformat(), user_id=user_id)
    day = study_day.strftime("%A")
    assert save_slots(client, [day, day], ["09:00", "13:00"],
                      ["10:00", "14:00"]).status_code == 200
    assert client.post("/schedule").status_code == 200
    sessions = get_study_sessions(user_id=user_id)
    assert {(s["lecture_id"], s["study_date"], s["start_time"], s["end_time"])
            for s in sessions} == {
        (lecture, study_day.isoformat(), "09:00", "10:00"),
        (lecture, study_day.isoformat(), "13:00", "14:00"),
    }


def test_exception_lifecycle(authenticated_client, user_id):
    client = authenticated_client
    assert client.post("/availability-exceptions/add", data={
        "exception_date": "2030-01-15", "exception_type": "unavailable",
    }).status_code == 200
    exception = get_availability_exceptions(user_id=user_id)[0]
    endpoint = f"/availability-exceptions/{exception['id']}"
    assert client.post(endpoint + "/update", data={
        "exception_type": "override", "start_time": "10:00", "end_time": "12:00",
    }).status_code == 200
    saved = get_availability_exceptions(user_id=user_id)[0]
    assert (saved["exception_type"], saved["start_time"], saved["end_time"]) == (
        "override", "10:00", "12:00")
    assert client.post(endpoint + "/delete").status_code == 200
    assert get_availability_exceptions(user_id=user_id) == []


@pytest.mark.parametrize("data", [
    {"exception_date": "2030-02-30", "exception_type": "unavailable"},
    {"exception_date": "20300115", "exception_type": "unavailable"},
    {"exception_date": "2030-01-15", "exception_type": "unknown"},
    {"exception_date": "2030-01-15", "exception_type": "override",
     "start_time": "12:00", "end_time": "10:00"},
    {"exception_date": "2030-01-15", "exception_type": "override",
     "start_time": "9:00", "end_time": "10:00"},
])
def test_invalid_exception_not_saved(authenticated_client, user_id, data):
    assert authenticated_client.post("/availability-exceptions/add", data=data).status_code == 400
    assert get_availability_exceptions(user_id=user_id) == []


def test_duplicate_exception_rejected(authenticated_client, user_id):
    data = {"exception_date": "2030-01-15", "exception_type": "unavailable"}
    assert authenticated_client.post("/availability-exceptions/add", data=data).status_code == 200
    assert authenticated_client.post("/availability-exceptions/add", data=data).status_code == 409
    assert len(get_availability_exceptions(user_id=user_id)) == 1
