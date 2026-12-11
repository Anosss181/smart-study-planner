
from datetime import date, datetime

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, jsonify
)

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


def is_valid_date(value):
    try:
        return date.fromisoformat(value).isoformat() == value
    except (ValueError, TypeError):
        return False


def is_valid_time(value):
    try:
        return (
            datetime.strptime(value, "%H:%M").strftime("%H:%M")
            == value
        )
    except (ValueError, TypeError):
        return False


def get_valid_subject_id(value):
    try:
        subject_id = int(value)

        if subject_id <= 0:
            return None

        subjects = get_subjects()

        if any(subject["id"] == subject_id for subject in subjects):
            return subject_id

        return None

    except (ValueError, TypeError, KeyError):
        return None


@study_data_bp.route("/availability", methods=["GET"])
def weekly_availability_page():
    return render_template(
        "availability.html",
        weekly_availability=get_weekly_availability()
    )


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


@study_data_bp.route("/lectures/add", methods=["POST"])
def create_lecture():
    subject_id = get_valid_subject_id(
        request.form.get("subject_id")
    )

    title = request.form.get("title", "").strip()

    try:
        duration = int(request.form.get("duration"))
    except (ValueError, TypeError):
        duration = 0

    if subject_id is None:
        return show_study_data("Invalid subject ID."), 400

    if not title or duration <= 0:
        return show_study_data(
            "Enter a valid lecture title and duration."
        ), 400

    add_lecture(subject_id, title, duration)

    return redirect(url_for("study_data.study_data"))


@study_data_bp.route("/exams/add", methods=["POST"])
def create_exam():
    subject_id = get_valid_subject_id(
        request.form.get("subject_id")
    )

    title = request.form.get("title", "").strip()
    exam_date = request.form.get("exam_date", "")

    if subject_id is None:
        return show_study_data("Invalid subject ID."), 400

    if not title or not exam_date:
        return show_study_data(
            "All exam fields are required."
        ), 400

    if not is_valid_date(exam_date):
        return show_study_data("Invalid exam date."), 400

    add_exam(subject_id, title, exam_date)

    return redirect(url_for("study_data.study_data"))


@study_data_bp.route("/availability/add", methods=["POST"])
def create_availability():
    study_date = request.form.get("study_date", "")
    start_time = request.form.get("start_time", "")
    end_time = request.form.get("end_time", "")

    if not study_date or not start_time or not end_time:
        return show_study_data(
            "All availability fields are required."
        ), 400

    if not is_valid_date(study_date):
        return show_study_data("Invalid availability date."), 400

    if not is_valid_time(start_time) or not is_valid_time(end_time):
        return show_study_data("Invalid time format."), 400

    if end_time <= start_time:
        return show_study_data(
            "End time must be after start time."
        ), 400

    add_availability(study_date, start_time, end_time)

    return redirect(url_for("study_data.study_data"))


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

    if len(days) != len(set(days)):
        return jsonify({
            "error": "Duplicate days are not allowed."
        }), 400

    availability_list = []

    for day, start, end in zip(days, starts, ends):
        if (
            day not in valid_days
            or not is_valid_time(start)
            or not is_valid_time(end)
            or start >= end
        ):
            return jsonify({
                "error": "Please enter valid days and times."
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
