import re


def validate_registration(
    username,
    email,
    password,
    confirm_password
):
    errors = {}

    username = username.strip()
    email = email.strip().lower()

    if not username:
        errors["username"] = "Username is required."
    elif len(username) < 3:
        errors["username"] = (
            "Username must be at least 3 characters."
        )
    elif len(username) > 50:
        errors["username"] = (
            "Username must not exceed 50 characters."
        )

    if not email:
        errors["email"] = "Email is required."
    elif len(email) > 254 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", email
    ):
        errors["email"] = "Enter a valid email address."

    if not password:
        errors["password"] = "Password is required."
    elif len(password) < 15:
        errors["password"] = (
            "Password must be at least 15 characters."
        )
    elif len(password) > 128:
        errors["password"] = (
            "Password must not exceed 128 characters."
        )

    if not confirm_password:
        errors["confirm_password"] = (
            "Please confirm your password."
        )
    elif password != confirm_password:
        errors["confirm_password"] = (
            "Passwords do not match."
        )

    return errors




def validate_login(email, password):
    errors = {}

    email = email.strip().lower()

    if not email:
        errors["email"] = "Email is required."
    elif len(email) > 254 or not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", email
    ):
        errors["email"] = "Enter a valid email address."

    if not password:
        errors["password"] = "Password is required."
    elif len(password) > 128:
        errors["password"] = "Invalid password."

    return errors