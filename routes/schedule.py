
from datetime import date, timedelta

from flask import Blueprint, render_template, request 

from database.operations import (
    get_lectures,
    get_upcoming_exams,
    get_availability,
    get_weekly_availability,
    get_study_sessions,
    add_study_session
)

from services.scheduler import generate_schedule


schedule_bp = Blueprint("schedule", __name__)


def prepare_availability(exams):
    availability = get_availability()
    weekly_rules = get_weekly_availability()

    today = date.today()

    if exams:
        last_exam = max(
            date.fromisoformat(exam["exam_date"])
            for exam in exams
        )
        end_date = max(today, last_exam)
    else:
        end_date = today + timedelta(days=30)

    current_day = today

    while current_day <= end_date:

        day_name = current_day.strftime("%A")

        for rule in weekly_rules:
            if rule["day"] == day_name:
                availability.append({
                    "study_date": current_day.isoformat(),
                    "start_time": rule["start_time"],
                    "end_time": rule["end_time"]
                })

        current_day += timedelta(days=1)

    return availability


@schedule_bp.route("/schedule", methods=["GET", "POST"])
def show_schedule():

    unscheduled = []
    generated_count = 0

    if request.method == "POST":

        exams = get_upcoming_exams()

        result = generate_schedule(
            lectures=get_lectures(),
            exams=exams,
            availability=prepare_availability(exams),
            existing_sessions=get_study_sessions()
        )

        for session in result["sessions"]:
            add_study_session(
                session["lecture_id"],
                session["study_date"],
                session["start_time"],
                session["end_time"]
            )

        generated_count = len(result["sessions"])
        unscheduled = result["unscheduled"]

    sessions = get_study_sessions()

    return render_template(
        "schedule.html",
        sessions=sessions,
        unscheduled=unscheduled,
        generated_count=generated_count
    )
