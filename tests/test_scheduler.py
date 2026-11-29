
import unittest
from services.scheduler import generate_schedule


class TestScheduler(unittest.TestCase):

    def setUp(self):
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
            []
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
            existing
        )

        self.assertEqual(
            result["sessions"][0]["start_time"], "09:00"
        )
        self.assertEqual(
            result["sessions"][1]["start_time"], "11:00"
        )

    def test_insufficient_study_time(self):
        self.availability = [{
            "study_date": "2026-12-01",
            "start_time": "09:00",
            "end_time": "09:30"
        }]

        result = generate_schedule(
            self.lectures,
            self.exams,
            self.availability,
            []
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
            []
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
            []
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



if __name__ == "__main__":
    unittest.main()
