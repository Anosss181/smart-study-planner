from database.errors import (
    SQLITE_INTEGRITY_ERROR,
    POSTGRES_INTEGRITY_ERROR
)
from datetime import date

from hmac import compare_digest

from flask import (
    Blueprint, request, jsonify, g,
    render_template, redirect, url_for,
    session, abort
)

from database.operations import (
    add_exam,
    get_exams,
    get_upcoming_exams,
    get_exam_by_id,
    update_exam,
    delete_exam,
    get_subjects,
    get_user_by_id,
)


exams_bp = Blueprint(
    "exams",
    __name__,
    url_prefix="/api"
)


MAX_SQLITE_ID = 9223372036854775807


# =========================
# Authentication Integration
# =========================

@exams_bp.before_request
def require_authenticated_user():
    user = getattr(g, "user", None)
    user_id = user.get("id") if isinstance(user, dict) else None

    if type(user_id) is not int or not 0 < user_id <= MAX_SQLITE_ID:
        return jsonify({"error": "Authentication required"}), 401

    if get_user_by_id(user_id) is None:
        return jsonify({"error": "Authentication required"}), 401

    if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        stored = session.get("csrf_token")
        supplied = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token", "")

        if not isinstance(stored, str) or not stored or not compare_digest(
            stored.encode("utf-8"), supplied.encode("utf-8")
        ):
            return jsonify({"error": "Invalid CSRF token"}), 400


# =========================
# Error Handling
# =========================

@exams_bp.errorhandler(SQLITE_INTEGRITY_ERROR)
@exams_bp.errorhandler(POSTGRES_INTEGRITY_ERROR)
def handle_database_error(error):
    return jsonify({
        "error": "Database constraint violation"
    }), 400


@exams_bp.errorhandler(ValueError)
@exams_bp.errorhandler(KeyError)
@exams_bp.errorhandler(TypeError)
def handle_invalid_data(error):
    return jsonify({
        "error": "Invalid or missing input data"
    }), 400


# =========================
# Input Validation
# =========================

def get_request_data():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ValueError("Invalid JSON")

    return data


def required_text(data, key):
    value = data[key]

    if not isinstance(value, str) or not value.strip():
        raise ValueError("Invalid text")

    return value.strip()


def positive_integer(data, key):
    value = data[key]

    if (
        type(value) is not int
        or not 0 < value <= MAX_SQLITE_ID
    ):
        raise ValueError("Invalid integer")

    return value


def validate_date(value):
    if not isinstance(value, str):
        raise ValueError("Invalid date")

    parsed_date = date.fromisoformat(value)

    if parsed_date.isoformat() != value:
        raise ValueError("Expected YYYY-MM-DD")

    return parsed_date.isoformat()


def subject_exists(subject_id):
    return any(
        subject["id"] == subject_id
        for subject in get_subjects(
            user_id=g.user["id"]
        )
    )


def valid_exam_id(exam_id):
    return 0 < exam_id <= MAX_SQLITE_ID


def exam_not_found():
    return jsonify({
        "error": "Exam not found"
    }), 404


# =========================
# Exam Routes
# =========================

@exams_bp.route("/exams", methods=["GET"])
def list_exams():
    return jsonify(
        get_exams(user_id=g.user["id"])
    )


@exams_bp.route("/exams", methods=["POST"])
def create_exam():
    data = get_request_data()

    subject_id = positive_integer(
        data, "subject_id"
    )

    title = required_text(data, "title")
    exam_date = validate_date(data["exam_date"])

    if not subject_exists(subject_id):
        return jsonify({
            "error": "Subject not found"
        }), 404

    exam_id = add_exam(
        subject_id,
        title,
        exam_date,
        user_id=g.user["id"]
    )

    return jsonify({
        "message": "Exam added successfully",
        "id": exam_id
    }), 201


@exams_bp.route("/exams/upcoming", methods=["GET"])
def upcoming_exams():
    return jsonify(
        get_upcoming_exams(user_id=g.user["id"])
    )


@exams_bp.route("/exams/<int:exam_id>", methods=["GET"])
def exam_details(exam_id):
    if not valid_exam_id(exam_id):
        return exam_not_found()

    exam = get_exam_by_id(
        exam_id,
        user_id=g.user["id"]
    )

    if exam is None:
        return exam_not_found()

    return jsonify(exam)


@exams_bp.route("/exams/<int:exam_id>", methods=["PUT"])
def edit_exam(exam_id):
    if not valid_exam_id(exam_id):
        return exam_not_found()

    data = get_request_data()

    affected = update_exam(
        exam_id,
        required_text(data, "title"),
        validate_date(data["exam_date"]),
        user_id=g.user["id"]
    )

    if affected == 0:
        return exam_not_found()

    return jsonify({
        "message": "Exam updated successfully"
    })


@exams_bp.route("/exams/<int:exam_id>", methods=["DELETE"])
def remove_exam(exam_id):
    if not valid_exam_id(exam_id):
        return exam_not_found()

    affected = delete_exam(
        exam_id,
        user_id=g.user["id"]
    )

    if affected == 0:
        return exam_not_found()

    return jsonify({
        "message": "Exam deleted successfully"
    })


# =========================
# Exam HTML Form Protection
# =========================

def exam_form_token():
    token = session.get("csrf_token")

    if not isinstance(token, str) or not token:
        abort(400)

    return token


# =========================
# Exam HTML Edit Form
# =========================

@exams_bp.route(
    "/exams/<int:exam_id>/edit",
    methods=["GET", "POST"]
)
def edit_exam_form(exam_id):
    if not valid_exam_id(exam_id):
        return exam_not_found()

    exam = get_exam_by_id(
        exam_id,
        user_id=g.user["id"]
    )

    if exam is None:
        return exam_not_found()

    def show_form(error=None, status=200):
        return render_template(
            "edit_exam.html",
            exam=exam,
            error=error,
            form_action=url_for(
                "exams.edit_exam_form",
                exam_id=exam_id
            ),
            cancel_url="/study-data",
            csrf_token=exam_form_token()
        ), status

    if request.method == "GET":
        return show_form()

    try:
        title = required_text(request.form, "title")
        exam_date = validate_date(
            request.form.get("exam_date")
        )
    except (ValueError, KeyError):
        return show_form(
            "Please enter a valid exam title and date.",
            400
        )

    affected = update_exam(
        exam_id,
        title,
        exam_date,
        user_id=g.user["id"]
    )

    if affected == 0:
        return exam_not_found()

    return redirect("/study-data", code=303)


# =========================
# Exam Deletion Confirmation
# =========================

@exams_bp.route(
    "/exams/<int:exam_id>/delete",
    methods=["GET", "POST"]
)
def confirm_exam_deletion(exam_id):
    if not valid_exam_id(exam_id):
        return exam_not_found()

    exam = get_exam_by_id(
        exam_id,
        user_id=g.user["id"]
    )

    if exam is None:
        return exam_not_found()

    if request.method == "GET":
        return render_template(
            "confirm_delete_exam.html",
            exam=exam,
            csrf_token=exam_form_token()
        )

    affected = delete_exam(
        exam_id,
        user_id=g.user["id"]
    )

    if affected == 0:
        return exam_not_found()

    return redirect("/study-data", code=303)
