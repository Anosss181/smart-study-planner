
import unittest
import tempfile
import sqlite3
from pathlib import Path
from unittest.mock import patch
from contextlib import closing

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database import db
from database.operations import (
    add_user,
    get_user_by_id,
    get_user_by_email,
    add_subject,
    get_subjects,
    update_subject,
    delete_subject,
    add_lecture,
    get_lectures,
    get_lectures_by_subject,
    get_lecture_by_id,
    update_lecture,
    complete_lecture,
    delete_lecture,
    LectureHasStudySessionsError,
    add_exam,
    get_exams,
    get_upcoming_exams,
    update_exam,
    delete_exam,
    add_availability,
    get_availability,
    delete_availability,
    replace_weekly_availability,
    get_weekly_availability,
    add_study_session,
    get_study_sessions,
    complete_study_session,
    delete_study_session,
    replace_incomplete_study_sessions,
    get_user_preferences,
    update_user_preferences,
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

        self.user_id = add_user(
            "Test User",
            "user1@example.com",
            "test-only-hash-1"
        )

        self.other_user_id = add_user(
            "Other User",
            "user2@example.com",
            "test-only-hash-2"
        )

        self.subject_id = add_subject(
            "Software Engineering",
            "CSCI313",
            user_id=self.user_id
        )

        self.other_subject_id = add_subject(
            "Database Systems",
            "CSCI305",
            user_id=self.other_user_id
        )

    # =========================
    # Original Database Tests
    # =========================

    def test_subject(self):
        subjects = get_subjects(user_id=self.user_id)

        self.assertEqual(len(subjects), 1)
        self.assertEqual(subjects[0]["code"], "CSCI313")
        self.assertEqual(subjects[0]["user_id"], self.user_id)

    def test_lecture(self):
        add_lecture(
            self.subject_id,
            "Lecture 1",
            60,
            user_id=self.user_id
        )

        self.assertEqual(
            len(get_lectures(user_id=self.user_id)), 1
        )

    def test_complete_lecture(self):
        lecture_id = add_lecture(
            self.subject_id,
            "Lecture 1",
            60,
            user_id=self.user_id
        )

        complete_lecture(
            lecture_id,
            user_id=self.user_id
        )

        self.assertEqual(
            get_lectures(user_id=self.user_id)[0]["is_completed"],
            1
        )

    def test_exam(self):
        add_exam(
            self.subject_id,
            "Final",
            "2027-01-15",
            user_id=self.user_id
        )

        self.assertEqual(
            len(get_exams(user_id=self.user_id)), 1
        )

    def test_availability(self):
        add_availability(
            "2026-12-01",
            "10:00",
            "12:00",
            user_id=self.user_id
        )

        self.assertEqual(
            len(get_availability(user_id=self.user_id)), 1
        )

    def test_study_session(self):
        lecture_id = add_lecture(
            self.subject_id,
            "Lecture 1",
            60,
            user_id=self.user_id
        )

        add_study_session(
            lecture_id,
            "2026-12-01",
            "10:00",
            "11:00",
            user_id=self.user_id
        )

        self.assertEqual(
            len(get_study_sessions(user_id=self.user_id)), 1
        )

    def test_invalid_duration(self):
        with self.assertRaises(sqlite3.IntegrityError):
            add_lecture(
                self.subject_id,
                "Lecture 1",
                -60,
                user_id=self.user_id
            )

    def test_invalid_foreign_key(self):
        with closing(db.get_connection()) as conn:
            with self.assertRaises(sqlite3.IntegrityError):
                with conn:
                    conn.execute("""
                        INSERT INTO lectures
                        (subject_id, title, duration)
                        VALUES (?, ?, ?)
                    """, (99999, "Invalid Lecture", 60))

    def test_duplicate_subject_code(self):
        with self.assertRaises(sqlite3.IntegrityError):
            add_subject(
                "Another Subject",
                "CSCI313",
                user_id=self.user_id
            )

    def test_invalid_time(self):
        with self.assertRaises(sqlite3.IntegrityError):
            add_availability(
                "2026-12-01",
                "12:00",
                "10:00",
                user_id=self.user_id
            )

    # =========================
    # User Management Tests
    # =========================

    def test_user_preferences_defaults(self):
        preferences = get_user_preferences(
            user_id=self.user_id
        )

        self.assertEqual(
            preferences["session_duration"], 60
        )
        self.assertEqual(
            preferences["break_duration"], 10
        )

    def test_update_user_preferences(self):
        preferences = update_user_preferences(
            session_duration=90,
            break_duration=15,
            user_id=self.user_id
        )

        self.assertEqual(
            preferences["session_duration"], 90
        )
        self.assertEqual(
            preferences["break_duration"], 15
        )

    def test_invalid_session_duration(self):
        invalid_durations = [14, 181, True, 60.5, "60", None]

        for duration in invalid_durations:
            with self.subTest(duration=duration):
                with self.assertRaises(ValueError):
                    update_user_preferences(
                        session_duration=duration,
                        break_duration=10,
                        user_id=self.user_id
                    )

    def test_invalid_break_duration(self):
        invalid_durations = [-1, 61, True, 10.5, "10", None]

        for duration in invalid_durations:
            with self.subTest(duration=duration):
                with self.assertRaises(ValueError):
                    update_user_preferences(
                        session_duration=60,
                        break_duration=duration,
                        user_id=self.user_id
                    )

    def test_user_preferences_are_independent(self):
        update_user_preferences(
            session_duration=90,
            break_duration=15,
            user_id=self.user_id
        )

        first_user = get_user_preferences(
            user_id=self.user_id
        )

        second_user = get_user_preferences(
            user_id=self.other_user_id
        )

        self.assertEqual(first_user["session_duration"], 90)
        self.assertEqual(first_user["break_duration"], 15)

        self.assertEqual(second_user["session_duration"], 60)
        self.assertEqual(second_user["break_duration"], 10)

    def test_create_user(self):
        user_id = add_user(
            "New User",
            "new@example.com",
            "test-only-hash"
        )

        user = get_user_by_id(user_id)

        self.assertEqual(user["username"], "New User")
        self.assertEqual(user["email"], "new@example.com")
        self.assertNotIn("password_hash", user)

    def test_user_email_lookup(self):
        user = get_user_by_email("USER1@example.com")

        self.assertIsNotNone(user)
        self.assertEqual(user["id"], self.user_id)

    def test_duplicate_email(self):
        with self.assertRaises(sqlite3.IntegrityError):
            add_user(
                "Duplicate User",
                "USER1@example.com",
                "test-only-hash"
            )

    def test_password_hash_storage(self):
        password = "test-password"
        password_hash = generate_password_hash(password)

        add_user(
            "Password Test",
            "password@example.com",
            password_hash
        )

        user = get_user_by_email("password@example.com")

        self.assertNotEqual(
            user["password_hash"], password
        )

        self.assertTrue(
            check_password_hash(
                user["password_hash"],
                password
            )
        )

    def test_invalid_user_id(self):
        for user_id in (0, -1, None, True, "1"):
            with self.subTest(user_id=user_id):
                with self.assertRaises(ValueError):
                    get_subjects(user_id=user_id)

    # =========================
    # Subject Isolation Tests
    # =========================

    def test_same_course_code_different_users(self):
        subject_id = add_subject(
            "Software Engineering",
            "CSCI313",
            user_id=self.other_user_id
        )

        self.assertNotEqual(
            subject_id, self.subject_id
        )

    def test_subject_read_isolation(self):
        subjects = get_subjects(user_id=self.user_id)

        self.assertEqual(
            [subject["id"] for subject in subjects],
            [self.subject_id]
        )

    def test_unauthorized_subject_update(self):
        result = update_subject(
            self.other_subject_id,
            "Unauthorized Change",
            "TEST101",
            user_id=self.user_id
        )

        self.assertEqual(result, 0)

        subjects = get_subjects(user_id=self.other_user_id)

        self.assertEqual(subjects[0]["code"], "CSCI305")
        self.assertEqual(
            subjects[0]["name"], "Database Systems"
        )

    def test_unauthorized_subject_delete(self):
        result = delete_subject(
            self.other_subject_id,
            user_id=self.user_id
        )

        self.assertEqual(result, 0)

        self.assertEqual(
            len(get_subjects(user_id=self.other_user_id)), 1
        )

    # =========================
    # Lecture Isolation Tests
    # =========================

    def test_lecture_read_isolation(self):
        lecture_id = add_lecture(
            self.subject_id,
            "My Lecture",
            60,
            user_id=self.user_id
        )

        add_lecture(
            self.other_subject_id,
            "Other Lecture",
            90,
            user_id=self.other_user_id
        )

        self.assertEqual(
            [lecture["id"] for lecture in
             get_lectures(user_id=self.user_id)],
            [lecture_id]
        )

        self.assertEqual(
            get_lectures_by_subject(
                self.other_subject_id,
                user_id=self.user_id
            ),
            []
        )

    def test_lecture_lookup_by_owner(self):
        lecture_id = add_lecture(
            self.subject_id,
            "My Lecture",
            60,
            user_id=self.user_id
        )

        lecture = get_lecture_by_id(
            lecture_id,
            user_id=self.user_id
        )

        self.assertIsNotNone(lecture)
        self.assertEqual(lecture["id"], lecture_id)
        self.assertEqual(lecture["title"], "My Lecture")
        self.assertEqual(lecture["duration"], 60)
        self.assertEqual(lecture["subject_id"], self.subject_id)
        self.assertEqual(
            lecture["subject_name"],
            "Software Engineering"
        )

    def test_lecture_lookup_cross_user_isolation(self):
        lecture_id = add_lecture(
            self.subject_id,
            "My Lecture",
            60,
            user_id=self.user_id
        )

        other_lecture_id = add_lecture(
            self.other_subject_id,
            "Other Lecture",
            90,
            user_id=self.other_user_id
        )

        self.assertIsNone(
            get_lecture_by_id(
                lecture_id,
                user_id=self.other_user_id
            )
        )

        self.assertIsNone(
            get_lecture_by_id(
                other_lecture_id,
                user_id=self.user_id
            )
        )

        self.assertIsNotNone(
            get_lecture_by_id(
                other_lecture_id,
                user_id=self.other_user_id
            )
        )

    def test_lecture_lookup_missing_record(self):
        self.assertIsNone(
            get_lecture_by_id(
                99999,
                user_id=self.user_id
            )
        )

    def test_lecture_lookup_invalid_id(self):
        for invalid_id in (0, -1, True, "1", None, 1.5, 2**63):
            with self.subTest(lecture_id=invalid_id):
                with self.assertRaises(ValueError):
                    get_lecture_by_id(
                        invalid_id,
                        user_id=self.user_id
                    )

    def test_lecture_lookup_invalid_user_id(self):
        for invalid_id in (0, -1, True, "1", None):
            with self.subTest(user_id=invalid_id):
                with self.assertRaises(ValueError):
                    get_lecture_by_id(
                        1,
                        user_id=invalid_id
                    )

    def test_delete_owned_lecture(self):
        lecture_id = add_lecture(
            self.subject_id, "My Lecture", 60,
            user_id=self.user_id
        )

        self.assertEqual(
            delete_lecture(lecture_id, user_id=self.user_id),
            1
        )

        self.assertIsNone(
            get_lecture_by_id(lecture_id, user_id=self.user_id)
        )

    def test_delete_missing_lecture(self):
        self.assertEqual(
            delete_lecture(99999, user_id=self.user_id),
            0
        )

    def test_delete_lecture_with_linked_session(self):
        lecture_id = add_lecture(
            self.subject_id, "Scheduled Lecture", 60,
            user_id=self.user_id
        )

        session_id = add_study_session(
            lecture_id, "2099-01-10", "09:00", "10:00",
            user_id=self.user_id
        )

        with self.assertRaises(LectureHasStudySessionsError):
            delete_lecture(lecture_id, user_id=self.user_id)

        self.assertIsNotNone(
            get_lecture_by_id(lecture_id, user_id=self.user_id)
        )

        self.assertEqual(
            get_study_sessions(user_id=self.user_id)[0]["id"],
            session_id
        )

    def test_delete_other_users_scheduled_lecture(self):
        lecture_id = add_lecture(
            self.other_subject_id, "Other Lecture", 60,
            user_id=self.other_user_id
        )

        session_id = add_study_session(
            lecture_id, "2099-01-10", "09:00", "10:00",
            user_id=self.other_user_id
        )

        self.assertEqual(
            delete_lecture(lecture_id, user_id=self.user_id),
            0
        )

        self.assertIsNotNone(
            get_lecture_by_id(
                lecture_id, user_id=self.other_user_id
            )
        )

        self.assertEqual(
            get_study_sessions(
                user_id=self.other_user_id
            )[0]["id"],
            session_id
        )

    def test_delete_lecture_preserves_completed_session(self):
        lecture_id = add_lecture(
            self.subject_id, "Completed Lecture", 60,
            user_id=self.user_id
        )

        session_id = add_study_session(
            lecture_id, "2099-01-10", "09:00", "10:00",
            user_id=self.user_id
        )

        complete_study_session(
            session_id, user_id=self.user_id
        )

        with self.assertRaises(LectureHasStudySessionsError):
            delete_lecture(lecture_id, user_id=self.user_id)

        sessions = get_study_sessions(user_id=self.user_id)

        self.assertEqual(len(sessions), 1)
        self.assertEqual(sessions[0]["id"], session_id)
        self.assertEqual(sessions[0]["is_completed"], 1)

    def test_delete_lecture_after_removing_session(self):
        lecture_id = add_lecture(
            self.subject_id, "My Lecture", 60,
            user_id=self.user_id
        )

        session_id = add_study_session(
            lecture_id, "2099-01-10", "09:00", "10:00",
            user_id=self.user_id
        )

        with self.assertRaises(LectureHasStudySessionsError):
            delete_lecture(lecture_id, user_id=self.user_id)

        self.assertEqual(
            delete_study_session(
                session_id, user_id=self.user_id
            ),
            1
        )

        self.assertEqual(
            delete_lecture(lecture_id, user_id=self.user_id),
            1
        )

        with closing(db.get_connection()) as conn:
            self.assertEqual(
                conn.execute(
                    "PRAGMA foreign_key_check"
                ).fetchall(),
                []
            )

    def test_delete_lecture_invalid_id(self):
        for invalid_id in (0, -1, True, "1", None, 1.5, 2**63):
            with self.subTest(lecture_id=invalid_id):
                with self.assertRaises(ValueError):
                    delete_lecture(
                        invalid_id, user_id=self.user_id
                    )

    def test_unauthorized_lecture_creation(self):
        with self.assertRaises(ValueError):
            add_lecture(
                self.other_subject_id,
                "Unauthorized Lecture",
                60,
                user_id=self.user_id
            )

        self.assertEqual(
            get_lectures(user_id=self.other_user_id), []
        )

    def test_unauthorized_lecture_modification(self):
        lecture_id = add_lecture(
            self.other_subject_id,
            "Other Lecture",
            60,
            user_id=self.other_user_id
        )

        self.assertEqual(
            update_lecture(
                lecture_id,
                "Changed",
                90,
                user_id=self.user_id
            ),
            0
        )

        self.assertEqual(
            complete_lecture(
                lecture_id,
                user_id=self.user_id
            ),
            0
        )

        self.assertEqual(
            delete_lecture(
                lecture_id,
                user_id=self.user_id
            ),
            0
        )

        lecture = get_lectures(
            user_id=self.other_user_id
        )[0]

        self.assertEqual(lecture["title"], "Other Lecture")
        self.assertEqual(lecture["duration"], 60)
        self.assertEqual(lecture["is_completed"], 0)

    # =========================
    # Exam Isolation Tests
    # =========================

    def test_exam_read_isolation(self):
        exam_id = add_exam(
            self.subject_id,
            "My Exam",
            "2099-01-15",
            user_id=self.user_id
        )

        add_exam(
            self.other_subject_id,
            "Other Exam",
            "2099-01-20",
            user_id=self.other_user_id
        )

        self.assertEqual(
            [exam["id"] for exam in
             get_exams(user_id=self.user_id)],
            [exam_id]
        )

        self.assertEqual(
            [exam["id"] for exam in
             get_upcoming_exams(user_id=self.user_id)],
            [exam_id]
        )

    def test_unauthorized_exam_creation(self):
        with self.assertRaises(ValueError):
            add_exam(
                self.other_subject_id,
                "Unauthorized Exam",
                "2099-01-15",
                user_id=self.user_id
            )

        self.assertEqual(
            get_exams(user_id=self.other_user_id), []
        )

    def test_unauthorized_exam_modification(self):
        exam_id = add_exam(
            self.other_subject_id,
            "Other Exam",
            "2099-01-15",
            user_id=self.other_user_id
        )

        self.assertEqual(
            update_exam(
                exam_id,
                "Changed",
                "2099-01-20",
                user_id=self.user_id
            ),
            0
        )

        self.assertEqual(
            delete_exam(
                exam_id,
                user_id=self.user_id
            ),
            0
        )

        exam = get_exams(user_id=self.other_user_id)[0]

        self.assertEqual(exam["title"], "Other Exam")
        self.assertEqual(exam["exam_date"], "2099-01-15")

    # =========================
    # Availability Isolation
    # =========================

    def test_availability_isolation(self):
        availability_id = add_availability(
            "2099-01-10",
            "09:00",
            "12:00",
            user_id=self.user_id
        )

        other_id = add_availability(
            "2099-01-10",
            "13:00",
            "16:00",
            user_id=self.other_user_id
        )

        self.assertEqual(
            [item["id"] for item in
             get_availability(user_id=self.user_id)],
            [availability_id]
        )

        self.assertEqual(
            delete_availability(
                other_id,
                user_id=self.user_id
            ),
            0
        )

        self.assertEqual(
            len(get_availability(
                user_id=self.other_user_id
            )),
            1
        )

    def test_weekly_availability_isolation(self):
        replace_weekly_availability(
            [{
                "day": "Monday",
                "start_time": "09:00",
                "end_time": "12:00"
            }],
            user_id=self.user_id
        )

        replace_weekly_availability(
            [{
                "day": "Tuesday",
                "start_time": "14:00",
                "end_time": "16:00"
            }],
            user_id=self.other_user_id
        )

        self.assertEqual(
            get_weekly_availability(
                user_id=self.user_id
            )[0]["day"],
            "Monday"
        )

        replace_weekly_availability(
            [],
            user_id=self.user_id
        )

        self.assertEqual(
            get_weekly_availability(
                user_id=self.user_id
            ),
            []
        )

        self.assertEqual(
            get_weekly_availability(
                user_id=self.other_user_id
            )[0]["day"],
            "Tuesday"
        )

    # =========================
    # Study Session Isolation
    # =========================

    def test_study_session_isolation(self):
        lecture_id = add_lecture(
            self.subject_id,
            "My Lecture",
            60,
            user_id=self.user_id
        )

        other_lecture_id = add_lecture(
            self.other_subject_id,
            "Other Lecture",
            60,
            user_id=self.other_user_id
        )

        session_id = add_study_session(
            lecture_id,
            "2099-01-10",
            "09:00",
            "10:00",
            user_id=self.user_id
        )

        other_session_id = add_study_session(
            other_lecture_id,
            "2099-01-10",
            "14:00",
            "15:00",
            user_id=self.other_user_id
        )

        self.assertEqual(
            [session["id"] for session in
             get_study_sessions(user_id=self.user_id)],
            [session_id]
        )

        self.assertEqual(
            complete_study_session(
                other_session_id,
                user_id=self.user_id
            ),
            0
        )

        self.assertEqual(
            delete_study_session(
                other_session_id,
                user_id=self.user_id
            ),
            0
        )

        sessions = get_study_sessions(
            user_id=self.other_user_id
        )

        self.assertEqual(len(sessions), 1)
        self.assertEqual(sessions[0]["is_completed"], 0)

    def test_unauthorized_session_creation(self):
        lecture_id = add_lecture(
            self.other_subject_id,
            "Other Lecture",
            60,
            user_id=self.other_user_id
        )

        with self.assertRaises(ValueError):
            add_study_session(
                lecture_id,
                "2099-01-10",
                "09:00",
                "10:00",
                user_id=self.user_id
            )

        self.assertEqual(
            get_study_sessions(user_id=self.other_user_id),
            []
        )

    def test_replace_incomplete_sessions_preserves_completed(self):
        lecture_id = add_lecture(
            self.subject_id,
            "Rescheduling Lecture",
            120,
            user_id=self.user_id
        )

        completed_id = add_study_session(
            lecture_id,
            "2099-01-10",
            "09:00",
            "10:00",
            user_id=self.user_id
        )

        incomplete_id = add_study_session(
            lecture_id,
            "2099-01-10",
            "10:00",
            "11:00",
            user_id=self.user_id
        )

        complete_study_session(
            completed_id,
            user_id=self.user_id
        )

        new_sessions = [
            {
                "lecture_id": lecture_id,
                "study_date": "2099-01-11",
                "start_time": "09:00",
                "end_time": "10:00"
            }
        ]

        inserted_count = replace_incomplete_study_sessions(
            new_sessions,
            user_id=self.user_id
        )

        sessions = get_study_sessions(user_id=self.user_id)

        self.assertEqual(inserted_count, 1)
        self.assertEqual(len(sessions), 2)

        completed_session = next(
            session for session in sessions
            if session["id"] == completed_id
        )

        self.assertEqual(completed_session["is_completed"], 1)
        self.assertEqual(
            completed_session["study_date"],
            "2099-01-10"
        )

        self.assertNotIn(
            incomplete_id,
            [session["id"] for session in sessions]
        )

        new_session = next(
            session for session in sessions
            if session["id"] != completed_id
        )

        self.assertEqual(new_session["study_date"], "2099-01-11")
        self.assertEqual(new_session["is_completed"], 0)

    def test_replace_incomplete_sessions_rolls_back_on_invalid_lecture(self):
        lecture_id = add_lecture(
            self.subject_id,
            "Original Lecture",
            120,
            user_id=self.user_id
        )

        completed_id = add_study_session(
            lecture_id,
            "2099-01-10",
            "09:00",
            "10:00",
            user_id=self.user_id
        )

        incomplete_id = add_study_session(
            lecture_id,
            "2099-01-10",
            "10:00",
            "11:00",
            user_id=self.user_id
        )

        complete_study_session(
            completed_id,
            user_id=self.user_id
        )

        invalid_sessions = [
            {
                "lecture_id": lecture_id,
                "study_date": "2099-01-11",
                "start_time": "09:00",
                "end_time": "10:00"
            },
            {
                "lecture_id": 99999,
                "study_date": "2099-01-11",
                "start_time": "10:00",
                "end_time": "11:00"
            }
        ]

        with self.assertRaises(ValueError):
            replace_incomplete_study_sessions(
                invalid_sessions,
                user_id=self.user_id
            )

        sessions = get_study_sessions(user_id=self.user_id)

        self.assertEqual(len(sessions), 2)

        session_ids = [session["id"] for session in sessions]

        self.assertIn(completed_id, session_ids)
        self.assertIn(incomplete_id, session_ids)

        completed_session = next(
            session for session in sessions
            if session["id"] == completed_id
        )

        self.assertEqual(completed_session["is_completed"], 1)


    def test_replace_incomplete_sessions_does_not_affect_other_users(self):
        my_lecture_id = add_lecture(
            self.subject_id,
            "My Lecture",
            120,
            user_id=self.user_id
        )

        other_lecture_id = add_lecture(
            self.other_subject_id,
            "Other Lecture",
            120,
            user_id=self.other_user_id
        )

        my_old_session_id = add_study_session(
            my_lecture_id,
            "2099-01-10",
            "09:00",
            "10:00",
            user_id=self.user_id
        )

        other_session_id = add_study_session(
            other_lecture_id,
            "2099-01-10",
            "11:00",
            "12:00",
            user_id=self.other_user_id
        )

        new_sessions = [
            {
                "lecture_id": my_lecture_id,
                "study_date": "2099-01-11",
                "start_time": "09:00",
                "end_time": "10:00"
            }
        ]

        inserted_count = replace_incomplete_study_sessions(
            new_sessions,
            user_id=self.user_id
        )

        my_sessions = get_study_sessions(user_id=self.user_id)
        other_sessions = get_study_sessions(
            user_id=self.other_user_id
        )

        self.assertEqual(inserted_count, 1)

        self.assertNotIn(
            my_old_session_id,
            [session["id"] for session in my_sessions]
        )

        self.assertEqual(len(my_sessions), 1)
        self.assertEqual(len(other_sessions), 1)

        self.assertEqual(
            other_sessions[0]["id"],
            other_session_id
        )

        self.assertEqual(
            other_sessions[0]["lecture_id"],
            other_lecture_id
        )


    def test_replace_incomplete_sessions_with_empty_list(self):
        lecture_id = add_lecture(
            self.subject_id,
            "Empty Schedule Lecture",
            120,
            user_id=self.user_id
        )

        completed_id = add_study_session(
            lecture_id,
            "2099-01-10",
            "09:00",
            "10:00",
            user_id=self.user_id
        )

        incomplete_id = add_study_session(
            lecture_id,
            "2099-01-10",
            "10:00",
            "11:00",
            user_id=self.user_id
        )

        complete_study_session(
            completed_id,
            user_id=self.user_id
        )

        inserted_count = replace_incomplete_study_sessions(
            [],
            user_id=self.user_id
        )

        sessions = get_study_sessions(user_id=self.user_id)

        self.assertEqual(inserted_count, 0)
        self.assertEqual(len(sessions), 1)
        self.assertEqual(sessions[0]["id"], completed_id)
        self.assertEqual(sessions[0]["is_completed"], 1)

        self.assertNotIn(
            incomplete_id,
            [session["id"] for session in sessions]
        )

    # =========================
    # Database Integrity Tests
    # =========================

    def test_database_integrity_and_schema_version(self):
        db.init_db()

        with closing(db.get_connection()) as conn:
            self.assertEqual(
                db.get_schema_version(conn), 3
            )

            self.assertEqual(
                len(db.get_tables(conn)), 9
            )

            self.assertEqual(
                conn.execute(
                    "PRAGMA foreign_keys"
                ).fetchone()[0],
                1
            )

            self.assertEqual(
                conn.execute(
                    "PRAGMA integrity_check"
                ).fetchone()[0],
                "ok"
            )

            self.assertEqual(
                conn.execute(
                    "PRAGMA foreign_key_check"
                ).fetchall(),
                []
            )

        self.assertEqual(
            len(get_subjects(user_id=self.user_id)), 1
        )


if __name__ == "__main__":
    unittest.main()
