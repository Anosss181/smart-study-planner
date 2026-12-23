from database.errors import INTEGRITY_ERRORS

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    jsonify,
    g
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
    get_weekly_availability,
    add_availability_exception,
    get_availability_exceptions,
    update_availability_exception,
    delete_availability_exception
)


study_data_bp = Blueprint("study_data", __name__)


# =========================
# Weekly Availability Page
# =========================

@study_data_bp.route("/availability", methods=["GET"])
def weekly_availability_page():

    return render_template(
        "availability.html",
        weekly_availability=get_weekly_availability(
            user_id=g.user["id"]
        ),
        availability_exceptions=get_availability_exceptions(
            user_id=g.user["id"]
        )
    )


# =========================
# Study Data Page
# =========================

def show_study_data(error=None):

    user_id = g.user["id"]

    return render_template(
        "study_data.html",
        subjects=get_subjects(user_id=user_id),
        lectures=get_lectures(user_id=user_id),
        exams=get_exams(user_id=user_id),
        availability=get_availability(user_id=user_id),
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

    user_id = g.user["id"]

    try:

        subject_id = int(request.form.get("subject_id", ""))
        title = request.form.get("title", "").strip()
        duration = int(request.form.get("duration", ""))

        if not 0 < subject_id <= 2**63 - 1:
            raise ValueError

        if not any(
            subject["id"] == subject_id
            for subject in get_subjects(user_id=user_id)
        ):
            return show_study_data("Subject not found."), 400

        if not title or not 0 < duration <= 2**63 - 1:
            return show_study_data(
                "Enter a valid lecture title and duration."
            ), 400

        add_lecture(
            subject_id,
            title,
            duration,
            user_id=user_id
        )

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

    user_id = g.user["id"]

    subject_id = request.form.get("subject_id", "")
    title = request.form.get("title", "").strip()
    exam_date = request.form.get("exam_date", "").strip()

    if not subject_id or not title or not exam_date:

        return show_study_data(
            "All exam fields are required."
        ), 400

    try:

        subject_id = int(subject_id)

        if not 0 < subject_id <= 2**63 - 1:
            raise ValueError

        if not any(
            subject["id"] == subject_id
            for subject in get_subjects(user_id=user_id)
        ):
            return show_study_data("Subject not found."), 400

        parsed_date = date.fromisoformat(exam_date)

        if parsed_date.isoformat() != exam_date:
            raise ValueError

    except (ValueError, TypeError):

        return show_study_data(
            "Invalid exam information or date."
        ), 400

    add_exam(
        subject_id,
        title,
        exam_date,
        user_id=user_id
    )

    return redirect(url_for("study_data.study_data"))


# =========================
# Date-Specific Availability
# =========================

@study_data_bp.route("/availability/add", methods=["POST"])
def create_availability():

    user_id = g.user["id"]

    study_date = request.form.get("study_date", "")
    start_time = request.form.get("start_time", "")
    end_time = request.form.get("end_time", "")

    if not study_date or not start_time or not end_time:

        return show_study_data(
            "All availability fields are required."
        ), 400

    try:

        parsed_date = date.fromisoformat(study_date)

        if parsed_date.isoformat() != study_date:
            raise ValueError

        start = datetime.strptime(start_time, "%H:%M")
        end = datetime.strptime(end_time, "%H:%M")

        if start.strftime("%H:%M") != start_time:
            raise ValueError

        if end.strftime("%H:%M") != end_time:
            raise ValueError

    except (ValueError, TypeError):

        return show_study_data(
            "Please enter valid date and time values."
        ), 400

    if end <= start:

        return show_study_data(
            "End time must be after start time."
        ), 400

    add_availability(
        study_date,
        start_time,
        end_time,
        user_id=user_id
    )

    return redirect(url_for("study_data.study_data"))


# =========================
# Weekly Availability Management
# =========================

@study_data_bp.route("/weekly-availability/add", methods=["POST"])
def create_weekly_availability():

    user_id = g.user["id"]

    days = request.form.getlist("day")
    starts = request.form.getlist("start_time")
    ends = request.form.getlist("end_time")

    if not days and not starts and not ends and request.form.get("clear") == "1":
        replace_weekly_availability([], user_id=user_id)
        return jsonify({
            "message": "Availability saved successfully!"
        }), 200

    if not days or len(days) != len(starts) or len(days) != len(ends):

        return jsonify({
            "error": "Please select valid days and times."
        }), 400

    valid_days = {
        "Sunday", "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday"
    }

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

        # Check whether slots overlap on the same day
        for existing in availability_list:

            if existing["day"] == day:

                if (
                    start < existing["end_time"]
                    and end > existing["start_time"]
                ):

                    return jsonify({
                        "error": f"Availability slots overlap on {day}."
                    }), 400

        availability_list.append({
            "day": day,
            "start_time": start,
            "end_time": end
        })

    replace_weekly_availability(
        availability_list,
        user_id=user_id
    )

    return jsonify({
        "message": "Availability saved successfully!"
    }), 200


# =========================
# Availability Exceptions
# =========================

@study_data_bp.route(
    "/availability-exceptions/add",
    methods=["POST"]
)
def create_availability_exception():

    user_id = g.user["id"]

    exception_date = request.form.get(
        "exception_date", ""
    ).strip()

    exception_type = request.form.get(
        "exception_type", ""
    ).strip()

    start = request.form.get("start_time", "").strip()
    end = request.form.get("end_time", "").strip()

    try:
        parsed_date = date.fromisoformat(exception_date)

        if parsed_date.isoformat() != exception_date:
            raise ValueError

    except (ValueError, TypeError):
        return jsonify({
            "error": "Please enter a valid date in YYYY-MM-DD format."
        }), 400

    if exception_type not in {"unavailable", "override"}:
        return jsonify({
            "error": "Invalid exception type."
        }), 400

    if exception_type == "unavailable":
        start = None
        end = None

    else:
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

    existing_dates = {
        item["exception_date"]
        for item in get_availability_exceptions(user_id=user_id)
    }

    if exception_date in existing_dates:
        return jsonify({
            "error": "An exception already exists for this date."
        }), 409

    try:
        add_availability_exception(
            exception_date,
            exception_type,
            start,
            end,
            user_id=user_id
        )
    except INTEGRITY_ERRORS:
        return jsonify({
            "error": "An exception already exists for this date."
        }), 409

    return jsonify({
        "message": "Availability exception saved successfully!"
    }), 200


@study_data_bp.route(
    "/availability-exceptions/<int:exception_id>/update",
    methods=["POST"]
)
def edit_availability_exception(exception_id):

    user_id = g.user["id"]

    exception_type = request.form.get(
        "exception_type", ""
    ).strip()

    start = request.form.get("start_time", "").strip()
    end = request.form.get("end_time", "").strip()

    if exception_type not in {"unavailable", "override"}:
        return jsonify({
            "error": "Invalid exception type."
        }), 400

    if exception_type == "unavailable":
        start = None
        end = None

    else:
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

    updated = update_availability_exception(
        exception_id,
        exception_type,
        start,
        end,
        user_id=user_id
    )

    if updated == 0:
        return jsonify({
            "error": "Availability exception not found."
        }), 404

    return jsonify({
        "message": "Availability exception updated successfully!"
    }), 200


@study_data_bp.route(
    "/availability-exceptions/<int:exception_id>/delete",
    methods=["POST"]
)
def remove_availability_exception(exception_id):

    user_id = g.user["id"]

    deleted = delete_availability_exception(
        exception_id,
        user_id=user_id
    )

    if deleted == 0:
        return jsonify({
            "error": "Availability exception not found."
        }), 404

    return jsonify({
        "message": "Availability exception deleted successfully!"
    }), 200
