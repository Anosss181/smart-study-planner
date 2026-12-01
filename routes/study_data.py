
from flask import Blueprint, render_template, request, redirect, url_for
from datetime import date, datetime
from database.operations import (
    get_subjects,
    get_lectures,
    add_lecture,
    get_exams,
    add_exam,
    get_availability,
    add_availability
)


study_data_bp = Blueprint("study_data", __name__)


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
    try:
        subject_id = int(request.form.get("subject_id", ""))
        title = request.form.get("title", "").strip()
        duration = int(request.form.get("duration", ""))

        if subject_id <= 0:
            raise ValueError
        if not any(subject["id"] == subject_id for subject in get_subjects()):
            return show_study_data("Subject not found."), 400
        if not title or duration <= 0:
            return show_study_data("Enter a valid lecture title and duration."), 400

        add_lecture(subject_id, title, duration)

    except (ValueError, TypeError):
        return show_study_data("Invalid lecture information."), 400

    return redirect(url_for("study_data.study_data"))


@study_data_bp.route("/exams/add", methods=["POST"])
def create_exam():
    subject_id = request.form.get("subject_id", "")
    title = request.form.get("title", "").strip()
    exam_date = request.form.get("exam_date", "").strip()

    if not subject_id or not title or not exam_date:
        return show_study_data("All exam fields are required."), 400

    try:
        subject_id = int(subject_id)

        if subject_id <= 0:
            raise ValueError

        parsed_date = date.fromisoformat(exam_date)

        if parsed_date.isoformat() != exam_date:
            raise ValueError

    except (ValueError, TypeError):
        return show_study_data("Invalid exam information or date."), 400

    add_exam(subject_id, title, exam_date)

    return redirect(url_for("study_data.study_data"))


@study_data_bp.route("/availability/add", methods=["POST"])
def create_availability():
    study_date = request.form.get("study_date", "")
    start_time = request.form.get("start_time", "")
    end_time = request.form.get("end_time", "")

    if not study_date or not start_time or not end_time:
        return show_study_data("All availability fields are required."), 400
    try:
        parsed_date = date.fromisoformat(study_date)

        if parsed_date.isoformat() != study_date:
            raise ValueError

    except ValueError:
        return show_study_data("Invalid availability date."), 400

    try:
        parsed_start = datetime.strptime(start_time, "%H:%M")
        parsed_end = datetime.strptime(end_time, "%H:%M")

        if parsed_start.strftime("%H:%M") != start_time:
            raise ValueError

        if parsed_end.strftime("%H:%M") != end_time:
            raise ValueError

    except ValueError:
        return show_study_data("Invalid availability time."), 400

    if end_time <= start_time:
        return show_study_data("End time must be after start time."), 400

    add_availability(study_date, start_time, end_time)

    return redirect(url_for("study_data.study_data"))
