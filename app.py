from flask import Flask, render_template
from routes.courses import courses_bp
from routes.lectures import lectures_bp
from routes.exams import exams_bp

app = Flask(__name__)

app.register_blueprint(courses_bp)
app.register_blueprint(lectures_bp)
app.register_blueprint(exams_bp)


@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
