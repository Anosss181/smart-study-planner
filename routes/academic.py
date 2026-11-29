
import sqlite3
from datetime import date
from flask import Blueprint, request, jsonify

from database.operations import (
    add_subject,
    get_subjects,
    update_subject,
    delete_subject,
    add_lecture,
    get_lectures,
    get_lectures_by_subject,
    update_lecture,
    complete_lecture,
    delete_lecture,
    add_exam,
    get_exams,
    get_upcoming_exams,
    update_exam,
    delete_exam
)

academic_bp = Blueprint(
    "academic",
    __name__,
    url_prefix="/api"
)


# =========================
# Error Handling
# =========================

@academic_bp.errorhandler(sqlite3.IntegrityError)
def handle_database_error(error):
    return jsonify({
        "error": "Database constraint violation"
    }), 400


@academic_bp.errorhandler(ValueError)
@academic_bp.errorhandler(KeyError)
@academic_bp.errorhandler(TypeError)
def handle_invalid_data(error):
    return jsonify({
        "error": "Invalid or missing input data"
    }), 400


def get_request_data():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise ValueError("Invalid JSON data")

    return data


def required_text(data, key):
    value = data[key]

    if not isinstance(value, str) or not value.strip():
        raise ValueError("Invalid text")

    return value.strip()


def validate_date(value):
    parsed_date = date.fromisoformat(value)
    return parsed_date.isoformat()


# =========================
# Subject Routes
# =========================

@academic_bp.route("/subjects", methods=["GET"])
def list_subjects():
    return jsonify(get_subjects())


@academic_bp.route("/subjects", methods=["POST"])
def create_subject():
    data = get_request_data()

    subject_id = add_subject(
        required_text(data, "name"),
        data.get("code")
    )

    return jsonify({
        "message": "Subject added successfully",
        "id": subject_id
    }), 201


@academic_bp.route("/subjects/<int:subject_id>",
                   methods=["PUT"])
def edit_subject(subject_id):
    data = get_request_data()

    update_subject(
        subject_id,
        required_text(data, "name"),
        data.get("code")
    )

    return jsonify({
        "message": "Subject update processed"
    })


@academic_bp.route("/subjects/<int:subject_id>",
                   methods=["DELETE"])
def remove_subject(subject_id):
    delete_subject(subject_id)

    return jsonify({
        "message": "Subject deletion processed"
    })


# =========================
# Lecture Routes
# =========================

@academic_bp.route("/lectures", methods=["GET"])
def list_lectures():
    return jsonify(get_lectures())


@academic_bp.route("/lectures", methods=["POST"])
def create_lecture():
    data = get_request_data()

    lecture_id = add_lecture(
        int(data["subject_id"]),
        required_text(data, "title"),
        int(data["duration"])
    )

    return jsonify({
        "message": "Lecture added successfully",
        "id": lecture_id
    }), 201


@academic_bp.route("/subjects/<int:subject_id>/lectures",
                   methods=["GET"])
def subject_lectures(subject_id):
    return jsonify(
        get_lectures_by_subject(subject_id)
    )


@academic_bp.route("/lectures/<int:lecture_id>",
                   methods=["PUT"])
def edit_lecture(lecture_id):
    data = get_request_data()

    update_lecture(
        lecture_id,
        required_text(data, "title"),
        int(data["duration"])
    )

    return jsonify({
        "message": "Lecture update processed"
    })


@academic_bp.route("/lectures/<int:lecture_id>/complete",
                   methods=["PATCH"])
def mark_lecture_completed(lecture_id):
    complete_lecture(lecture_id)

    return jsonify({
        "message": "Lecture completion processed"
    })


@academic_bp.route("/lectures/<int:lecture_id>",
                   methods=["DELETE"])
def remove_lecture(lecture_id):
    delete_lecture(lecture_id)

    return jsonify({
        "message": "Lecture deletion processed"
    })


# =========================
# Exam Routes
# =========================

@academic_bp.route("/exams", methods=["GET"])
def list_exams():
    return jsonify(get_exams())


@academic_bp.route("/exams", methods=["POST"])
def create_exam():
    data = get_request_data()

    exam_id = add_exam(
        int(data["subject_id"]),
        required_text(data, "title"),
        validate_date(data["exam_date"])
    )

    return jsonify({
        "message": "Exam added successfully",
        "id": exam_id
    }), 201


@academic_bp.route("/exams/upcoming", methods=["GET"])
def upcoming_exams():
    return jsonify(get_upcoming_exams())


@academic_bp.route("/exams/<int:exam_id>",
                   methods=["PUT"])
def edit_exam(exam_id):
    data = get_request_data()

    update_exam(
        exam_id,
        required_text(data, "title"),
        validate_date(data["exam_date"])
    )

    return jsonify({
        "message": "Exam update processed"
    })


@academic_bp.route("/exams/<int:exam_id>",
                   methods=["DELETE"])
def remove_exam(exam_id):
    delete_exam(exam_id)

    return jsonify({
        "message": "Exam deletion processed"
    })
