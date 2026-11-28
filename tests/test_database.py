
import unittest
import tempfile
import sqlite3
from pathlib import Path
from unittest.mock import patch

from database import db
from database.operations import (
    add_subject,
    get_subjects,
    add_lecture,
    get_lectures,
    complete_lecture,
    add_exam,
    get_exams,
    add_availability,
    get_availability,
    add_study_session,
    get_study_sessions
)


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        db_path = Path(self.temp_dir.name) / "test.db"

        self.patcher = patch.object(db, "DB_PATH", db_path)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

        db.init_db()

        self.subject_id = add_subject(
            "Software Engineering", "CSCI313"
        )

    def test_subject(self):
        subjects = get_subjects()
        self.assertEqual(len(subjects), 1)
        self.assertEqual(subjects[0]["code"], "CSCI313")

    def test_lecture(self):
        add_lecture(self.subject_id, "Lecture 1", 60)
        self.assertEqual(len(get_lectures()), 1)

    def test_complete_lecture(self):
        lecture_id = add_lecture(
            self.subject_id, "Lecture 1", 60
        )
        complete_lecture(lecture_id)

        self.assertEqual(
            get_lectures()[0]["is_completed"], 1
        )

    def test_exam(self):
        add_exam(self.subject_id, "Final", "2027-01-15")
        self.assertEqual(len(get_exams()), 1)

    def test_availability(self):
        add_availability("2026-12-01", "10:00", "12:00")
        self.assertEqual(len(get_availability()), 1)

    def test_study_session(self):
        lecture_id = add_lecture(
            self.subject_id, "Lecture 1", 60
        )

        add_study_session(
            lecture_id, "2026-12-01", "10:00", "11:00"
        )

        self.assertEqual(len(get_study_sessions()), 1)

    def test_invalid_duration(self):
        with self.assertRaises(sqlite3.IntegrityError):
            add_lecture(self.subject_id, "Lecture 1", -60)

    def test_invalid_foreign_key(self):
        with self.assertRaises(sqlite3.IntegrityError):
            add_lecture(999, "Lecture 1", 60)

    def test_duplicate_subject_code(self):
        with self.assertRaises(sqlite3.IntegrityError):
            add_subject("Another Subject", "CSCI313")

    def test_invalid_time(self):
        with self.assertRaises(sqlite3.IntegrityError):
            add_availability(
                "2026-12-01", "12:00", "10:00"
            )


if __name__ == "__main__":
    unittest.main()
