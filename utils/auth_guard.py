from functools import wraps

from flask import (
    session,
    redirect,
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
    