
from datetime import date, datetime, timedelta

from flask import Blueprint, render_template, request, g

from database.operations import (
    get_lectures,
    get_upcoming_exams,
    get_availability,
    get_weekly_availability,
    get_study_sessions,
    replace_incomplete_study_sessions,
    get_user_preferences,
    get_availability_exceptions,
)

from services.scheduler import generate_schedule


schedule_bp = Blueprint("schedule", __name__)



def prepare_availability(exams, *, user_id):
    now = datetime.now()
    today = now.date()

    weekly_rules = get_weekly_availability(user_id=user_id)
    exceptions = get_availability_exceptions(user_id=user_id)

    exceptions_by_date = {
        item["exception_date"]: item
        for item in exceptions
    }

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

    # Direct-date availability
    for item in get_availability(user_id=user_id):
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

        if study_date < today or study_date > end_date:
            continue

        exception = exceptions_by_date.get(study_date.isoformat())

        if exception:
            continue

        if end_time <= start_time:
            continue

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

    # Weekly availability
    current_day = today

    while current_day <= end_date:
        day_name = current_day.strftime("%A")
        current_date = current_day.isoformat()

        exception = exceptions_by_date.get(current_date)

        if exception:
            if exception["exception_type"] == "override":
                try:
                    start_time = datetime.strptime(
                        exception["start_time"], "%H:%M"
                    ).time()

                    end_time = datetime.strptime(
                        exception["end_time"], "%H:%M"
                    ).time()

                    if end_time > start_time:
                        if current_day == today:
                            if end_time > now.time():
                                if start_time < now.time():
                                    start_time = now.time().replace(
                                        second=0,
                                        microsecond=0
                                    )

                                availability.append({
                                    "study_date": current_date,
                                    "start_time": start_time.strftime("%H:%M"),
                                    "end_time": end_time.strftime("%H:%M")
                                })

                        else:
                            availability.append({
                                "study_date": current_date,
                                "start_time": start_time.strftime("%H:%M"),
                                "end_time": end_time.strftime("%H:%M")
                            })

                except (ValueError, TypeError):
                    pass

            current_day += timedelta(days=1)
            continue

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

            if current_day == today:
                if end_time <= now.time():
                    continue

                if start_time < now.time():
                    start_time = now.time().replace(
                        second=0,
                        microsecond=0
                    )

            availability.append({
                "study_date": current_date,
                "start_time": start_time.strftime("%H:%M"),
                "end_time": end_time.strftime("%H:%M")
            })

        current_day += timedelta(days=1)

    return availability


@schedule_bp.route("/schedule", methods=["GET", "POST"])
def show_schedule():

    user_id = g.user["id"]
    preferences = get_user_preferences(user_id=user_id)

    unscheduled = []
    generated_count = 0

    if request.method == "POST":

        exams = get_upcoming_exams(user_id=user_id)

        prepared_availability = prepare_availability(
            exams,
            user_id=user_id
        )

        all_existing_sessions = get_study_sessions(
            user_id=user_id
        )

        completed_sessions = [
            session
            for session in all_existing_sessions
            if session["is_completed"]
        ]

        result = generate_schedule(
            lectures=get_lectures(user_id=user_id),
            exams=exams,
            availability=prepared_availability,
            existing_sessions=completed_sessions,
            session_minutes=preferences["session_duration"],
            break_minutes=preferences["break_duration"]
        )

        generated_count = replace_incomplete_study_sessions(
            result["sessions"],
            user_id=user_id
        )

        unscheduled = result["unscheduled"]

    # Get the selected week
    selected_week = request.args.get("week_start")

    try:
        week_start = date.fromisoformat(selected_week)
        week_start -= timedelta(days=week_start.weekday())
    except (ValueError, TypeError):
        today = date.today()
        week_start = today - timedelta(days=today.weekday())

    week_end = week_start + timedelta(days=6)

    # Get sessions belonging to the selected week
    all_sessions = get_study_sessions(user_id=user_id)

    week_sessions = [
        session for session in all_sessions
        if week_start.isoformat()
        <= session["study_date"]
        <= week_end.isoformat()
    ]

    # Prepare the seven calendar days
    week_days = []

    for day_offset in range(7):
        current_date = week_start + timedelta(days=day_offset)

        day_sessions = [
            session for session in week_sessions
            if session["study_date"] == current_date.isoformat()
        ]

        week_days.append({
            "date": current_date.isoformat(),
            "day_name": current_date.strftime("%A"),
            "day_number": current_date.day,
            "sessions": day_sessions
        })

    previous_week = (week_start - timedelta(days=7)).isoformat()
    next_week = (week_start + timedelta(days=7)).isoformat()

    return render_template(
        "schedule.html",
        sessions=week_sessions,
        week_days=week_days,
        week_start=week_start,
        week_end=week_end,
        previous_week=previous_week,
        next_week=next_week,
        unscheduled=unscheduled,
        generated_count=generated_count
    )
