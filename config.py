
import os

from datetime import timedelta


class Config:

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)

    MAX_CONTENT_LENGTH = 1024 * 1024

    DEBUG = False


def configure_app(app, test_config=None):

    app.config.from_object(Config)

    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY"),
        SESSION_COOKIE_SECURE=(
            os.environ.get("APP_ENV", "").lower()
            == "production"
        )
    )

    if test_config is not None:
        app.config.update(test_config)

    if not app.config["SECRET_KEY"]:
        raise RuntimeError(
            "SECRET_KEY environment variable is required."
        )
