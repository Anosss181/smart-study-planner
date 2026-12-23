import os
from pathlib import Path
import subprocess
import sys


def test_weekly_availability_survives_new_process(tmp_path):
    repo = Path(__file__).resolve().parents[1]
    env = os.environ.copy()
    env.pop("DATABASE_URL", None)
    env["DB_PATH"] = str(tmp_path / "restart.db")
    env["SECRET_KEY"] = "local-restart-test"
    script = """
import json, re, sys
from datetime import date, timedelta
from app import create_app
from services.auth_service import register_user
from database.operations import (
    add_subject, add_lecture, add_exam, update_user_preferences, get_study_sessions,
)

app = create_app()
app.config["TESTING"] = True
client = app.test_client()
study_day = date.today() + timedelta(days=1)
weekday = study_day.strftime("%A")
if sys.argv[1] == "save":
    uid, errors = register_user("Restart User", "restart@example.com",
                              "StudyPlanner2026!", "StudyPlanner2026!")
    assert uid and not errors
client.get("/login")
with client.session_transaction() as session:
    token = session["csrf_token"]
response = client.post("/login", data={"email": "restart@example.com",
    "password": "StudyPlanner2026!", "csrf_token": token})
assert response.status_code == 302
with client.session_transaction() as session:
    token = session["csrf_token"]
    user_id = session["user_id"]
client.environ_base["HTTP_X_CSRF_TOKEN"] = token
if sys.argv[1] == "save":
    response = client.post("/weekly-availability/add", data={
        "day": [weekday, weekday], "start_time": ["09:00", "13:00"],
        "end_time": ["11:00", "15:00"]})
    assert response.status_code == 200
else:
    page = client.get("/availability").get_data(as_text=True)
    slots = json.loads(re.search(r"const savedAvailability = (.*?);", page).group(1))
    assert {(s["day"], s["start_time"], s["end_time"]) for s in slots} == {
        (weekday, "09:00", "11:00"), (weekday, "13:00", "15:00")}
    subject = add_subject("Restart course", "RST", user_id=user_id)
    lecture = add_lecture(subject, "Restart lecture", 240, user_id=user_id)
    add_exam(subject, "Exam", (study_day + timedelta(days=1)).isoformat(), user_id=user_id)
    update_user_preferences(session_duration=120, break_duration=0, user_id=user_id)
    assert client.post("/schedule").status_code == 200
    sessions = get_study_sessions(user_id=user_id)
    assert {(s["lecture_id"], s["study_date"], s["start_time"], s["end_time"])
            for s in sessions} == {
        (lecture, study_day.isoformat(), "09:00", "11:00"),
        (lecture, study_day.isoformat(), "13:00", "15:00")}
"""
    for phase in ("save", "reload"):
        subprocess.run([sys.executable, "-c", script, phase], cwd=repo,
                       env=env, check=True, capture_output=True, text=True, timeout=30)
