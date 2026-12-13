from functools import wraps
from secrets import compare_digest
from flask import (
    session,
    redirect,
    request,
    jsonify, 
    abort,
    url_for,
    g
)

from database.operations import get_user_by_id


def login_required(view):

    @wraps(view)
    def wrapped_view(*args, **kwargs):

        user_id = session.get("user_id")

        if type(user_id) is not int or user_id <= 0:
            session.clear()
            return redirect(url_for("auth.login"))

        user = get_user_by_id(user_id)

        if user is None:
            session.clear()
            return redirect(url_for("auth.login"))

        g.user = user

        return view(*args, **kwargs)

    return wrapped_view
def protect_application(app):

    public_endpoints = {
        "auth.login",
        "auth.register",
        "static"
    }

    @app.before_request
    def require_authenticated_user():

        if request.endpoint is None:
            return None

        if request.endpoint in public_endpoints:
            return None

        user_id = session.get("user_id")

        if type(user_id) is not int or user_id <= 0:

            session.clear()

            if request.is_json:
                return jsonify({
                    "success": False,
                    "message": "Authentication required."
                }), 401

            return redirect(url_for("auth.login"))

        user = get_user_by_id(user_id)

        if user is None:

            session.clear()

            if request.is_json:
                return jsonify({
                    "success": False,
                    "message": "Invalid session."
                }), 401

            return redirect(url_for("auth.login"))

        g.user = user

        if request.method in {
            "POST", "PUT", "PATCH", "DELETE"
        }:

            stored_token = session.get("csrf_token")

            submitted_token = (
                request.headers.get("X-CSRF-Token")
                or request.form.get("csrf_token", "")
            )

            if not stored_token or not compare_digest(
                submitted_token.encode("utf-8"),
                stored_token.encode("utf-8")
            ):
                abort(400)

        return None