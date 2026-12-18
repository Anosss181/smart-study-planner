
import unittest
import tempfile
import sqlite3

from pathlib import Path
from contextlib import closing
from unittest.mock import patch

from werkzeug.security import generate_password_hash

from database import db


LEGACY_SCHEMA = """
CREATE TABLE subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    code TEXT UNIQUE
);

CREATE TABLE lectures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    duration INTEGER NOT NULL CHECK (duration > 0),
    is_completed INTEGER NOT NULL DEFAULT 0
        CHECK (is_completed IN (0, 1)),
    FOREIGN KEY (subject_id) REFERENCES subjects(id)
);

CREATE TABLE exams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    exam_date TEXT NOT NULL,
    FOREIGN KEY (subject_id) REFERENCES subjects(id)
);

CREATE TABLE availability (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    study_date TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    CHECK (end_time > start_time)
);

CREATE TABLE study_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lecture_id INTEGER NOT NULL,
    study_date TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    is_completed INTEGER NOT NULL DEFAULT 0
        CHECK (is_completed IN (0, 1)),
    CHECK (end_time > start_time),
    FOREIGN KEY (lecture_id) REFERENCES lectures(id)
);

CREATE TABLE weekly_availability (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    day TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    CHECK (
        day IN (
            'Sunday', 'Monday', 'Tuesday',
            'Wednesday', 'Thursday',
            'Friday', 'Saturday'
        )
    ),
    CHECK (end_time > start_time)
);

CREATE INDEX idx_lectures_subject
ON lectures(subject_id);

CREATE INDEX idx_exams_subject
ON exams(subject_id);

CREATE INDEX idx_exams_date
ON exams(exam_date);

CREATE INDEX idx_sessions_lecture
ON study_sessions(lecture_id);
"""


class TestMigration(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        db_path = Path(self.temp_dir.name) / "migration.db"

        self.patcher = patch.object(db, "DB_PATH", db_path)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

        self.owner = {
            "username": "Migration User",
            "email": "migration@example.com",
            "password_hash": generate_password_hash(
                "test-password"
            )
        }

    def create_legacy_database(self, populated=True):
        with closing(db.get_connection()) as conn:
            conn.executescript(LEGACY_SCHEMA)

            if populated:
                with conn:
                    conn.execute("""
                        INSERT INTO subjects
                        (id, name, code)
                        VALUES (10, 'Software Engineering', 'CSCI313')
                    """)

                    conn.execute("""
                        INSERT INTO lectures
                        (id, subject_id, title, duration, is_completed)
                        VALUES (20, 10, 'Lecture 1', 60, 1)
                    """)

                    conn.execute("""
                        INSERT INTO exams
                        (id, subject_id, title, exam_date)
                        VALUES (30, 10, 'Final Exam', '2099-01-15')
                    """)

                    conn.execute("""
                        INSERT INTO availability
                        (id, study_date, start_time, end_time)
                        VALUES (40, '2099-01-10', '09:00', '12:00')
                    """)

                    conn.execute("""
                        INSERT INTO study_sessions
                        (id, lecture_id, study_date,
                         start_time, end_time, is_completed)
                        VALUES (
                            50, 20, '2099-01-10',
                            '09:00', '10:00', 1
                        )
                    """)

                    conn.execute("""
                        INSERT INTO weekly_availability
                        (id, day, start_time, end_time)
                        VALUES (60, 'Monday', '09:00', '12:00')
                    """)

    def snapshot(self):
        with closing(db.get_connection()) as conn:
            return {
                table: [
                    dict(row)
                    for row in conn.execute(
                        f"SELECT * FROM {table} ORDER BY rowid"
                    ).fetchall()
                ]
                for table in sorted(db.get_tables(conn))
            }

    # =========================
    # Fresh Database Tests
    # =========================

    def test_fresh_database_initialization(self):
        db.init_db()

        with closing(db.get_connection()) as conn:
            expected_tables = (
                set(db.LEGACY_TABLES)
                | {"users", "user_preferences", "availability_exceptions"}
            )

            self.assertEqual(
                db.get_tables(conn),
                expected_tables
            )

            self.assertEqual(
                db.get_schema_version(conn), 3
            )

            db.verify_database(conn)

    def test_repeated_initialization(self):
        db.init_db()

        before = self.snapshot()

        db.init_db()
        db.init_db()

        self.assertEqual(self.snapshot(), before)

    def test_v1_to_v2_migration(self):
        db.init_db()

        with closing(db.get_connection()) as conn:
            with conn:
                conn.execute("""
                    INSERT INTO users (
                        username, email, password_hash
                    )
                    VALUES (?, ?, ?)
                """, (
                    self.owner["username"],
                    self.owner["email"],
                    self.owner["password_hash"]
                ))

                conn.execute(
                    "DROP TABLE user_preferences"
                )

                conn.execute(
                    "PRAGMA user_version = 1"
                )

        db.init_db()

        with closing(db.get_connection()) as conn:
            self.assertEqual(
                db.get_schema_version(conn), 3
            )

            user = conn.execute("""
                SELECT id, email
                FROM users
                WHERE email = ?
            """, (self.owner["email"],)).fetchone()

            self.assertIsNotNone(user)
            self.assertEqual(
                user["email"], self.owner["email"]
            )

            preferences = conn.execute("""
                SELECT session_duration, break_duration
                FROM user_preferences
                WHERE user_id = ?
            """, (user["id"],)).fetchone()

            self.assertEqual(
                preferences["session_duration"], 60
            )
            self.assertEqual(
                preferences["break_duration"], 10
            )

            db.verify_database(conn)

    # =========================
    # Legacy Migration Tests
    # =========================

    def test_empty_legacy_database_migration(self):
        self.create_legacy_database(populated=False)

        db.init_db()

        with closing(db.get_connection()) as conn:
            self.assertEqual(
                db.get_schema_version(conn), 3
            )

            self.assertEqual(
                len(db.get_tables(conn)), 9
            )

            for table in db.LEGACY_TABLES:
                count = conn.execute(
                    f"SELECT COUNT(*) FROM {table}"
                ).fetchone()[0]

                self.assertEqual(count, 0)

            self.assertEqual(
                conn.execute(
                    "SELECT COUNT(*) FROM users"
                ).fetchone()[0],
                0
            )

            db.verify_database(conn)

    def test_populated_legacy_database_migration(self):
        self.create_legacy_database()

        before = self.snapshot()

        db.init_db(legacy_owner=self.owner)

        after = self.snapshot()

        owner_id = after["users"][0]["id"]

        self.assertEqual(
            len(after["users"]), 1
        )

        self.assertEqual(
            after["users"][0]["email"],
            self.owner["email"]
        )

        owned_tables = {
            "subjects",
            "availability",
            "weekly_availability"
        }

        for table in db.LEGACY_TABLES:
            expected_rows = before[table]

            if table in owned_tables:
                expected_rows = [
                    dict(row, user_id=owner_id)
                    for row in expected_rows
                ]

            self.assertEqual(
                after[table],
                expected_rows,
                f"Data mismatch in {table}"
            )

        with closing(db.get_connection()) as conn:
            self.assertEqual(
                db.get_schema_version(conn), 3
            )

            preferences = conn.execute("""
                SELECT session_duration, break_duration
                FROM user_preferences
                WHERE user_id = ?
            """, (owner_id,)).fetchone()

            self.assertEqual(
                preferences["session_duration"], 60
            )

            self.assertEqual(
                preferences["break_duration"], 10
            )

            db.verify_database(conn)

    def test_migration_without_owner_rejected(self):
        self.create_legacy_database()

        before = self.snapshot()

        with self.assertRaisesRegex(
            RuntimeError,
            "explicitly assigned owner"
        ):
            db.init_db()

        self.assertEqual(self.snapshot(), before)

        with closing(db.get_connection()) as conn:
            self.assertEqual(
                db.get_schema_version(conn), 0
            )

            self.assertNotIn(
                "users", db.get_tables(conn)
            )

    def test_migration_is_not_repeated(self):
        self.create_legacy_database()

        db.init_db(legacy_owner=self.owner)

        before = self.snapshot()

        db.init_db()
        db.init_db()

        self.assertEqual(self.snapshot(), before)

        with closing(db.get_connection()) as conn:
            count = conn.execute(
                "SELECT COUNT(*) FROM users"
            ).fetchone()[0]

            self.assertEqual(count, 1)

    # =========================
    # Transaction Rollback Tests
    # =========================

    def test_rollback_during_migration(self):
        self.create_legacy_database()

        before = self.snapshot()

        original_apply_schema = db.apply_schema

        def failing_schema(conn):
            original_apply_schema(conn)

            raise RuntimeError(
                "Simulated migration failure"
            )

        with patch.object(
            db,
            "apply_schema",
            side_effect=failing_schema
        ):
            with self.assertRaisesRegex(
                RuntimeError,
                "Simulated migration failure"
            ):
                db.init_db(legacy_owner=self.owner)

        self.assertEqual(self.snapshot(), before)

        with closing(db.get_connection()) as conn:
            self.assertEqual(
                db.get_schema_version(conn), 0
            )

            self.assertEqual(
                db.get_tables(conn),
                set(db.LEGACY_TABLES)
            )

            db.verify_database(conn)

        # A failed migration must not prevent a later retry.
        db.init_db(legacy_owner=self.owner)

        with closing(db.get_connection()) as conn:
            self.assertEqual(
                db.get_schema_version(conn), 3
            )

            db.verify_database(conn)

    def test_invalid_owner_rolls_back_migration(self):
        self.create_legacy_database()

        before = self.snapshot()

        invalid_owner = {
            "username": "Invalid User",
            "email": None,
            "password_hash": "test-only-hash"
        }

        with self.assertRaises(sqlite3.IntegrityError):
            db.init_db(legacy_owner=invalid_owner)

        self.assertEqual(self.snapshot(), before)

        with closing(db.get_connection()) as conn:
            self.assertEqual(
                db.get_schema_version(conn), 0
            )

            db.verify_database(conn)

    # =========================
    # Migration Integrity Tests
    # =========================

    def test_foreign_keys_preserved(self):
        self.create_legacy_database()

        db.init_db(legacy_owner=self.owner)

        with closing(db.get_connection()) as conn:
            self.assertEqual(
                conn.execute(
                    "PRAGMA foreign_key_check"
                ).fetchall(),
                []
            )

            with self.assertRaises(sqlite3.IntegrityError):
                with conn:
                    conn.execute("""
                        INSERT INTO lectures
                        (subject_id, title, duration)
                        VALUES (99999, 'Invalid Lecture', 60)
                    """)

    def test_autoincrement_sequence_preserved(self):
        self.create_legacy_database()

        with closing(db.get_connection()) as conn:
            with conn:
                conn.execute("""
                    INSERT INTO subjects
                    (id, name, code)
                    VALUES (100, 'Deleted Subject', 'TEST100')
                """)

                conn.execute(
                    "DELETE FROM subjects WHERE id = 100"
                )

        db.init_db(legacy_owner=self.owner)

        with closing(db.get_connection()) as conn:
            owner_id = conn.execute(
                "SELECT id FROM users"
            ).fetchone()[0]

            with conn:
                cursor = conn.execute("""
                    INSERT INTO subjects
                    (user_id, name, code)
                    VALUES (?, 'New Subject', 'NEW101')
                """, (owner_id,))

                self.assertGreater(
                    cursor.lastrowid, 100
                )

    def test_indexes_preserved_and_created(self):
        self.create_legacy_database()

        db.init_db(legacy_owner=self.owner)

        expected_indexes = {
            "idx_subjects_user",
            "idx_lectures_subject",
            "idx_exams_subject",
            "idx_exams_date",
            "idx_sessions_lecture",
            "idx_availability_user_date",
            "idx_weekly_availability_user_day"
        }

        with closing(db.get_connection()) as conn:
            indexes = {
                row["name"]
                for row in conn.execute("""
                    SELECT name
                    FROM sqlite_master
                    WHERE type = 'index'
                """).fetchall()
            }

            self.assertTrue(
                expected_indexes.issubset(indexes)
            )

    def test_newer_schema_version_rejected(self):
        db.init_db()

        with closing(db.get_connection()) as conn:
            conn.execute("PRAGMA user_version = 999")
            conn.commit()

        before = self.snapshot()

        with self.assertRaisesRegex(
            RuntimeError,
            "newer than supported"
        ):
            db.init_db()

        self.assertEqual(self.snapshot(), before)

        with closing(db.get_connection()) as conn:
            self.assertEqual(
                db.get_schema_version(conn), 999
            )


if __name__ == "__main__":
    unittest.main()
