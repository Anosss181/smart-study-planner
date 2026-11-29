
import sqlite3

from flask import Blueprint, request, jsonify

from database.operations import (
    add_lecture,
    get_lectures,
    get_lectures_by_subject,
    update_lecture,
    complete_lecture,
    delete_lecture,
    get_subjects
)

lectures_bp = Blueprint(
    "lectures",
    __name__,
    url_prefix="/api"
)


@lectures_bp.errorhandler(sqlite3.IntegrityError)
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
        for subject in get_subjects()
    )


@lectures_bp.route("/lectures", methods=["GET"])
def list_lectures():
    return jsonify(get_lectures())


@lectures_bp.route("/lectures", methods=["POST"])
def create_lecture():
    data = get_request_data()

    subject_id = positive_integer(data, "subject_id")
    title = required_text(data, "title")
    duration = positive_integer(data, "duration")

    if not subject_exists(subject_id):
        return jsonify({"error": "Subject not found"}), 404

    lecture_id = add_lecture(
        subject_id, title, duration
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

    return jsonify(get_lectures_by_subject(subject_id))


@lectures_bp.route(
    "/lectures/<int:lecture_id>",
    methods=["PUT"]
)
def edit_lecture(lecture_id):
    data = get_request_data()

    affected = update_lecture(
        lecture_id,
        required_text(data, "title"),
        positive_integer(data, "duration")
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
    affected = complete_lecture(lecture_id)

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
    affected = delete_lecture(lecture_id)

    if affected == 0:
        return jsonify({"error": "Lecture not found"}), 404

    return jsonify({
        "message": "Lecture deleted successfully"
    })
