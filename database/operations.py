from contextlib import closing
from database.db import get_connection


def execute_write(query, params=()):
    with closing(get_connection()) as conn:
        with conn:
            cursor = conn.execute(query, params)
            return cursor.lastrowid


def execute_read(query, params=()):
    with closing(get_connection()) as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]


# =========================
# Subject Management
# =========================

def add_subject(name, code=None):
    return execute_write(
        "INSERT INTO subjects (name, code) VALUES (?, ?)",
        (name, code)
    )


def get_subjects():
    return execute_read(
        "SELECT * FROM subjects ORDER BY name"
    )


def update_subject(subject_id, name, code=None):
    execute_write(
        "UPDATE subjects SET name = ?, code = ? WHERE id = ?",
        (name, code, subject_id)
    )


def delete_subject(subject_id):
    execute_write(
        "DELETE FROM subjects WHERE id = ?",
        (subject_id,)
    )


# =========================
# Lecture Management
# =========================

def _execute_lecture_update(query, params=()):
    with closing(get_connection()) as conn:
        with conn:
            cursor = conn.execute(query, params)
            return cursor.rowcount


def add_lecture(subject_id, title, duration):
    return execute_write(
        """INSERT INTO lectures
           (subject_id, title, duration)
           VALUES (?, ?, ?)""",
        (subject_id, title, duration)
    )


def get_lectures():
    return execute_read(
        """SELECT lectures.*, subjects.name AS subject_name
           FROM lectures
           JOIN subjects ON lectures.subject_id = subjects.id
           ORDER BY lectures.id"""
    )


def get_lectures_by_subject(subject_id):
    return execute_read(
        """SELECT * FROM lectures
           WHERE subject_id = ?
           ORDER BY id""",
        (subject_id,)
    )


def update_lecture(lecture_id, title, duration):
    return _execute_lecture_update(
        """UPDATE lectures SET title = ?, duration = ?
           WHERE id = ?""",
        (title, duration, lecture_id)
    )


def complete_lecture(lecture_id):
    return _execute_lecture_update(
        "UPDATE lectures SET is_completed = 1 WHERE id = ?",
        (lecture_id,)
    )


def delete_lecture(lecture_id):
    return _execute_lecture_update(
        "DELETE FROM lectures WHERE id = ?",
        (lecture_id,)
    )


# =========================
# Exam Management
# =========================

def _execute_exam_update(query, params=()):
    with closing(get_connection()) as conn:
        with conn:
            cursor = conn.execute(query, params)
            return cursor.rowcount


def add_exam(subject_id, title, exam_date):
    return execute_write(
        """INSERT INTO exams
           (subject_id, title, exam_date)
           VALUES (?, ?, ?)""",
        (subject_id, title, exam_date)
    )


def get_exams():
    return execute_read(
        """SELECT exams.*, subjects.name AS subject_name
           FROM exams
           JOIN subjects ON exams.subject_id = subjects.id
           ORDER BY exams.exam_date"""
    )


def get_upcoming_exams():
    return execute_read(
        """SELECT exams.*, subjects.name AS subject_name
           FROM exams
           JOIN subjects ON exams.subject_id = subjects.id
           WHERE exam_date >= date('now', 'localtime')
           ORDER BY exams.exam_date"""
    )


def update_exam(exam_id, title, exam_date):
    return _execute_exam_update(
        """UPDATE exams SET title = ?, exam_date = ?
           WHERE id = ?""",
        (title, exam_date, exam_id)
    )


def delete_exam(exam_id):
    return _execute_exam_update(
        "DELETE FROM exams WHERE id = ?",
        (exam_id,)
    )


# =========================
# Availability Management
# =========================

def add_availability(study_date, start_time, end_time):
    return execute_write(
        """INSERT INTO availability
           (study_date, start_time, end_time)
           VALUES (?, ?, ?)""",
        (study_date, start_time, end_time)
    )


def get_availability():
    return execute_read(
        """SELECT * FROM availability
           ORDER BY study_date, start_time"""
    )


def delete_availability(availability_id):
    execute_write(
        "DELETE FROM availability WHERE id = ?",
        (availability_id,)
    )


# =========================
# Weekly Availability Management
# =========================

def replace_weekly_availability(availability_list):
    with closing(get_connection()) as conn:
        with conn:
            conn.execute("DELETE FROM weekly_availability")

            conn.executemany(
                """INSERT INTO weekly_availability
                   (day, start_time, end_time)
                   VALUES (?, ?, ?)""",
                [
                    (item["day"], item["start_time"], item["end_time"])
                    for item in availability_list
                ]
            )


def get_weekly_availability():
    return execute_read(
        """SELECT * FROM weekly_availability
           ORDER BY
               CASE day
                   WHEN 'Sunday' THEN 1
                   WHEN 'Monday' THEN 2
                   WHEN 'Tuesday' THEN 3
                   WHEN 'Wednesday' THEN 4
                   WHEN 'Thursday' THEN 5
                   WHEN 'Friday' THEN 6
                   WHEN 'Saturday' THEN 7
               END"""
    )


# =========================
# Study Session Management
# =========================

def add_study_session(lecture_id, study_date,
                      start_time, end_time):
    return execute_write(
        """INSERT INTO study_sessions
           (lecture_id, study_date, start_time, end_time)
           VALUES (?, ?, ?, ?)""",
        (lecture_id, study_date, start_time, end_time)
    )


def get_study_sessions():
    return execute_read(
        """SELECT study_sessions.*,
                  lectures.title AS lecture_title,
                  subjects.name AS subject_name
           FROM study_sessions
           JOIN lectures
               ON study_sessions.lecture_id = lectures.id
           JOIN subjects
               ON lectures.subject_id = subjects.id
           ORDER BY study_date, start_time"""
    )


def complete_study_session(session_id):
    execute_write(
        """UPDATE study_sessions SET is_completed = 1
           WHERE id = ?""",
        (session_id,)
    )


def delete_study_session(session_id):
    execute_write(
        "DELETE FROM study_sessions WHERE id = ?",
        (session_id,)
    )
def get_study_hours():
    sessions = execute_read(
        """
        SELECT
            COALESCE(SUM(
                (CAST(substr(end_time, 1, 2) AS INTEGER) * 60
                + CAST(substr(end_time, 4, 2) AS INTEGER))
                -
                (CAST(substr(start_time, 1, 2) AS INTEGER) * 60
                + CAST(substr(start_time, 4, 2) AS INTEGER))
            ), 0) AS total_minutes,

            COALESCE(SUM(
                CASE WHEN is_completed = 1 THEN
                    (CAST(substr(end_time, 1, 2) AS INTEGER) * 60
                    + CAST(substr(end_time, 4, 2) AS INTEGER))
                    -
                    (CAST(substr(start_time, 1, 2) AS INTEGER) * 60
                    + CAST(substr(start_time, 4, 2) AS INTEGER))
                ELSE 0 END
            ), 0) AS completed_minutes

        FROM study_sessions
        """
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

def get_session_statistics():
    sessions = execute_read(
        """
        SELECT
            COUNT(*) AS total_sessions,
            COUNT(CASE WHEN is_completed = 1 THEN 1 END)
                AS completed_sessions,
            COUNT(CASE WHEN is_completed = 0 THEN 1 END)
                AS incomplete_sessions
        FROM study_sessions
        """
    )

    return {
        "total_sessions": sessions[0]["total_sessions"],
        "completed_sessions": sessions[0]["completed_sessions"],
        "incomplete_sessions": sessions[0]["incomplete_sessions"]
    }

def get_course_progress():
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
        GROUP BY subjects.id, subjects.name
        ORDER BY subjects.name
        """
    )
