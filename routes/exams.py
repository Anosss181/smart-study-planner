
import sqlite3
from datetime import date

from flask import Blueprint, request, jsonify

from database.operations import (
    add_exam,
    get_exams,
    get_upcoming_exams,
    update_exam,
    delete_exam,
    get_subjects
)


exams_bp = Blueprint(
    "exams",
    __name__,
    url_prefix="/api"
)


# =========================
# Error Handling
# =========================

@exams_bp.errorhandler(sqlite3.IntegrityError)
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

    if type(value) is not int or value <= 0:
        raise ValueError("Invalid integer")

    if value > 9223372036854775807:
        raise ValueError("Integer exceeds SQLite limit")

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
        for subject in get_subjects()
    )


# =========================
# Exam Routes
# =========================

@exams_bp.route("/exams", methods=["GET"])
def list_exams():
    return jsonify(get_exams())


@exams_bp.route("/exams", methods=["POST"])
def create_exam():
    data = get_request_data()

    subject_id = positive_integer(data, "subject_id")
    title = required_text(data, "title")
    exam_date = validate_date(data["exam_date"])

    if not subject_exists(subject_id):
        return jsonify({
            "error": "Subject not found"
        }), 404

    exam_id = add_exam(
        subject_id,
        title,
        exam_date
    )

    return jsonify({
        "message": "Exam added successfully",
        "id": exam_id
    }), 201


@exams_bp.route("/exams/upcoming", methods=["GET"])
def upcoming_exams():
    return jsonify(get_upcoming_exams())


@exams_bp.route(
    "/exams/<int:exam_id>",
    methods=["PUT"]
)
def edit_exam(exam_id):
    data = get_request_data()

    if exam_id > 9223372036854775807:
        return jsonify({"error": "Exam not found"}), 404

    affected = update_exam(
        exam_id,
        required_text(data, "title"),
        validate_date(data["exam_date"])
    )

    if affected == 0:
        return jsonify({
            "error": "Exam not found"
        }), 404

    return jsonify({
        "message": "Exam updated successfully"
    })


@exams_bp.route(
    "/exams/<int:exam_id>",
    methods=["DELETE"]
)
def remove_exam(exam_id):
    if exam_id > 9223372036854775807:
        return jsonify({"error": "Exam not found"}), 404

    affected = delete_exam(exam_id)

    if affected == 0:
        return jsonify({
            "error": "Exam not found"
        }), 404

    return jsonify({
        "message": "Exam deleted successfully"
    })
