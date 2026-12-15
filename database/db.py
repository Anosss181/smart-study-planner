
import os
import sqlite3
from pathlib import Path


DB_PATH = Path(
    os.environ.get(
        "DB_PATH",
        Path(__file__).resolve().parent / "study_planner.db"
    )
)

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"

SCHEMA_VERSION = 2

LEGACY_TABLES = (
    "subjects",
    "lectures",
    "exams",
    "availability",
    "study_sessions",
    "weekly_availability"
)


def get_connection():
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

    # Rename existing tables before creating the new schema.
    for table in LEGACY_TABLES:
        conn.execute(
            f"ALTER TABLE {table} RENAME TO legacy_{table}"
        )

    # Create the new schema objects.
    apply_schema(conn)

    owner_id = None

    # Create an explicitly assigned owner for legacy data.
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

    # Migrate subjects.
    conn.execute("""
        INSERT INTO subjects (
            id, user_id, name, code
        )
        SELECT id, ?, name, code
        FROM legacy_subjects
    """, (owner_id,))

    # Migrate lectures.
    conn.execute("""
        INSERT INTO lectures (
            id, subject_id, title, duration, is_completed
        )
        SELECT
            id, subject_id, title, duration, is_completed
        FROM legacy_lectures
    """)

    # Migrate exams.
    conn.execute("""
        INSERT INTO exams (
            id, subject_id, title, exam_date
        )
        SELECT
            id, subject_id, title, exam_date
        FROM legacy_exams
    """)

    # Migrate date-specific availability.
    conn.execute("""
        INSERT INTO availability (
            id, user_id, study_date, start_time, end_time
        )
        SELECT
            id, ?, study_date, start_time, end_time
        FROM legacy_availability
    """, (owner_id,))

    # Migrate study sessions.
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

    # Migrate weekly availability.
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

    # Drop legacy tables in dependency order.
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

    # Preserve existing AUTOINCREMENT sequence values.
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

    # Recreate indexes after removing legacy tables.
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


def init_db(legacy_owner=None):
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

            conn.execute(
                f"PRAGMA user_version = {SCHEMA_VERSION}"
            )

        elif version == SCHEMA_VERSION:
            expected_tables = (
                set(LEGACY_TABLES)
                | {"users", "user_preferences"}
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


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully!")
