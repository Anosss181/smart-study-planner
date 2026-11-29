
from flask import Flask, render_template
from database.db import init_db
from routes.academic import academic_bp

app = Flask(__name__)

# Initialize database
init_db()

# Register academic routes
app.register_blueprint(academic_bp)


@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
