
import sqlite3

from flask import (
    Blueprint, render_template,
    request, redirect, url_for
)

from database.operations import get_subjects, add_subject

courses_bp = Blueprint("courses", __name__)


@courses_bp.route("/courses")
def show_courses():
    courses = get_subjects()

    return render_template(
        "courses.html",
        courses=courses
    )


@courses_bp.route("/courses/add", methods=["GET", "POST"])
def create_course():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        code = request.form.get("code", "").strip().upper()

        if not name or not code:
            return render_template(
                "add_course.html",
                error="All fields are required."
            ), 400

        try:
            add_subject(name, code)

        except sqlite3.IntegrityError:
            return render_template(
                "add_course.html",
                error="Course code already exists."
            ), 400

        return redirect(url_for("courses.show_courses"))

    return render_template("add_course.html")
