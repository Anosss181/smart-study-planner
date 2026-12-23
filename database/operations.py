
from contextlib import closing
from datetime import date

from database.db import get_connection


# =========================
# Database Helpers
# =========================

def _validate_inserted_id(inserted_id):
    if type(inserted_id) is not int or inserted_id <= 0:
        raise ValueError("Could not determine inserted record ID.")

    return inserted_id


def execute_write(query, params=()):
    with closing(get_connection()) as conn:
        with conn:
            if getattr(conn, "is_postgres", False):
                query = query.rstrip().rstrip(";") + " RETURNING id"
                cursor = conn.execute(query, params)
                row = cursor.fetchone()

                if row is None:
                    raise ValueError("Could not determine inserted record ID.")

                return _validate_inserted_id(row["id"])

            cursor = conn.execute(query, params)
            return _validate_inserted_id(cursor.lastrowid)


def execute_read(query, params=()):
    with closing(get_connection()) as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]


def execute_update(query, params=()):
    with closing(get_connection()) as conn:
        with conn:
            cursor = conn.execute(query, params)
            return cursor.rowcount


def validate_user_id(user_id):
    if type(user_id) is not int or user_id <= 0:
        raise ValueError("Invalid user ID.")

    return user_id


def execute_owned_insert(query, params=()):
    with closing(get_connection()) as conn:
        with conn:
            if getattr(conn, "is_postgres", False):
                query = query.rstrip().rstrip(";") + " RETURNING id"
                cursor = conn.execute(query, params)

                if cursor.rowcount != 1:
                    raise ValueError(
                        "Record not found or access denied."
                    )

                row = cursor.fetchone()

                if row is None:
                    raise ValueError("Could not determine inserted record ID.")

                return _validate_inserted_id(row["id"])

            cursor = conn.execute(query, params)

            if cursor.rowcount != 1:
                raise ValueError(
                    "Record not found or access denied."
                )

            return _validate_inserted_id(cursor.lastrowid)


# =========================
# User Management
# =========================

def add_user(username, email, password_hash):
    username = username.strip()
    email = email.strip().lower()

    if not username or not email or not password_hash:
        raise ValueError("All user fields are required.")

    with closing(get_connection()) as conn:
        with conn:
            if getattr(conn, "is_postgres", False):
                cursor = conn.execute(
                    """INSERT INTO users
                       (username, email, password_hash)
                       VALUES (?, ?, ?)
                       RETURNING id""",
                    (username, email, password_hash)
                )
                row = cursor.fetchone()

                if row is None:
                    raise ValueError("Could not determine inserted user ID.")

                user_id = _validate_inserted_id(row["id"])

            else:
                cursor = conn.execute(
                    """INSERT INTO users
                       (username, email, password_hash)
                       VALUES (?, ?, ?)""",
                    (username, email, password_hash)
                )
                user_id = _validate_inserted_id(cursor.lastrowid)

            conn.execute(
                """INSERT INTO user_preferences
                   (user_id, session_duration, break_duration)
                   VALUES (?, 60, 10)""",
                (user_id,)
            )

            return user_id


def get_user_by_id(user_id):
    validate_user_id(user_id)

    users = execute_read(
        """SELECT id, username, email
           FROM users
           WHERE id = ?""",
        (user_id,)
    )

    return users[0] if users else None


def get_user_by_email(email):
    users = execute_read(
        """SELECT id, username, email, password_hash
           FROM users
           WHERE email = ?""",
        (email.strip().lower(),)
    )

    return users[0] if users else None


# =========================
# User Preferences
# =========================

def get_user_preferences(*, user_id):
    validate_user_id(user_id)

    preferences = execute_read(
        """SELECT session_duration, break_duration
           FROM user_preferences
           WHERE user_id = ?""",
        (user_id,)
    )

    if preferences:
        return preferences[0]

    return {
        "session_duration": 60,
        "break_duration": 10
    }


def update_user_preferences(
    session_duration,
    break_duration,
    *,
    user_id
):
    validate_user_id(user_id)

    if (
        type(session_duration) is not int
        or not 15 <= session_duration <= 180
    ):
        raise ValueError("Session duration must be between 15 and 180.")

    if (
        type(break_duration) is not int
        or not 0 <= break_duration <= 60
    ):
        raise ValueError("Break duration must be between 0 and 60.")

    with closing(get_connection()) as conn:
        with conn:
            cursor = conn.execute(
                """UPDATE user_preferences
                   SET session_duration = ?,
                       break_duration = ?
                   WHERE user_id = ?""",
                (session_duration, break_duration, user_id)
            )

            if cursor.rowcount == 0:
                raise ValueError("User preferences not found.")

    return get_user_preferences(user_id=user_id)


# =========================
# Subject Management
# =========================

def add_subject(name, code=None, *, user_id):
    validate_user_id(user_id)

    return execute_write(
        """INSERT INTO subjects
           (user_id, name, code)
           VALUES (?, ?, ?)""",
        (user_id, name, code)
    )


def get_subjects(*, user_id):
    validate_user_id(user_id)

    return execute_read(
        """SELECT * FROM subjects
           WHERE user_id = ?
           ORDER BY name""",
        (user_id,)
    )


def update_subject(subject_id, name, code=None, *, user_id):
    validate_user_id(user_id)

    return execute_update(
        """UPDATE subjects
           SET name = ?, code = ?
           WHERE id = ? AND user_id = ?""",
        (name, code, subject_id, user_id)
    )


def delete_subject(subject_id, *, user_id):
    validate_user_id(user_id)

    return execute_update(
        """DELETE FROM subjects
           WHERE id = ? AND user_id = ?""",
        (subject_id, user_id)
    )


# =========================
# Lecture Management
# =========================

def _execute_lecture_update(query, params=()):
    return execute_update(query, params)


def add_lecture(subject_id, title, duration, *, user_id):
    validate_user_id(user_id)

    return execute_owned_insert(
        """INSERT INTO lectures
           (subject_id, title, duration)
           SELECT id, ?, ?
           FROM subjects
           WHERE id = ? AND user_id = ?""",
        (title, duration, subject_id, user_id)
    )


def get_lectures(*, user_id):
    validate_user_id(user_id)

    return execute_read(
        """SELECT lectures.*, subjects.name AS subject_name
           FROM lectures
           JOIN subjects
               ON lectures.subject_id = subjects.id
           WHERE subjects.user_id = ?
           ORDER BY lectures.id""",
        (user_id,)
    )


def get_lectures_by_subject(subject_id, *, user_id):
    validate_user_id(user_id)

    return execute_read(
        """SELECT lectures.*
           FROM lectures
           JOIN subjects
               ON lectures.subject_id = subjects.id
           WHERE lectures.subject_id = ?
               AND subjects.user_id = ?
           ORDER BY lectures.id""",
        (subject_id, user_id)
    )


def get_lecture_by_id(lecture_id, *, user_id):
    validate_user_id(user_id)

    if type(lecture_id) is not int or not 0 < lecture_id <= 9223372036854775807:
        raise ValueError("Invalid lecture ID.")

    lectures = execute_read(
        """SELECT lectures.*, subjects.name AS subject_name
           FROM lectures
           JOIN subjects
               ON lectures.subject_id = subjects.id
           WHERE lectures.id = ?
               AND subjects.user_id = ?""",
        (lecture_id, user_id)
    )

    return lectures[0] if lectures else None


def update_lecture(lecture_id, title, duration, *, user_id):
    validate_user_id(user_id)

    if type(lecture_id) is not int or not 0 < lecture_id <= 2**63 - 1:
        raise ValueError("Invalid lecture ID.")

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Invalid lecture title.")

    if type(duration) is not int or not 0 < duration <= 2**63 - 1:
        raise ValueError("Invalid lecture duration.")

    title = title.strip()

    return _execute_lecture_update(
        """UPDATE lectures
           SET title = ?, duration = ?
           WHERE id = ?
               AND subject_id IN (
                   SELECT id FROM subjects
                   WHERE user_id = ?
               )""",
        (title, duration, lecture_id, user_id)
    )


def complete_lecture(lecture_id, *, user_id):
    validate_user_id(user_id)

    return _execute_lecture_update(
        """UPDATE lectures
           SET is_completed = 1
           WHERE id = ?
               AND subject_id IN (
                   SELECT id FROM subjects
                   WHERE user_id = ?
               )""",
        (lecture_id, user_id)
    )


class LectureHasStudySessionsError(ValueError):
    """Raised when a lecture has linked study sessions."""


def delete_lecture(lecture_id, *, user_id):
    validate_user_id(user_id)

    if type(lecture_id) is not int or not 0 < lecture_id <= 9223372036854775807:
        raise ValueError("Invalid lecture ID.")

    with closing(get_connection()) as conn:
        with conn:
            if not getattr(conn, "is_postgres", False):
                conn.execute("BEGIN IMMEDIATE")

                lecture_query = """
                    SELECT lectures.id
                    FROM lectures
                    JOIN subjects
                        ON lectures.subject_id = subjects.id
                    WHERE lectures.id = ?
                        AND subjects.user_id = ?
                """
            else:
                lecture_query = """
                    SELECT lectures.id
                    FROM lectures
                    JOIN subjects
                        ON lectures.subject_id = subjects.id
                    WHERE lectures.id = ?
                        AND subjects.user_id = ?
                    FOR UPDATE OF lectures
                """

            lecture = conn.execute(
                lecture_query,
                (lecture_id, user_id)
            ).fetchone()

            if lecture is None:
                return 0

            linked_session = conn.execute(
                """SELECT 1
                   FROM study_sessions
                   WHERE lecture_id = ?
                   LIMIT 1""",
                (lecture_id,)
            ).fetchone()

            if linked_session is not None:
                raise LectureHasStudySessionsError(
                    "Cannot delete a lecture with linked study sessions."
                )

            cursor = conn.execute(
                """DELETE FROM lectures
                   WHERE id = ?
                       AND subject_id IN (
                           SELECT id FROM subjects
                           WHERE user_id = ?
                       )""",
                (lecture_id, user_id)
            )

            return cursor.rowcount


# =========================
# Exam Management
# =========================

def _execute_exam_update(query, params=()):
    return execute_update(query, params)


def add_exam(subject_id, title, exam_date, *, user_id):
    validate_user_id(user_id)

    return execute_owned_insert(
        """INSERT INTO exams
           (subject_id, title, exam_date)
           SELECT id, ?, ?
           FROM subjects
           WHERE id = ? AND user_id = ?""",
        (title, exam_date, subject_id, user_id)
    )


def get_exams(*, user_id):
    validate_user_id(user_id)

    return execute_read(
        """SELECT exams.*, subjects.name AS subject_name
           FROM exams
           JOIN subjects
               ON exams.subject_id = subjects.id
           WHERE subjects.user_id = ?
           ORDER BY exams.exam_date""",
        (user_id,)
    )


def get_upcoming_exams(*, user_id):
    validate_user_id(user_id)

    today = date.today().isoformat()

    return execute_read(
        """SELECT exams.*, subjects.name AS subject_name
           FROM exams
           JOIN subjects
               ON exams.subject_id = subjects.id
           WHERE subjects.user_id = ?
               AND exam_date >= ?
           ORDER BY exams.exam_date""",
        (user_id, today)
    )


def _validate_exam_identity(exam_id, user_id):
    validate_user_id(user_id)

    if user_id > 9223372036854775807:
        raise ValueError("Invalid user ID.")

    if (
        type(exam_id) is not int
        or not 0 < exam_id <= 9223372036854775807
    ):
        raise ValueError("Invalid exam ID.")


def get_exam_by_id(exam_id, *, user_id):
    _validate_exam_identity(exam_id, user_id)

    exams = execute_read(
        """SELECT exams.*, subjects.name AS subject_name
           FROM exams
           JOIN subjects
               ON exams.subject_id = subjects.id
           WHERE exams.id = ?
               AND subjects.user_id = ?""",
        (exam_id, user_id)
    )

    return exams[0] if exams else None


def update_exam(exam_id, title, exam_date, *, user_id):
    _validate_exam_identity(exam_id, user_id)

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Exam title is required.")

    title = title.strip()

    if not isinstance(exam_date, str):
        raise ValueError("Invalid exam date.")

    try:
        parsed_date = date.fromisoformat(exam_date)
    except ValueError:
        raise ValueError("Invalid exam date.") from None

    if parsed_date.isoformat() != exam_date:
        raise ValueError("Exam date must use YYYY-MM-DD.")

    return _execute_exam_update(
        """UPDATE exams
           SET title = ?, exam_date = ?
           WHERE id = ?
               AND subject_id IN (
                   SELECT id FROM subjects
                   WHERE user_id = ?
               )""",
        (title, exam_date, exam_id, user_id)
    )


def delete_exam(exam_id, *, user_id):
    _validate_exam_identity(exam_id, user_id)

    return _execute_exam_update(
        """DELETE FROM exams
           WHERE id = ?
               AND subject_id IN (
                   SELECT id FROM subjects
                   WHERE user_id = ?
               )""",
        (exam_id, user_id)
    )


# =========================
# Availability Management
# =========================

def add_availability(study_date, start_time, end_time, *, user_id):
    validate_user_id(user_id)

    return execute_write(
        """INSERT INTO availability
           (user_id, study_date, start_time, end_time)
           VALUES (?, ?, ?, ?)""",
        (user_id, study_date, start_time, end_time)
    )


def get_availability(*, user_id):
    validate_user_id(user_id)

    return execute_read(
        """SELECT * FROM availability
           WHERE user_id = ?
           ORDER BY study_date, start_time""",
        (user_id,)
    )


def delete_availability(availability_id, *, user_id):
    validate_user_id(user_id)

    return execute_update(
        """DELETE FROM availability
           WHERE id = ? AND user_id = ?""",
        (availability_id, user_id)
    )


# =========================
# Weekly Availability Management
# =========================

def replace_weekly_availability(availability_list, *, user_id):
    validate_user_id(user_id)

    with closing(get_connection()) as conn:
        with conn:
            owner = conn.execute(
                "SELECT id FROM users WHERE id = ?",
                (user_id,)
            ).fetchone()

            if owner is None:
                raise ValueError("User not found.")

            conn.execute(
                """DELETE FROM weekly_availability
                   WHERE user_id = ?""",
                (user_id,)
            )

            conn.executemany(
                """INSERT INTO weekly_availability
                   (user_id, day, start_time, end_time)
                   VALUES (?, ?, ?, ?)""",
                [
                    (
                        user_id,
                        item["day"],
                        item["start_time"],
                        item["end_time"]
                    )
                    for item in availability_list
                ]
            )


def get_weekly_availability(*, user_id):
    validate_user_id(user_id)

    return execute_read(
        """SELECT * FROM weekly_availability
           WHERE user_id = ?
           ORDER BY
               CASE day
                   WHEN 'Sunday' THEN 1
                   WHEN 'Monday' THEN 2
                   WHEN 'Tuesday' THEN 3
                   WHEN 'Wednesday' THEN 4
                   WHEN 'Thursday' THEN 5
                   WHEN 'Friday' THEN 6
                   WHEN 'Saturday' THEN 7
               END""",
        (user_id,)
    )


def add_availability_exception(
    exception_date,
    exception_type,
    start_time=None,
    end_time=None,
    *,
    user_id
):
    validate_user_id(user_id)

    return execute_write(
        """INSERT INTO availability_exceptions
           (
               user_id,
               exception_date,
               exception_type,
               start_time,
               end_time
           )
           VALUES (?, ?, ?, ?, ?)""",
        (
            user_id,
            exception_date,
            exception_type,
            start_time,
            end_time
        )
    )


def get_availability_exceptions(*, user_id):
    validate_user_id(user_id)

    return execute_read(
        """SELECT * FROM availability_exceptions
           WHERE user_id = ?
           ORDER BY exception_date""",
        (user_id,)
    )


def update_availability_exception(
    exception_id,
    exception_type,
    start_time=None,
    end_time=None,
    *,
    user_id
):
    validate_user_id(user_id)

    return execute_update(
        """UPDATE availability_exceptions
           SET exception_type = ?,
               start_time = ?,
               end_time = ?
           WHERE id = ? AND user_id = ?""",
        (
            exception_type,
            start_time,
            end_time,
            exception_id,
            user_id
        )
    )


def delete_availability_exception(exception_id, *, user_id):
    validate_user_id(user_id)

    return execute_update(
        """DELETE FROM availability_exceptions
           WHERE id = ? AND user_id = ?""",
        (exception_id, user_id)
    )


# =========================
# Study Session Management
# =========================

def add_study_session(
    lecture_id,
    study_date,
    start_time,
    end_time,
    *,
    user_id
):
    validate_user_id(user_id)

    return execute_owned_insert(
        """INSERT INTO study_sessions
           (lecture_id, study_date, start_time, end_time)
           SELECT lectures.id, ?, ?, ?
           FROM lectures
           JOIN subjects
               ON lectures.subject_id = subjects.id
           WHERE lectures.id = ?
               AND subjects.user_id = ?""",
        (
            study_date,
            start_time,
            end_time,
            lecture_id,
            user_id
        )
    )


def get_study_sessions(*, user_id):
    validate_user_id(user_id)

    return execute_read(
        """SELECT study_sessions.*,
                  lectures.title AS lecture_title,
                  subjects.name AS subject_name
           FROM study_sessions
           JOIN lectures
               ON study_sessions.lecture_id = lectures.id
           JOIN subjects
               ON lectures.subject_id = subjects.id
           WHERE subjects.user_id = ?
           ORDER BY study_date, start_time""",
        (user_id,)
    )


def complete_study_session(session_id, *, user_id):
    validate_user_id(user_id)

    return execute_update(
        """UPDATE study_sessions
           SET is_completed = 1
           WHERE id = ?
               AND lecture_id IN (
                   SELECT lectures.id
                   FROM lectures
                   JOIN subjects
                       ON lectures.subject_id = subjects.id
                   WHERE subjects.user_id = ?
               )""",
        (session_id, user_id)
    )


def delete_study_session(session_id, *, user_id):
    validate_user_id(user_id)

    return execute_update(
        """DELETE FROM study_sessions
           WHERE id = ?
               AND lecture_id IN (
                   SELECT lectures.id
                   FROM lectures
                   JOIN subjects
                       ON lectures.subject_id = subjects.id
                   WHERE subjects.user_id = ?
               )""",
        (session_id, user_id)
    )


def replace_incomplete_study_sessions(sessions, *, user_id):
    validate_user_id(user_id)

    if not isinstance(sessions, list):
        raise ValueError("Sessions must be provided as a list.")

    with closing(get_connection()) as conn:
        if getattr(conn, "is_postgres", False):
            with conn:
                conn.execute(
                    """DELETE FROM study_sessions
                       WHERE is_completed = 0
                         AND lecture_id IN (
                             SELECT lectures.id
                             FROM lectures
                             JOIN subjects
                                 ON lectures.subject_id = subjects.id
                             WHERE subjects.user_id = ?
                         )""",
                    (user_id,)
                )

                inserted_count = 0

                for session in sessions:
                    cursor = conn.execute(
                        """INSERT INTO study_sessions
                            (lecture_id, study_date, start_time, end_time)
                           SELECT lectures.id, ?, ?, ?
                           FROM lectures
                           JOIN subjects
                               ON lectures.subject_id = subjects.id
                           WHERE lectures.id = ?
                             AND subjects.user_id = ?
                           RETURNING id""",
                        (
                            session["study_date"],
                            session["start_time"],
                            session["end_time"],
                            session["lecture_id"],
                            user_id
                        )
                    )

                    if cursor.fetchone() is None:
                        raise ValueError(
                            "Lecture not found or access denied."
                        )

                    inserted_count += 1

                return inserted_count

        conn.execute("BEGIN IMMEDIATE")

        try:
            conn.execute(
                """DELETE FROM study_sessions
                   WHERE is_completed = 0
                     AND lecture_id IN (
                         SELECT lectures.id
                         FROM lectures
                         JOIN subjects
                             ON lectures.subject_id = subjects.id
                         WHERE subjects.user_id = ?
                     )""",
                (user_id,)
            )

            inserted_count = 0

            for session in sessions:
                cursor = conn.execute(
                    """INSERT INTO study_sessions
                        (lecture_id, study_date, start_time, end_time)
                       SELECT lectures.id, ?, ?, ?
                       FROM lectures
                       JOIN subjects
                           ON lectures.subject_id = subjects.id
                       WHERE lectures.id = ?
                         AND subjects.user_id = ?""",
                    (
                        session["study_date"],
                        session["start_time"],
                        session["end_time"],
                        session["lecture_id"],
                        user_id
                    )
                )

                if cursor.rowcount != 1:
                    raise ValueError(
                        "Lecture not found or access denied."
                    )

                inserted_count += 1

            conn.commit()
            return inserted_count

        except Exception:
            conn.rollback()
            raise


# =========================
# User-scoped Progress Analytics
# =========================

def get_study_hours(*, user_id):
    validate_user_id(user_id)

    if user_id > 9223372036854775807:
        raise ValueError("Invalid user ID.")

    sessions = execute_read(
        """
        SELECT
            COALESCE(SUM(
                (CAST(substr(study_sessions.end_time, 1, 2) AS INTEGER) * 60
                + CAST(substr(study_sessions.end_time, 4, 2) AS INTEGER))
                -
                (CAST(substr(study_sessions.start_time, 1, 2) AS INTEGER) * 60
                + CAST(substr(study_sessions.start_time, 4, 2) AS INTEGER))
            ), 0) AS total_minutes,

            COALESCE(SUM(
                CASE WHEN study_sessions.is_completed = 1 THEN
                    (CAST(substr(study_sessions.end_time, 1, 2) AS INTEGER) * 60
                    + CAST(substr(study_sessions.end_time, 4, 2) AS INTEGER))
                    -
                    (CAST(substr(study_sessions.start_time, 1, 2) AS INTEGER) * 60
                    + CAST(substr(study_sessions.start_time, 4, 2) AS INTEGER))
                ELSE 0 END
            ), 0) AS completed_minutes

        FROM study_sessions
        JOIN lectures
            ON study_sessions.lecture_id = lectures.id
        JOIN subjects
            ON lectures.subject_id = subjects.id
        WHERE subjects.user_id = ?
        """,
        (user_id,)
    )

    total_minutes = sessions[0]["total_minutes"]
    completed_minutes = sessions[0]["completed_minutes"]

    return {
        "total_hours": round(total_minutes / 60, 2),
        "completed_hours": round(completed_minutes / 60, 2),
        "remaining_hours": round(
            (total_minutes - completed_minutes) / 60, 2
        )
    }


def get_session_statistics(*, user_id):
    validate_user_id(user_id)

    if user_id > 9223372036854775807:
        raise ValueError("Invalid user ID.")

    sessions = execute_read(
        """
        SELECT
            COUNT(*) AS total_sessions,
            COUNT(CASE WHEN study_sessions.is_completed = 1 THEN 1 END)
                AS completed_sessions,
            COUNT(CASE WHEN study_sessions.is_completed = 0 THEN 1 END)
                AS incomplete_sessions
        FROM study_sessions
        JOIN lectures
            ON study_sessions.lecture_id = lectures.id
        JOIN subjects
            ON lectures.subject_id = subjects.id
        WHERE subjects.user_id = ?
        """,
        (user_id,)
    )

    return {
        "total_sessions": sessions[0]["total_sessions"],
        "completed_sessions": sessions[0]["completed_sessions"],
        "incomplete_sessions": sessions[0]["incomplete_sessions"]
    }


def get_course_progress(*, user_id):
    validate_user_id(user_id)

    if user_id > 9223372036854775807:
        raise ValueError("Invalid user ID.")

    return execute_read(
        """
        SELECT
            subjects.id AS subject_id,
            subjects.name AS subject_name,
            COUNT(study_sessions.id) AS total_sessions,
            SUM(
                CASE WHEN study_sessions.is_completed = 1
                THEN 1 ELSE 0 END
            ) AS completed_sessions,
            CASE
                WHEN COUNT(study_sessions.id) = 0 THEN 0
                ELSE ROUND(
                    100.0 * SUM(
                        CASE WHEN study_sessions.is_completed = 1
                        THEN 1 ELSE 0 END
                    ) / COUNT(study_sessions.id),
                    2
                )
            END AS progress_percentage
        FROM subjects
        LEFT JOIN lectures
            ON subjects.id = lectures.subject_id
        LEFT JOIN study_sessions
            ON lectures.id = study_sessions.lecture_id
        WHERE subjects.user_id = ?
        GROUP BY subjects.id, subjects.name
        ORDER BY subjects.name
        """,
        (user_id,)
    )
