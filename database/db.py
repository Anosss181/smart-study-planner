
import os
import sqlite3
from pathlib import Path

import psycopg
from psycopg.rows import dict_row


DB_PATH = Path(
    os.environ.get(
        "DB_PATH",
        Path(__file__).resolve().parent / "study_planner.db"
    )
)

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"
POSTGRES_SCHEMA_PATH = (
    Path(__file__).resolve().parent / "schema_postgresql.sql"
)

SCHEMA_VERSION = 3

LEGACY_TABLES = (
    "subjects",
    "lectures",
    "exams",
    "availability",
    "study_sessions",
    "weekly_availability"
)


class PostgresConnection:
    def __init__(self, connection):
        self.connection = connection

    @property
    def is_postgres(self):
        return True

    def execute(self, query, params=()):
        query = query.replace("?", "%s")
        return self.connection.execute(query, params)

    def executemany(self, query, params):
        query = query.replace("?", "%s")
        return self.connection.executemany(query, params)

    def commit(self):
        self.connection.commit()

    def rollback(self):
        self.connection.rollback()

    def close(self):
        self.connection.close()

    def __enter__(self):
        self.connection.__enter__()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return self.connection.__exit__(
            exc_type, exc_value, traceback
        )


def get_connection():
    database_url = os.environ.get("DATABASE_URL")

    if database_url:
        return PostgresConnection(
            psycopg.connect(
                database_url,
                row_factory=dict_row
            )
        )

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def get_tables(conn):
    rows = conn.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
    """).fetchall()

    return {row["name"] for row in rows}


def get_schema_version(conn):
    return conn.execute(
        "PRAGMA user_version"
    ).fetchone()[0]


def apply_schema(conn):
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    statement = ""

    for line in schema.splitlines(keepends=True):
        statement += line

        if sqlite3.complete_statement(statement):
            conn.execute(statement)
            statement = ""

    if statement.strip():
        raise RuntimeError("Incomplete SQL schema.")


def verify_database(conn):
    integrity = conn.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]

    if integrity != "ok":
        raise RuntimeError("Database integrity check failed.")

    violations = conn.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    if violations:
        raise RuntimeError("Foreign key violations detected.")


def migrate_database(conn, legacy_owner=None):
    if get_tables(conn) != set(LEGACY_TABLES):
        raise RuntimeError("Unexpected legacy database schema.")

    verify_database(conn)

    original_counts = {
        table: conn.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]
        for table in LEGACY_TABLES
    }

    original_sequences = {
        row["name"]: row["seq"]
        for row in conn.execute(
            "SELECT name, seq FROM sqlite_sequence"
        ).fetchall()
    }

    has_legacy_data = any(original_counts.values())

    if has_legacy_data and legacy_owner is None:
        raise RuntimeError(
            "Legacy data requires an explicitly assigned owner."
        )

    for table in LEGACY_TABLES:
        conn.execute(
            f"ALTER TABLE {table} RENAME TO legacy_{table}"
        )

    # Create the new schema objects.
    apply_schema(conn)

    owner_id = None

    if has_legacy_data:
        cursor = conn.execute("""
            INSERT INTO users (
                username,
                email,
                password_hash
            )
            VALUES (?, ?, ?)
        """, (
            legacy_owner["username"],
            legacy_owner["email"],
            legacy_owner["password_hash"]
        ))

        owner_id = cursor.lastrowid

    conn.execute("""
        INSERT INTO subjects (
            id, user_id, name, code
        )
        SELECT id, ?, name, code
        FROM legacy_subjects
    """, (owner_id,))

    conn.execute("""
        INSERT INTO lectures (
            id, subject_id, title, duration, is_completed
        )
        SELECT
            id, subject_id, title, duration, is_completed
        FROM legacy_lectures
    """)

    conn.execute("""
        INSERT INTO exams (
            id, subject_id, title, exam_date
        )
        SELECT
            id, subject_id, title, exam_date
        FROM legacy_exams
    """)

    conn.execute("""
        INSERT INTO availability (
            id, user_id, study_date, start_time, end_time
        )
        SELECT
            id, ?, study_date, start_time, end_time
        FROM legacy_availability
    """, (owner_id,))

    conn.execute("""
        INSERT INTO study_sessions (
            id,
            lecture_id,
            study_date,
            start_time,
            end_time,
            is_completed
        )
        SELECT
            id,
            lecture_id,
            study_date,
            start_time,
            end_time,
            is_completed
        FROM legacy_study_sessions
    """)

    conn.execute("""
        INSERT INTO weekly_availability (
            id, user_id, day, start_time, end_time
        )
        SELECT
            id, ?, day, start_time, end_time
        FROM legacy_weekly_availability
    """, (owner_id,))

    # Create default preferences for migrated users.
    conn.execute("""
        INSERT OR IGNORE INTO user_preferences (
            user_id,
            session_duration,
            break_duration
        )
        SELECT id, 60, 10
        FROM users
    """)

    # Verify that all original records were preserved.
    for table in LEGACY_TABLES:
        count = conn.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        if count != original_counts[table]:
            raise RuntimeError(
                f"Migration record count mismatch: {table}"
            )

    drop_order = (
        "study_sessions",
        "lectures",
        "exams",
        "availability",
        "weekly_availability",
        "subjects"
    )

    for table in drop_order:
        conn.execute(f"DROP TABLE legacy_{table}")

    for table in LEGACY_TABLES:
        if table not in original_sequences:
            continue

        row = conn.execute(
            "SELECT seq FROM sqlite_sequence WHERE name = ?",
            (table,)
        ).fetchone()

        previous_seq = original_sequences[table]

        if row is None:
            conn.execute(
                "INSERT INTO sqlite_sequence (name, seq) VALUES (?, ?)",
                (table, previous_seq)
            )

        elif previous_seq > row["seq"]:
            conn.execute(
                "UPDATE sqlite_sequence SET seq = ? WHERE name = ?",
                (previous_seq, table)
            )

    apply_schema(conn)
    verify_database(conn)


def migrate_v1_to_v2(conn):
    # Create new schema objects.
    apply_schema(conn)

    # Give every existing user default preferences.
    conn.execute("""
        INSERT OR IGNORE INTO user_preferences (
            user_id,
            session_duration,
            break_duration
        )
        SELECT id, 60, 10
        FROM users
    """)

    verify_database(conn)


def migrate_v2_to_v3(conn):
    # Create new schema objects, including availability exceptions.
    apply_schema(conn)

    verify_database(conn)


def init_db(legacy_owner=None):
    if os.environ.get("DATABASE_URL"):
        return init_postgres_db()

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        version = get_schema_version(conn)
        tables = get_tables(conn)

        if version > SCHEMA_VERSION:
            raise RuntimeError(
                "Database schema version is newer than supported."
            )

        if version == 0:
            if not tables:
                apply_schema(conn)

            elif "users" not in tables:
                migrate_database(conn, legacy_owner)

            else:
                raise RuntimeError(
                    "Unrecognized unversioned multi-user database."
                )

            verify_database(conn)

            conn.execute(
                f"PRAGMA user_version = {SCHEMA_VERSION}"
            )

        elif version == 1:
            expected_tables = set(LEGACY_TABLES) | {"users"}

            if not expected_tables.issubset(tables):
                raise RuntimeError(
                    "Required database tables are missing."
                )

            migrate_v1_to_v2(conn)

            conn.execute("PRAGMA user_version = 2")

            migrate_v2_to_v3(conn)

            conn.execute(
                f"PRAGMA user_version = {SCHEMA_VERSION}"
            )

        elif version == 2:
            migrate_v2_to_v3(conn)

            conn.execute(
                f"PRAGMA user_version = {SCHEMA_VERSION}"
            )

        elif version == SCHEMA_VERSION:
            expected_tables = (
                set(LEGACY_TABLES)
                | {"users", "user_preferences", "availability_exceptions"}
            )
            if not expected_tables.issubset(tables):
                raise RuntimeError(
                    "Required database tables are missing."
                )

            verify_database(conn)

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def init_postgres_db():
    conn = get_connection()

    try:
        schema = POSTGRES_SCHEMA_PATH.read_text(
            encoding="utf-8"
        )

        with conn:
            # Execute the complete PostgreSQL schema.
            conn.connection.execute(
                schema,
                prepare=False
            )

            # Verify that all required tables exist.
            rows = conn.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = current_schema()
                    AND table_type = 'BASE TABLE'
            """).fetchall()

            existing_tables = {
                row["table_name"] for row in rows
            }

            expected_tables = {
                "users",
                "user_preferences",
                "subjects",
                "lectures",
                "exams",
                "availability",
                "study_sessions",
                "weekly_availability",
                "availability_exceptions"
            }

            missing_tables = expected_tables - existing_tables

            if missing_tables:
                raise RuntimeError(
                    "PostgreSQL tables are missing: "
                    + ", ".join(sorted(missing_tables))
                )

    finally:
        conn.close()


if __name__ == "__main__":
    if os.environ.get("DATABASE_URL"):
        init_postgres_db()
    else:
        init_db()

    print("Database initialized successfully!")
