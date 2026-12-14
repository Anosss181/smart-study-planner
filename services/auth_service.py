from database.errors import INTEGRITY_ERRORS

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database.operations import (
    add_user,
    get_user_by_email
)

from utils.auth_validation import (
    validate_registration,
    validate_login
)

def register_user(
    username,
    email,
    password,
    confirm_password
):
    username = username.strip()
    email = email.strip().lower()

    errors = validate_registration(
        username,
        email,
        password,
        confirm_password
    )

    if errors:
        return None, errors

    existing_user = get_user_by_email(email)

    if existing_user is not None:
        return None, {
            "email": "This email is already registered."
        }

    password_hash = generate_password_hash(password)

    try:
        user_id = add_user(
            username,
            email,
            password_hash
        )

    except INTEGRITY_ERRORS:
        if get_user_by_email(email) is not None:
            return None, {
                "email": "This email is already registered."
            }

        raise

    return user_id, {}


def authenticate_user(email, password):
    email = email.strip().lower()

    errors = validate_login(email, password)

    if errors:
        return None, errors

    user = get_user_by_email(email)

    if user is None or not check_password_hash(
        user["password_hash"], password
    ):
        return None, {
            "login": "Invalid email or password."
        }

    return user["id"], {}