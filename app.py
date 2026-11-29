from flask import Flask, render_template
from database.db import init_db
from routes.academic import academic_bp
from routes.courses import courses_bp

app = Flask(__name__)

# Initialize SQLite database
init_db()

# Register Blueprints
app.register_blueprint(academic_bp)
app.register_blueprint(courses_bp)


@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)