
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    g
)

from database.operations import (
    get_user_preferences,
    update_user_preferences
)


settings_bp = Blueprint("settings", __name__)


# =========================
# User Settings
# =========================

@settings_bp.route("/settings", methods=["GET", "POST"])
def user_settings():

    user_id = g.user["id"]

    if request.method == "POST":

        try:
            session_duration = int(
                request.form.get("session_duration", "")
            )

            break_duration = int(
                request.form.get("break_duration", "")
            )

            update_user_preferences(
                session_duration=session_duration,
                break_duration=break_duration,
                user_id=user_id
            )

            return redirect(url_for("settings.user_settings"))

        except (ValueError, TypeError):

            return render_template(
                "settings.html",
                preferences=get_user_preferences(user_id=user_id),
                error="Please enter valid session and break durations."
            ), 400

    return render_template(
        "settings.html",
        preferences=get_user_preferences(user_id=user_id),
        error=None
    )
