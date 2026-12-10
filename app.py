from flask import Flask, render_template, jsonify

from database.db import init_db
from database.operations import (
    get_subjects,
    get_upcoming_exams,
    get_study_sessions,
    complete_study_session,
    get_study_hours,
    get_session_statistics,
    get_course_progress
)

from routes.courses import courses_bp
from routes.lectures import lectures_bp
from routes.schedule import schedule_bp
from routes.study_data import study_data_bp
from routes.exams import exams_bp


app = Flask(__name__)

# Initialize database
init_db()

# Register blueprints
app.register_blueprint(courses_bp)
app.register_blueprint(lectures_bp)
app.register_blueprint(schedule_bp)
app.register_blueprint(study_data_bp)
app.register_blueprint(exams_bp)


@app.route("/")
@app.route("/dashboard")
def home():

    subjects = get_subjects()
    study_hours = get_study_hours()
    session_stats = get_session_statistics()
    course_progress = get_course_progress()
    exams = get_upcoming_exams()
    sessions = get_study_sessions()

    total_courses = len(subjects)
    upcoming_exams = len(exams)

    completed_sessions = sum(
        1 for session in sessions
        if session["is_completed"] == 1
    )

    total_sessions = len(sessions)

    if total_sessions > 0:
        progress = int((completed_sessions / total_sessions) * 100)
    else:
        progress = 0

    return render_template(
        "dashboard.html",
        total_courses=total_courses,
        upcoming_exams=upcoming_exams,
        completed_sessions=completed_sessions,
        progress=progress,
        sessions=sessions,
        study_hours=study_hours,
        session_stats=session_stats,
        course_progress=course_progress
    )


@app.route("/complete-session/<int:session_id>", methods=["POST"])
def complete_session(session_id):

    sessions = get_study_sessions()

    session_exists = any(
        session["id"] == session_id
        for session in sessions
    )

    if not session_exists:
        return jsonify({
            "success": False,
            "message": "Session not found!"
        }), 404

    complete_study_session(session_id)

    return jsonify({
        "success": True,
        "message": "Session completed successfully!"
    })


if __name__ == "__main__":
    app.run(debug=True)