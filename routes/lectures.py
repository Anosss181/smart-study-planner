
from database.errors import (
    SQLITE_INTEGRITY_ERROR,
    POSTGRES_INTEGRITY_ERROR
)

from secrets import compare_digest
from flask import Blueprint, request, jsonify, g, session

from database.operations import (
    add_lecture,
    get_lectures,
    get_lectures_by_subject,
    update_lecture,
    complete_lecture,
    delete_lecture,
    get_subjects,
    get_lecture_by_id,
    LectureHasStudySessionsError
)

lectures_bp = Blueprint(
    "lectures",
    __name__,
    url_prefix="/api"
)


@lectures_bp.before_request
def require_lecture_identity():
    user = getattr(g, "user", None)
    user_id = user.get("id") if isinstance(user, dict) else None

    if type(user_id) is not int or not 0 < user_id <= 2**63 - 1:
        return jsonify({"error": "Authentication required"}), 401

    if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        stored = session.get("csrf_token")
        supplied = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token", "")

        if not isinstance(stored, str) or not stored or not compare_digest(
            stored.encode("utf-8"), supplied.encode("utf-8")
        ):
            return jsonify({"error": "Invalid CSRF token"}), 400


@lectures_bp.errorhandler(LectureHasStudySessionsError)
def handle_linked_sessions(error):
    return jsonify({"error": str(error)}), 409


@lectures_bp.errorhandler(SQLITE_INTEGRITY_ERROR)
@lectures_bp.errorhandler(POSTGRES_INTEGRITY_ERROR)
def handle_database_error(error):
    return jsonify({
        "error": "Database constraint violation"
    }), 400


@lectures_bp.errorhandler(ValueError)
@lectures_bp.errorhandler(KeyError)
@lectures_bp.errorhandler(TypeError)
def handle_invalid_data(error):
    return jsonify({
        "error": "Invalid or missing input data"
    }), 400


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

    if type(value) is not int or value <= 0:
        raise ValueError("Invalid integer")

    if value > 9223372036854775807:
        raise ValueError("Integer exceeds SQLite limit")

    return value


def subject_exists(subject_id):
    return any(
        subject["id"] == subject_id
        for subject in get_subjects(user_id=g.user["id"])
    )


@lectures_bp.route("/lectures", methods=["GET"])
def list_lectures():
    return jsonify(get_lectures(user_id=g.user["id"]))


@lectures_bp.route("/lectures", methods=["POST"])
def create_lecture():
    data = get_request_data()

    subject_id = positive_integer(data, "subject_id")
    title = required_text(data, "title")
    duration = positive_integer(data, "duration")

    if not subject_exists(subject_id):
        return jsonify({"error": "Subject not found"}), 404

    lecture_id = add_lecture(
        subject_id, title, duration, user_id=g.user["id"]
    )

    return jsonify({
        "message": "Lecture added successfully",
        "id": lecture_id
    }), 201


@lectures_bp.route(
    "/subjects/<int:subject_id>/lectures",
    methods=["GET"]
)
def subject_lectures(subject_id):
    if not subject_exists(subject_id):
        return jsonify({"error": "Subject not found"}), 404

    return jsonify(get_lectures_by_subject(subject_id, user_id=g.user["id"]))


@lectures_bp.route(
    "/lectures/<int:lecture_id>",
    methods=["PUT"]
)
def edit_lecture(lecture_id):
    if not 0 < lecture_id <= 2**63 - 1:
        return jsonify({"error": "Lecture not found"}), 404

    data = get_request_data()

    affected = update_lecture(
        lecture_id,
        required_text(data, "title"),
        positive_integer(data, "duration"),
        user_id=g.user["id"]
    )

    if affected == 0:
        return jsonify({"error": "Lecture not found"}), 404

    return jsonify({
        "message": "Lecture updated successfully"
    })


@lectures_bp.route(
    "/lectures/<int:lecture_id>/complete",
    methods=["PATCH"]
)
def mark_lecture_completed(lecture_id):
    if not 0 < lecture_id <= 2**63 - 1:
        return jsonify({"error": "Lecture not found"}), 404

    affected = complete_lecture(lecture_id, user_id=g.user["id"])

    if affected == 0:
        return jsonify({"error": "Lecture not found"}), 404

    return jsonify({
        "message": "Lecture completed successfully"
    })


@lectures_bp.route(
    "/lectures/<int:lecture_id>",
    methods=["DELETE"]
)
def remove_lecture(lecture_id):
    if not 0 < lecture_id <= 2**63 - 1:
        return jsonify({"error": "Lecture not found"}), 404

    affected = delete_lecture(lecture_id, user_id=g.user["id"])

    if affected == 0:
        return jsonify({"error": "Lecture not found"}), 404

    return jsonify({
        "message": "Lecture deleted successfully"
    })


@lectures_bp.route("/lectures/<int:lecture_id>", methods=["GET"])
def lecture_details(lecture_id):
    if not 0 < lecture_id <= 2**63 - 1:
        return jsonify({"error": "Lecture not found"}), 404

    lecture = get_lecture_by_id(
        lecture_id, user_id=g.user["id"]
    )

    if lecture is None:
        return jsonify({"error": "Lecture not found"}), 404

    return jsonify(lecture)


# Lecture HTML forms

from flask import render_template, redirect, url_for, abort


def show_lecture_form(lecture, deleting=False, error=None, status=200):
    token = session.get("csrf_token")

    if not isinstance(token, str) or not token:
        abort(400)

    endpoint = (
        "lectures.confirm_lecture_deletion"
        if deleting else "lectures.edit_lecture_form"
    )

    return render_template(
        "lecture_form.html",
        lecture=lecture,
        deleting=deleting,
        error=error,
        csrf_token=token,
        form_action=url_for(endpoint, lecture_id=lecture["id"])
    ), status


@lectures_bp.route("/lectures/<int:lecture_id>/edit", methods=["GET", "POST"])
def edit_lecture_form(lecture_id):
    if not 0 < lecture_id <= 2**63 - 1:
        abort(404)

    lecture = get_lecture_by_id(
        lecture_id, user_id=g.user["id"]
    )

    if lecture is None:
        abort(404)

    if request.method != "POST":
        return show_lecture_form(lecture)

    try:
        title = required_text(request.form, "title")
        duration = int(request.form.get("duration", ""))

        if not 0 < duration <= 2**63 - 1:
            raise ValueError()

    except (ValueError, KeyError):
        return show_lecture_form(
            lecture, error="Enter a valid title and duration.", status=400
        )

    if not update_lecture(
        lecture_id, title, duration, user_id=g.user["id"]
    ):
        abort(404)

    return redirect("/study-data", code=303)


@lectures_bp.route("/lectures/<int:lecture_id>/delete", methods=["GET", "POST"])
def confirm_lecture_deletion(lecture_id):
    if not 0 < lecture_id <= 2**63 - 1:
        abort(404)

    lecture = get_lecture_by_id(
        lecture_id, user_id=g.user["id"]
    )

    if lecture is None:
        abort(404)

    if request.method != "POST":
        return show_lecture_form(lecture, deleting=True)

    try:
        affected = delete_lecture(
            lecture_id, user_id=g.user["id"]
        )
    except LectureHasStudySessionsError:
        return show_lecture_form(
            lecture,
            deleting=True,
            error="Cannot delete a lecture with linked study sessions.",
            status=409
        )

    if not affected:
        abort(404)

    return redirect("/study-data", code=303)
