
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    jsonify
)
from datetime import date, datetime

from database.operations import (
    get_subjects,
    get_lectures,
    add_lecture,
    get_exams,
    add_exam,
    get_availability,
    add_availability,
    replace_weekly_availability,
    get_weekly_availability
)


study_data_bp = Blueprint("study_data", __name__)


# =========================
# Weekly Availability Page
# =========================

@study_data_bp.route("/availability", methods=["GET"])
def weekly_availability_page():
    return render_template(
        "availability.html",
        weekly_availability=get_weekly_availability()
    )


# =========================
# Study Data Page
# =========================

def show_study_data(error=None):
    return render_template(
        "study_data.html",
        subjects=get_subjects(),
        lectures=get_lectures(),
        exams=get_exams(),
        availability=get_availability(),
        error=error
    )


@study_data_bp.route("/study-data")
def study_data():
    return show_study_data()


# =========================
# Lecture Management
# =========================

@study_data_bp.route("/lectures/add", methods=["POST"])
def create_lecture():
    try:
        subject_id = int(request.form.get("subject_id", ""))
        title = request.form.get("title", "").strip()
        duration = int(request.form.get("duration", ""))

        if subject_id <= 0:
            raise ValueError

        if not any(
            subject["id"] == subject_id
            for subject in get_subjects()
        ):
            return show_study_data("Subject not found."), 400

        if not title or duration <= 0:
            return show_study_data(
                "Enter a valid lecture title and duration."
            ), 400

        add_lecture(subject_id, title, duration)

    except (ValueError, TypeError):
        return show_study_data(
            "Invalid lecture information."
        ), 400

    return redirect(url_for("study_data.study_data"))


# =========================
# Exam Management
# =========================

@study_data_bp.route("/exams/add", methods=["POST"])
def create_exam():
    subject_id = request.form.get("subject_id", "")
    title = request.form.get("title", "").strip()
    exam_date = request.form.get("exam_date", "").strip()

    if not subject_id or not title or not exam_date:
        return show_study_data(
            "All exam fields are required."
        ), 400

    try:
        subject_id = int(subject_id)

        if subject_id <= 0:
            raise ValueError

        if not any(
            subject["id"] == subject_id
            for subject in get_subjects()
        ):
            return show_study_data("Subject not found."), 400

        parsed_date = datetime.strptime(
            exam_date, "%Y-%m-%d"
        )

        if parsed_date.strftime("%Y-%m-%d") != exam_date:
            raise ValueError("Invalid date format")

        exam_date = parsed_date.strftime("%Y-%m-%d")

    except (ValueError, TypeError):
        return show_study_data(
            "Invalid exam information or date."
        ), 400

    add_exam(subject_id, title, exam_date)

    return redirect(url_for("study_data.study_data"))


# =========================
# Date-Specific Availability
# =========================

@study_data_bp.route("/availability/add", methods=["POST"])
def create_availability():
    study_date = request.form.get("study_date", "")
    start_time = request.form.get("start_time", "")
    end_time = request.form.get("end_time", "")

    if not study_date or not start_time or not end_time:
        return show_study_data(
            "All availability fields are required."
        ), 400

    try:
        parsed_date = datetime.strptime(
            study_date, "%Y-%m-%d"
        )

        if parsed_date.strftime("%Y-%m-%d") != study_date:
            raise ValueError("Invalid date format")

        start = datetime.strptime(start_time, "%H:%M")
        end = datetime.strptime(end_time, "%H:%M")

        if (
            start.strftime("%H:%M") != start_time
            or end.strftime("%H:%M") != end_time
        ):
            raise ValueError("Invalid time format")

        study_date = parsed_date.strftime("%Y-%m-%d")
        start_time = start.strftime("%H:%M")
        end_time = end.strftime("%H:%M")

    except (ValueError, TypeError):
        return show_study_data(
            "Please enter valid date and time values."
        ), 400

    if end <= start:
        return show_study_data(
            "End time must be after start time."
        ), 400

    add_availability(study_date, start_time, end_time)

    return redirect(url_for("study_data.study_data"))


# =========================
# Weekly Availability Management
# =========================

@study_data_bp.route("/weekly-availability/add", methods=["POST"])
def create_weekly_availability():

    days = request.form.getlist("day")
    starts = request.form.getlist("start_time")
    ends = request.form.getlist("end_time")

    if not days or len(days) != len(starts) or len(days) != len(ends):
        return jsonify({
            "error": "Please select valid days and times."
        }), 400

    valid_days = {
        "Sunday", "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday"
    }

    if len(set(days)) != len(days):
        return jsonify({
            "error": "A day cannot be selected more than once."
        }), 400

    availability_list = []

    for day, start, end in zip(days, starts, ends):

        if day not in valid_days:
            return jsonify({
                "error": "Invalid day selected."
            }), 400

        try:
            start_time = datetime.strptime(start, "%H:%M")
            end_time = datetime.strptime(end, "%H:%M")

        except (ValueError, TypeError):
            return jsonify({
                "error": "Please enter valid times in HH:MM format."
            }), 400

        if (
            start_time.strftime("%H:%M") != start
            or end_time.strftime("%H:%M") != end
        ):
            return jsonify({
                "error": "Invalid time format."
            }), 400

        if end_time <= start_time:
            return jsonify({
                "error": "End time must be after start time."
            }), 400

        availability_list.append({
            "day": day,
            "start_time": start,
            "end_time": end
        })

    replace_weekly_availability(availability_list)

    return jsonify({
        "message": "Availability saved successfully!"
    }), 200
