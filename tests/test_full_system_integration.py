from datetime import date, timedelta

from database.operations import (
    add_subject,
    get_study_sessions,
)


def test_complete_study_planner_workflow(authenticated_client, user_id):
    client = authenticated_client

    # 1. Create a subject
    subject_id = add_subject(
        "Software Engineering",
        "CSCI313",
        user_id=user_id
    )

    # 2. Create a lecture through the API
    lecture_response = client.post(
        "/api/lectures",
        json={
            "subject_id": subject_id,
            "title": "Python Lecture",
            "duration": 90
        }
    )

    assert lecture_response.status_code == 201
    lecture_id = lecture_response.get_json()["id"]

    # 3. Create an exam through the API
    today = date.today()
    study_date = today + timedelta(days=1)
    exam_date = today + timedelta(days=5)

    exam_response = client.post(
        "/api/exams",
        json={
            "subject_id": subject_id,
            "title": "Final Exam",
            "exam_date": exam_date.isoformat()
        }
    )

    assert exam_response.status_code == 201

    # 4. Add availability
    availability_response = client.post(
        "/availability/add",
        data={
            "study_date": study_date.isoformat(),
            "start_time": "09:00",
            "end_time": "11:00"
        }
    )

    assert availability_response.status_code in (200, 302)

    # 5. Save custom scheduling preferences
    settings_response = client.post(
        "/settings",
        data={
            "session_duration": "45",
            "break_duration": "10"
        }
    )

    assert settings_response.status_code == 302

    # 6. Generate the initial study schedule
    schedule_response = client.post("/schedule")

    assert schedule_response.status_code == 200

    initial_sessions = get_study_sessions(user_id=user_id)

    assert len(initial_sessions) == 2
    assert all(
        session["lecture_id"] == lecture_id
        for session in initial_sessions
    )

    initial_sessions.sort(key=lambda session: session["start_time"])

    assert initial_sessions[0]["start_time"] == "09:00"
    assert initial_sessions[0]["end_time"] == "09:45"
    assert initial_sessions[1]["start_time"] == "09:55"
    assert initial_sessions[1]["end_time"] == "10:40"

    # 7. Complete the first study session
    completed_session_id = initial_sessions[0]["id"]

    completion_response = client.post(
        f"/complete-session/{completed_session_id}"
    )

    assert completion_response.status_code == 200
    assert completion_response.get_json()["success"] is True

    # 8. Reschedule without losing the completed session
    reschedule_response = client.post("/schedule")

    assert reschedule_response.status_code == 200

    rescheduled_sessions = get_study_sessions(user_id=user_id)

    assert len(rescheduled_sessions) == 2

    completed_sessions = [
        session for session in rescheduled_sessions
        if session["is_completed"]
    ]

    incomplete_sessions = [
        session for session in rescheduled_sessions
        if not session["is_completed"]
    ]

    assert len(completed_sessions) == 1
    assert len(incomplete_sessions) == 1

    assert completed_sessions[0]["id"] == completed_session_id
    assert completed_sessions[0]["start_time"] == "09:00"
    assert completed_sessions[0]["end_time"] == "09:45"

    assert incomplete_sessions[0]["lecture_id"] == lecture_id
    assert incomplete_sessions[0]["start_time"] == "09:55"
    assert incomplete_sessions[0]["end_time"] == "10:40"

    # 9. Verify that repeated rescheduling does not create duplicates
    repeated_response = client.post("/schedule")

    assert repeated_response.status_code == 200

    final_sessions = get_study_sessions(user_id=user_id)

    assert len(final_sessions) == 2

    session_times = [
        (
            session["lecture_id"],
            session["study_date"],
            session["start_time"],
            session["end_time"]
        )
        for session in final_sessions
    ]

    assert len(session_times) == len(set(session_times))

    assert sum(
        1 for session in final_sessions
        if session["is_completed"]
    ) == 1

    # 10. Verify the weekly calendar and dashboard
    calendar_response = client.get(
        f"/schedule?week_start={study_date.isoformat()}"
    )

    assert calendar_response.status_code == 200

    dashboard_response = client.get("/dashboard")

    assert dashboard_response.status_code == 200
