
from database.errors import INTEGRITY_ERRORS

from flask import (
    Blueprint, render_template,
    request, redirect, url_for, g
)

from database.operations import (
    get_subjects,
    add_subject,
    update_subject,
    delete_subject
)

courses_bp = Blueprint("courses", __name__)


@courses_bp.route("/courses")
def show_courses():

    user_id = g.user["id"]

    courses = get_subjects(user_id=user_id)

    return render_template(
        "courses.html",
        courses=courses
    )


@courses_bp.route("/courses/add", methods=["GET", "POST"])
def create_course():

    user_id = g.user["id"]

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        code = request.form.get("code", "").strip().upper()

        if not name or not code:
            return render_template(
                "add_course.html",
                error="All fields are required."
            ), 400

        try:
            add_subject(
                name,
                code,
                user_id=user_id
            )

        except INTEGRITY_ERRORS:
            return render_template(
                "add_course.html",
                error="Course code already exists."
            ), 400

        return redirect(url_for("courses.show_courses"))

    return render_template("add_course.html")


@courses_bp.route("/courses/edit/<int:course_id>", methods=["GET", "POST"])
def edit_course(course_id):

    user_id = g.user["id"]

    courses = get_subjects(user_id=user_id)

    course = next(
        (c for c in courses if c["id"] == course_id),
        None
    )

    if course is None:
        return "Course not found.", 404

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        code = request.form.get("code", "").strip().upper()

        if not name or not code:
            return render_template(
                "edit_course.html",
                course=course,
                error="All fields are required."
            ), 400

        try:
            update_subject(
                course_id,
                name,
                code,
                user_id=user_id
            )

        except INTEGRITY_ERRORS:
            return render_template(
                "edit_course.html",
                course=course,
                error="Course code already exists."
            ), 400

        return redirect(url_for("courses.show_courses"))

    return render_template(
        "edit_course.html",
        course=course
    )


@courses_bp.route("/courses/delete/<int:course_id>", methods=["POST"])
def delete_course(course_id):

    user_id = g.user["id"]

    courses = get_subjects(user_id=user_id)

    course = next(
        (c for c in courses if c["id"] == course_id),
        None
    )

    if course is None:
        return "Course not found.", 404

    try:
        delete_subject(
            course_id,
            user_id=user_id
        )

    except INTEGRITY_ERRORS:
        return render_template(
            "courses.html",
            courses=get_subjects(user_id=user_id),
            error="Cannot delete a course with related lectures or exams."
        ), 400

    return redirect(url_for("courses.show_courses"))
