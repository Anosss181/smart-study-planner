
from flask import Blueprint, render_template, request

from database.operations import (
    get_lectures,
    get_upcoming_exams,
    get_availability,
    get_study_sessions,
    add_study_session
)

from services.scheduler import generate_schedule


schedule_bp = Blueprint("schedule", __name__)


@schedule_bp.route("/schedule", methods=["GET", "POST"])
def show_schedule():

    unscheduled = []
    generated_count = 0

    if request.method == "POST":


        result = generate_schedule(
            lectures=get_lectures(),
            exams=get_upcoming_exams(),
            availability=get_availability(),
            existing_sessions=get_study_sessions()
        )

        # Save generated sessions in the database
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

