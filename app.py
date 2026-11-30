
from flask import Flask, render_template

from routes.courses import courses_bp
from routes.lectures import lectures_bp
from routes.schedule import schedule_bp
from routes.study_data import study_data_bp
from database.db import init_db
from routes.exams import exams_bp

app = Flask(__name__)

init_db()

app.register_blueprint(courses_bp)
app.register_blueprint(lectures_bp)
app.register_blueprint(schedule_bp)
app.register_blueprint(study_data_bp)
app.register_blueprint(exams_bp)


@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)

