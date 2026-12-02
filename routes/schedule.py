
from datetime import date, datetime, timedelta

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
    now = datetime.now()
    today = now.date()

    weekly_rules = get_weekly_availability()

    # Determine the scheduling period
    valid_exam_dates = []

    for exam in exams:
        try:
            exam_date = date.fromisoformat(exam["exam_date"])
            valid_exam_dates.append(exam_date)
        except (ValueError, TypeError):
            continue

    if valid_exam_dates:
        last_exam = max(valid_exam_dates)
        end_date = max(today, last_exam)
    else:
        end_date = today + timedelta(days=30)

    availability = []

    # Add valid date-specific availability
    for item in get_availability():

        try:
            study_date = date.fromisoformat(item["study_date"])

            start_time = datetime.strptime(
                item["start_time"], "%H:%M"
            ).time()

            end_time = datetime.strptime(
                item["end_time"], "%H:%M"
            ).time()

        except (ValueError, TypeError):
            continue

        # Ignore dates outside the scheduling period
        if study_date < today or study_date > end_date:
            continue

        # Ignore invalid time ranges
        if end_time <= start_time:
            continue

        # Adjust today's start time if it has already passed
        if study_date == today:

            if end_time <= now.time():
                continue

            if start_time < now.time():
                start_time = now.time().replace(
                    second=0,
                    microsecond=0
                )

        availability.append({
            "study_date": study_date.isoformat(),
            "start_time": start_time.strftime("%H:%M"),
            "end_time": end_time.strftime("%H:%M")
        })

    # Add weekly availability as actual dates
    current_day = today

    while current_day <= end_date:

        day_name = current_day.strftime("%A")

        for rule in weekly_rules:

            if rule["day"] != day_name:
                continue

            try:
                start_time = datetime.strptime(
                    rule["start_time"], "%H:%M"
                ).time()

                end_time = datetime.strptime(
                    rule["end_time"], "%H:%M"
                ).time()

            except (ValueError, TypeError):
                continue

            if end_time <= start_time:
                continue

            # Skip time slots that have already passed today
            if current_day == today:

                if end_time <= now.time():
                    continue

                if start_time < now.time():
                    start_time = now.time().replace(
                        second=0,
                        microsecond=0
                    )

            availability.append({
                "study_date": current_day.isoformat(),
                "start_time": start_time.strftime("%H:%M"),
                "end_time": end_time.strftime("%H:%M")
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
