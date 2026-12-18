
import unittest
from datetime import datetime
from services.scheduler import generate_schedule


class TestScheduler(unittest.TestCase):

    def setUp(self):
        self.current_datetime = datetime(2026, 11, 30, 8, 0)

        self.lectures = [
            {
                "id": 1,
                "subject_id": 1,
                "title": "Python",
                "duration": 90,
                "is_completed": 0
            }
        ]

        self.exams = [
            {
                "subject_id": 1,
                "exam_date": "2026-12-10"
            }
        ]

        self.availability = [
            {
                "study_date": "2026-12-01",
                "start_time": "09:00",
                "end_time": "12:00"
            }
        ]

    def test_split_lecture_into_sessions(self):
        result = generate_schedule(
            self.lectures,
            self.exams,
            self.availability,
            [],
            current_datetime=self.current_datetime
        )

        self.assertEqual(len(result["sessions"]), 2)
        self.assertEqual(
            result["sessions"][0]["end_time"], "10:00"
        )
        self.assertEqual(
            result["sessions"][1]["end_time"], "10:30"
        )

    def test_prevent_existing_session_conflict(self):
        existing = [{
            "lecture_id": 99,
            "study_date": "2026-12-01",
            "start_time": "10:00",
            "end_time": "11:00"
        }]

        result = generate_schedule(
            self.lectures,
            self.exams,
            self.availability,
            existing,
            current_datetime=self.current_datetime
        )

        self.assertEqual(
            result["sessions"][0]["start_time"], "09:00"
        )
        self.assertEqual(
            result["sessions"][1]["start_time"], "11:00"
        )

    def test_insufficient_study_time(self):
        availability = [{
            "study_date": "2026-12-01",
            "start_time": "09:00",
            "end_time": "09:30"
        }]

        result = generate_schedule(
            self.lectures,
            self.exams,
            availability,
            [],
            current_datetime=self.current_datetime
        )

        self.assertEqual(
            result["unscheduled"][0]["remaining_minutes"], 60
        )

    def test_completed_lectures_are_ignored(self):
        self.lectures[0]["is_completed"] = 1

        result = generate_schedule(
            self.lectures,
            self.exams,
            self.availability,
            [],
            current_datetime=self.current_datetime
        )

        self.assertEqual(result["sessions"], [])

    def test_prevent_overlapping_availability(self):
        lectures = [
            {
                "id": 1,
                "subject_id": 1,
                "title": "Python",
                "duration": 180,
                "is_completed": 0
            }
        ]

        availability = [
            {
                "study_date": "2026-12-01",
                "start_time": "09:00",
                "end_time": "11:00"
            },
            {
                "study_date": "2026-12-01",
                "start_time": "10:00",
                "end_time": "12:00"
            }
        ]

        result = generate_schedule(
            lectures,
            self.exams,
            availability,
            [],
            current_datetime=self.current_datetime
        )

        sessions = sorted(
            result["sessions"],
            key=lambda s: s["start_time"]
        )

        for i in range(len(sessions) - 1):
            self.assertLessEqual(
                sessions[i]["end_time"],
                sessions[i + 1]["start_time"]
            )

    def test_past_availability_is_ignored(self):
        availability = [{
            "study_date": "2026-11-30",
            "start_time": "09:00",
            "end_time": "12:00"
        }]

        result = generate_schedule(
            self.lectures,
            self.exams,
            availability,
            [],
            current_datetime=datetime(2026, 12, 1, 10, 0)
        )

        self.assertEqual(result["sessions"], [])
        self.assertEqual(
            result["unscheduled"][0]["remaining_minutes"], 90
        )

    def test_current_day_availability_starts_from_current_time(self):
        availability = [{
            "study_date": "2026-12-01",
            "start_time": "09:00",
            "end_time": "12:00"
        }]

        result = generate_schedule(
            self.lectures,
            self.exams,
            availability,
            [],
            current_datetime=datetime(2026, 12, 1, 10, 30)
        )

        self.assertEqual(
            result["sessions"][0]["start_time"], "10:30"
        )

    def test_invalid_exam_date_does_not_crash_scheduler(self):
        exams = [{
            "subject_id": 1,
            "exam_date": "2026-15-40"
        }]

        result = generate_schedule(
            self.lectures,
            exams,
            self.availability,
            [],
            current_datetime=self.current_datetime
        )

        self.assertEqual(len(result["sessions"]), 2)

    def test_invalid_availability_date_does_not_crash_scheduler(self):
        availability = [{
            "study_date": "2026-15-40",
            "start_time": "09:00",
            "end_time": "12:00"
        }]

        result = generate_schedule(
            self.lectures,
            self.exams,
            availability,
            [],
            current_datetime=self.current_datetime
        )

        self.assertEqual(result["sessions"], [])
    def test_nearest_exam_gets_priority(self):
        lectures = [
            {
                "id": 1,
                "subject_id": 1,
                "title": "Python",
                "duration": 60,
                "is_completed": 0
            },
            {
                "id": 2,
                "subject_id": 2,
                "title": "Database",
                "duration": 60,
                "is_completed": 0
            }
        ]

        exams = [
            {
                "subject_id": 1,
                "exam_date": "2026-12-10"
            },
            {
                "subject_id": 2,
                "exam_date": "2026-12-05"
            }
        ]

        availability = [{
            "study_date": "2026-12-01",
            "start_time": "09:00",
            "end_time": "11:00"
        }]

        result = generate_schedule(
            lectures,
            exams,
            availability,
            [],
            current_datetime=self.current_datetime
        )

        self.assertEqual(
            result["sessions"][0]["lecture_id"], 2
        )
    def test_multiple_availability_slots(self):
        availability = [
            {
                "study_date": "2026-12-01",
                "start_time": "09:00",
                "end_time": "10:00"
            },
            {
                "study_date": "2026-12-01",
                "start_time": "14:00",
                "end_time": "15:00"
            }
        ]

        result = generate_schedule(
            self.lectures,
            self.exams,
            availability,
            [],
            current_datetime=self.current_datetime
        )

        sessions = result["sessions"]

        self.assertEqual(len(sessions), 2)
        self.assertEqual(sessions[0]["start_time"], "09:00")
        self.assertEqual(sessions[1]["start_time"], "14:00")

    def test_custom_session_duration(self):
        result = generate_schedule(
            self.lectures,
            self.exams,
            self.availability,
            [],
            session_minutes=30,
            current_datetime=self.current_datetime
        )

        sessions = result["sessions"]

        self.assertEqual(len(sessions), 3)
        self.assertEqual(sessions[0]["start_time"], "09:00")
        self.assertEqual(sessions[0]["end_time"], "09:30")
        self.assertEqual(sessions[1]["start_time"], "09:30")
        self.assertEqual(sessions[1]["end_time"], "10:00")
        self.assertEqual(sessions[2]["end_time"], "10:30")

    def test_repeated_schedule_generation(self):
        first_result = generate_schedule(
            self.lectures,
            self.exams,
            self.availability,
            [],
            current_datetime=self.current_datetime
        )

        existing_sessions = first_result["sessions"]

        second_result = generate_schedule(
            self.lectures,
            self.exams,
            self.availability,
            existing_sessions,
            current_datetime=self.current_datetime
        )

        self.assertEqual(second_result["sessions"], [])
        self.assertEqual(second_result["unscheduled"], [])

    def test_sessions_are_scheduled_before_exam_date(self):
        availability = [
            {
                "study_date": "2026-12-09",
                "start_time": "09:00",
                "end_time": "12:00"
            },
            {
                "study_date": "2026-12-10",
                "start_time": "09:00",
                "end_time": "12:00"
            },
            {
                "study_date": "2026-12-11",
                "start_time": "09:00",
                "end_time": "12:00"
            }
        ]

        result = generate_schedule(
            self.lectures,
            self.exams,
            availability,
            [],
            current_datetime=self.current_datetime
        )

        for session in result["sessions"]:
            self.assertLess(
                session["study_date"],
                "2026-12-10"
            )
    def test_existing_session_inside_availability(self):
        existing = [{
            "lecture_id": 99,
            "study_date": "2026-12-01",
            "start_time": "09:30",
            "end_time": "10:30"
        }]

        result = generate_schedule(
            self.lectures,
            self.exams,
            self.availability,
            existing,
            current_datetime=self.current_datetime
        )

        for session in result["sessions"]:
            self.assertTrue(
                session["end_time"] <= "09:30"
                or session["start_time"] >= "10:30"
            )

    def test_invalid_session_duration(self):
        for duration in [0, -30]:
            with self.subTest(duration=duration):
                with self.assertRaises(ValueError):
                    generate_schedule(
                        self.lectures,
                        self.exams,
                        self.availability,
                        [],
                        session_minutes=duration,
                        current_datetime=self.current_datetime
                    )
    def test_invalid_availability_time_range(self):
        availability = [
            {
                "study_date": "2026-12-01",
                "start_time": "12:00",
                "end_time": "09:00"
            }
        ]

        result = generate_schedule(
            self.lectures,
            self.exams,
            availability,
            [],
            current_datetime=self.current_datetime
        )

        self.assertEqual(result["sessions"], [])
        self.assertEqual(
            result["unscheduled"][0]["remaining_minutes"], 90
        )

    def test_break_duration_between_sessions(self):
        result = generate_schedule(
            self.lectures,
            self.exams,
            self.availability,
            [],
            break_minutes=10,
            current_datetime=self.current_datetime
        )

        self.assertEqual(len(result["sessions"]), 2)

        self.assertEqual(
            result["sessions"][0]["start_time"], "09:00"
        )
        self.assertEqual(
            result["sessions"][0]["end_time"], "10:00"
        )

        self.assertEqual(
            result["sessions"][1]["start_time"], "10:10"
        )
        self.assertEqual(
            result["sessions"][1]["end_time"], "10:40"
        )


    def test_break_respected_across_availability_slots(self):
        availability = [
            {
                "study_date": "2026-12-01",
                "start_time": "09:00",
                "end_time": "10:00"
            },
            {
                "study_date": "2026-12-01",
                "start_time": "10:05",
                "end_time": "12:00"
            }
        ]

        result = generate_schedule(
            self.lectures,
            self.exams,
            availability,
            [],
            break_minutes=10,
            current_datetime=self.current_datetime
        )

        self.assertEqual(len(result["sessions"]), 2)

        self.assertEqual(
            result["sessions"][0]["end_time"], "10:00"
        )
        self.assertEqual(
            result["sessions"][1]["start_time"], "10:10"
        )


    def test_does_not_add_extra_break_after_long_availability_gap(self):
        availability = [
            {
                "study_date": "2026-12-01",
                "start_time": "09:00",
                "end_time": "10:00"
            },
            {
                "study_date": "2026-12-01",
                "start_time": "11:00",
                "end_time": "12:00"
            }
        ]

        result = generate_schedule(
            self.lectures,
            self.exams,
            availability,
            [],
            break_minutes=10,
            current_datetime=self.current_datetime
        )

        self.assertEqual(len(result["sessions"]), 2)

        self.assertEqual(
            result["sessions"][0]["start_time"], "09:00"
        )
        self.assertEqual(
            result["sessions"][1]["start_time"], "11:00"
        )


    def test_break_does_not_exceed_availability(self):
        availability = [
            {
                "study_date": "2026-12-01",
                "start_time": "09:00",
                "end_time": "10:05"
            }
        ]

        result = generate_schedule(
            self.lectures,
            self.exams,
            availability,
            [],
            break_minutes=10,
            current_datetime=self.current_datetime
        )

        self.assertEqual(len(result["sessions"]), 1)
        self.assertEqual(
            result["sessions"][0]["end_time"], "10:00"
        )
        self.assertEqual(
            result["unscheduled"][0]["remaining_minutes"], 30
        )


    def test_break_respected_after_existing_session(self):
        existing = [{
            "lecture_id": 99,
            "study_date": "2026-12-01",
            "start_time": "09:00",
            "end_time": "10:00"
        }]

        result = generate_schedule(
            self.lectures,
            self.exams,
            self.availability,
            existing,
            break_minutes=10,
            current_datetime=self.current_datetime
        )

        self.assertTrue(result["sessions"])


        self.assertEqual(
            result["sessions"][0]["start_time"], "10:10"
        )


    def test_break_respected_when_availability_starts_during_break(self):
        existing = [{
            "lecture_id": 99,
            "study_date": "2026-12-01",
            "start_time": "09:00",
            "end_time": "10:00"
        }]

        availability = [{
            "study_date": "2026-12-01",
            "start_time": "10:05",
            "end_time": "12:00"
        }]

        result = generate_schedule(
            self.lectures,
            self.exams,
            availability,
            existing,
            break_minutes=10,
            current_datetime=self.current_datetime
        )

        self.assertEqual(
            result["sessions"][0]["start_time"], "10:10"
        )


    def test_break_between_different_lectures(self):
        lectures = [
            {
                "id": 1,
                "subject_id": 1,
                "duration": 45,
                "is_completed": False
            },
            {
                "id": 2,
                "subject_id": 1,
                "duration": 45,
                "is_completed": False
            },
            {
                "id": 3,
                "subject_id": 1,
                "duration": 45,
                "is_completed": False
            }
        ]

        result = generate_schedule(
            lectures,
            self.exams,
            self.availability,
            [],
            session_minutes=45,
            break_minutes=10,
            current_datetime=self.current_datetime
        )

        sessions = result["sessions"]

        self.assertEqual(len(sessions), 3)

        expected_times = [
            ("09:00", "09:45"),
            ("09:55", "10:40"),
            ("10:50", "11:35")
        ]

        actual_times = [
            (session["start_time"], session["end_time"])
            for session in sessions
        ]

        self.assertEqual(actual_times, expected_times)


    def test_invalid_break_duration(self):
        for duration in [-1, 61, 10.5, True, "10", None]:
            with self.subTest(duration=duration):
                with self.assertRaises(ValueError):
                    generate_schedule(
                        self.lectures,
                        self.exams,
                        self.availability,
                        [],
                        break_minutes=duration,
                        current_datetime=self.current_datetime
                    )


    def test_break_duration_between_sessions(self):
        result = generate_schedule(
            self.lectures,
            self.exams,
            self.availability,
            [],
            break_minutes=10,
            current_datetime=self.current_datetime
        )

        self.assertEqual(len(result["sessions"]), 2)

        self.assertEqual(
            result["sessions"][0]["start_time"], "09:00"
        )
        self.assertEqual(
            result["sessions"][0]["end_time"], "10:00"
        )

        self.assertEqual(
            result["sessions"][1]["start_time"], "10:10"
        )
        self.assertEqual(
            result["sessions"][1]["end_time"], "10:40"
        )

    def test_break_respected_across_availability_slots(self):
        availability = [
            {
                "study_date": "2026-12-01",
                "start_time": "09:00",
                "end_time": "10:00"
            },
            {
                "study_date": "2026-12-01",
                "start_time": "10:05",
                "end_time": "12:00"
            }
        ]

        result = generate_schedule(
            self.lectures,
            self.exams,
            availability,
            [],
            break_minutes=10,
            current_datetime=self.current_datetime
        )

        self.assertEqual(len(result["sessions"]), 2)

        self.assertEqual(
            result["sessions"][0]["end_time"], "10:00"
        )
        self.assertEqual(
            result["sessions"][1]["start_time"], "10:10"
        )

    def test_does_not_add_extra_break_after_long_availability_gap(self):
        availability = [
            {
                "study_date": "2026-12-01",
                "start_time": "09:00",
                "end_time": "10:00"
            },
            {
                "study_date": "2026-12-01",
                "start_time": "11:00",
                "end_time": "12:00"
            }
        ]

        result = generate_schedule(
            self.lectures,
            self.exams,
            availability,
            [],
            break_minutes=10,
            current_datetime=self.current_datetime
        )

        self.assertEqual(len(result["sessions"]), 2)

        self.assertEqual(
            result["sessions"][0]["start_time"], "09:00"
        )
        self.assertEqual(
            result["sessions"][1]["start_time"], "11:00"
        )

    def test_break_does_not_exceed_availability(self):
        availability = [
            {
                "study_date": "2026-12-01",
                "start_time": "09:00",
                "end_time": "10:05"
            }
        ]

        result = generate_schedule(
            self.lectures,
            self.exams,
            availability,
            [],
            break_minutes=10,
            current_datetime=self.current_datetime
        )

        self.assertEqual(len(result["sessions"]), 1)
        self.assertEqual(
            result["sessions"][0]["end_time"], "10:00"
        )
        self.assertEqual(
            result["unscheduled"][0]["remaining_minutes"], 30
        )


    def test_break_respected_after_existing_session(self):
        existing = [{
            "lecture_id": 99,
            "study_date": "2026-12-01",
            "start_time": "09:00",
            "end_time": "10:00"
        }]

        result = generate_schedule(
            self.lectures,
            self.exams,
            self.availability,
            existing,
            break_minutes=10,
            current_datetime=self.current_datetime
        )

        self.assertTrue(result["sessions"])
        self.assertEqual(
            result["sessions"][0]["start_time"], "10:10"
        )

    def test_break_respected_when_availability_starts_during_break(self):
        existing = [{
            "lecture_id": 99,
            "study_date": "2026-12-01",
            "start_time": "09:00",
            "end_time": "10:00"
        }]

        availability = [{
            "study_date": "2026-12-01",
            "start_time": "10:05",
            "end_time": "12:00"
        }]

        result = generate_schedule(
            self.lectures,
            self.exams,
            availability,
            existing,
            break_minutes=10,
            current_datetime=self.current_datetime
        )

        self.assertEqual(
            result["sessions"][0]["start_time"], "10:10"
        )

    def test_custom_session_duration(self):
        result = generate_schedule(
            self.lectures,
            self.exams,
            self.availability,
            [],
            session_minutes=45,
            break_minutes=10,
            current_datetime=self.current_datetime
        )

        self.assertEqual(len(result["sessions"]), 2)

        self.assertEqual(
            result["sessions"][0]["start_time"], "09:00"
        )
        self.assertEqual(
            result["sessions"][0]["end_time"], "09:45"
        )

        self.assertEqual(
            result["sessions"][1]["start_time"], "09:55"
        )
        self.assertEqual(
            result["sessions"][1]["end_time"], "10:40"
        )

    def test_break_between_different_lectures(self):
        lectures = [
            {
                "id": 1,
                "subject_id": 1,
                "duration": 45,
                "is_completed": False
            },
            {
                "id": 2,
                "subject_id": 1,
                "duration": 45,
                "is_completed": False
            },
            {
                "id": 3,
                "subject_id": 1,
                "duration": 45,
                "is_completed": False
            }
        ]

        result = generate_schedule(
            lectures,
            self.exams,
            self.availability,
            [],
            session_minutes=45,
            break_minutes=10,
            current_datetime=self.current_datetime
        )

        sessions = result["sessions"]

        self.assertEqual(len(sessions), 3)

        expected_times = [
            ("09:00", "09:45"),
            ("09:55", "10:40"),
            ("10:50", "11:35")
        ]

        actual_times = [
            (session["start_time"], session["end_time"])
            for session in sessions
        ]

        self.assertEqual(actual_times, expected_times)

    def test_invalid_session_duration(self):
        for duration in [0, -10, 14, 181, 60.5, True, "60", None]:
            with self.subTest(duration=duration):
                with self.assertRaises(ValueError):
                    generate_schedule(
                        self.lectures,
                        self.exams,
                        self.availability,
                        [],
                        session_minutes=duration,
                        current_datetime=self.current_datetime
                    )

    def test_invalid_break_duration(self):
        for duration in [-1, 61, 10.5, True, "10", None]:
            with self.subTest(duration=duration):
                with self.assertRaises(ValueError):
                    generate_schedule(
                        self.lectures,
                        self.exams,
                        self.availability,
                        [],
                        break_minutes=duration,
                        current_datetime=self.current_datetime
                    )



if __name__ == "__main__":
    unittest.main()
