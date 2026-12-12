from flask import (
    Blueprint,
    render_template,
    request,
    session,
    redirect,
    url_for,
    abort
)

from secrets import token_urlsafe, compare_digest

from services.auth_service import (
    register_user,
    authenticate_user
)

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    errors = {}
    form_data = {
        "username": "",
        "email": ""
    }

    if "csrf_token" not in session:
        session["csrf_token"] = token_urlsafe(32)

    if request.method == "POST":

        submitted_token = request.form.get(
            "csrf_token", ""
        )

        if not compare_digest(
            submitted_token.encode("utf-8"),
            session["csrf_token"].encode("utf-8")
         ):
            abort(400)

        form_data["username"] = request.form.get(
            "username", ""
        ).strip()

        form_data["email"] = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        confirm_password = request.form.get(
            "confirm_password", ""
        )

        user_id, errors = register_user(
            form_data["username"],
            form_data["email"],
            password,
            confirm_password
        )

        if user_id is not None:
            session.pop("csrf_token", None)

            return redirect(
                url_for("auth.register", success=1)
            )

    return render_template(
        "register.html",
        errors=errors,
        form_data=form_data,
        csrf_token=session["csrf_token"],
        success=request.args.get("success") == "1"
    )




@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    errors = {}
    form_data = {
        "email": ""
    }

    if "csrf_token" not in session:
        session["csrf_token"] = token_urlsafe(32)

    if request.method == "POST":

        submitted_token = request.form.get(
            "csrf_token", ""
        )

        if not compare_digest(
            submitted_token.encode("utf-8"),
            session["csrf_token"].encode("utf-8")
        ):
            abort(400)

        form_data["email"] = request.form.get(
            "email", ""
        ).strip().lower()

        password = request.form.get(
            "password", ""
        )

        user_id, errors = authenticate_user(
            form_data["email"],
            password
        )

        if user_id is not None:

            session.clear()

            session.permanent = True
            session["user_id"] = user_id
            session["csrf_token"] = token_urlsafe(32)

            return redirect(url_for("home"))

    return render_template(
        "login.html",
        errors=errors,
        form_data=form_data,
        csrf_token=session["csrf_token"]
    )


@auth_bp.route("/logout", methods=["POST"])
def logout():

    submitted_token = request.form.get(
        "csrf_token", ""
    )

    stored_token = session.get("csrf_token")

    if not stored_token or not compare_digest(
        submitted_token.encode("utf-8"),
        stored_token.encode("utf-8")
    ):
        abort(400)

    session.clear()

    return redirect(url_for("auth.login"))