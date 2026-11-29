
from flask import Blueprint, render_template

courses_bp = Blueprint("courses", __name__)


@courses_bp.route("/courses")
def show_courses():
    return render_template("courses.html")
