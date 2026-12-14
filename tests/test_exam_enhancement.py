from contextlib import closing
from datetime import datetime

import pytest

import database.db as db

from database.operations import (
    add_user,
    add_subject,
    add_lecture,
    add_exam,
    get_exam_by_id,
    get_exams,
    get_lectures,
    update_exam,
    delete_exam,
)

from services.scheduler import generate_schedule


@pytest.fixture
def exam_data(tmp_path, monkeypatch):
    monkeypatch.setattr(
        db, "DB_PATH", tmp_path / "exam_test.db"
    )

    db.init_db()

    owner = add_user(
        "Student One",
        "student1@example.com",
        "test_hash_one"
    )

    other = add_user(
        "Student Two",
        "student2@example.com",
        "test_hash_two"
    )

    subject = add_subject(
        "Software Engineering",
        "CSCI313",
        user_id=owner
    )

    other_subject = add_subject(
        "Database Systems",
        "CSCI305",
        user_id=other
    )

    exam = add_exam(
        subject,
        "Final Exam",
        "2099-06-15",
        user_id=owner
    )

    other_exam = add_exam(
        other_subject,
        "Other Exam",
        "2099-06-20",
        user_id=other
    )

    return owner, other, subject, exam, other_exam


def test_get_owned_exam(exam_data):
    owner, _, subject, exam, _ = exam_data

    result = get_exam_by_id(
        exam, user_id=owner
    )

    assert result["id"] == exam
    assert result["subject_id"] == subject
    assert result["title"] == "Final Exam"
    assert result["exam_date"] == "2099-06-15"
    assert result["subject_name"] == "Software Engineering"


def test_get_other_users_exam(exam_data):
    owner, _, _, _, other_exam = exam_data

    assert get_exam_by_id(
        other_exam, user_id=owner
    ) is None


def test_get_missing_exam(exam_data):
    owner, _, _, _, _ = exam_data

    assert get_exam_by_id(
        999999, user_id=owner
    ) is None


def test_update_owned_exam(exam_data):
    owner, _, subject, exam, _ = exam_data

    assert update_exam(
        exam,
        "  Updated Final Exam  ",
        "2099-06-25",
        user_id=owner
    ) == 1

    result = get_exam_by_id(
        exam, user_id=owner
    )

    assert result["title"] == "Updated Final Exam"
    assert result["exam_date"] == "2099-06-25"
    assert result["subject_id"] == subject


def test_update_other_users_exam(exam_data):
    owner, other, _, _, other_exam = exam_data

    assert update_exam(
        other_exam,
        "Unauthorized Update",
        "2099-06-30",
        user_id=owner
    ) == 0

    result = get_exam_by_id(
        other_exam, user_id=other
    )

    assert result["title"] == "Other Exam"
    assert result["exam_date"] == "2099-06-20"


def test_update_missing_exam(exam_data):
    owner, _, _, _, _ = exam_data

    assert update_exam(
        999999,
        "Missing Exam",
        "2099-06-30",
        user_id=owner
    ) == 0


@pytest.mark.parametrize(
    "title", ["", "   ", None, 123]
)
def test_invalid_exam_title(exam_data, title):
    owner, _, _, exam, _ = exam_data

    before = get_exam_by_id(
        exam, user_id=owner
    )

    with pytest.raises(ValueError):
        update_exam(
            exam,
            title,
            "2099-06-25",
            user_id=owner
        )

    assert get_exam_by_id(
        exam, user_id=owner
    ) == before


@pytest.mark.parametrize(
    "exam_date",
    [
        "",
        None,
        123,
        "2099-02-30",
        "2099-13-01",
        "25/06/2099",
        "20990625",
        "2099-6-25"
    ]
)
def test_invalid_exam_date(exam_data, exam_date):
    owner, _, _, exam, _ = exam_data

    before = get_exam_by_id(
        exam, user_id=owner
    )

    with pytest.raises(ValueError):
        update_exam(
            exam,
            "Invalid Date Exam",
            exam_date,
            user_id=owner
        )

    assert get_exam_by_id(
        exam, user_id=owner
    ) == before


def test_delete_owned_exam(exam_data):
    owner, other, _, exam, other_exam = exam_data

    assert delete_exam(
        exam, user_id=owner
    ) == 1

    assert get_exam_by_id(
        exam, user_id=owner
    ) is None

    assert get_exam_by_id(
        other_exam, user_id=other
    ) is not None


def test_delete_other_users_exam(exam_data):
    owner, other, _, _, other_exam = exam_data

    assert delete_exam(
        other_exam, user_id=owner
    ) == 0

    assert get_exam_by_id(
        other_exam, user_id=other
    ) is not None


def test_delete_missing_exam(exam_data):
    owner, _, _, _, _ = exam_data

    assert delete_exam(
        999999, user_id=owner
    ) == 0


@pytest.mark.parametrize(
    "invalid_id",
    [0, -1, None, True, "1", 1.5, 2**63]
)
def test_invalid_exam_id(exam_data, invalid_id):
    owner, _, _, _, _ = exam_data

    with pytest.raises(ValueError):
        get_exam_by_id(
            invalid_id, user_id=owner
        )

    with pytest.raises(ValueError):
        update_exam(
            invalid_id,
            "Updated Exam",
            "2099-06-25",
            user_id=owner
        )

    with pytest.raises(ValueError):
        delete_exam(
            invalid_id, user_id=owner
        )


@pytest.mark.parametrize(
    "invalid_user",
    [0, -1, None, True, "1", 2**63]
)
def test_invalid_user_id(exam_data, invalid_user):
    _, _, _, exam, _ = exam_data

    with pytest.raises(ValueError):
        get_exam_by_id(
            exam, user_id=invalid_user
        )

    with pytest.raises(ValueError):
        update_exam(
            exam,
            "Updated Exam",
            "2099-06-25",
            user_id=invalid_user
        )

    with pytest.raises(ValueError):
        delete_exam(
            exam, user_id=invalid_user
        )


def test_updated_deadline_used_by_scheduler(exam_data):
    owner, _, subject, exam, _ = exam_data

    lecture = add_lecture(
        subject,
        "Lecture One",
        60,
        user_id=owner
    )

    availability = [{
        "study_date": "2099-06-15",
        "start_time": "10:00",
        "end_time": "11:00"
    }]

    def generate():
        return generate_schedule(
            get_lectures(user_id=owner),
            get_exams(user_id=owner),
            availability,
            [],
            current_datetime=datetime(
                2099, 6, 14, 9, 0
            )
        )

    before = generate()

    assert before["sessions"] == []

    assert update_exam(
        exam,
        "Updated Final Exam",
        "2099-06-16",
        user_id=owner
    ) == 1

    after = generate()

    assert len(after["sessions"]) == 1
    assert after["sessions"][0]["lecture_id"] == lecture
    assert after["sessions"][0]["study_date"] == "2099-06-15"


def test_deleted_exam_removed_from_scheduler(exam_data):
    owner, _, subject, exam, _ = exam_data

    add_lecture(
        subject,
        "Lecture One",
        60,
        user_id=owner
    )

    assert delete_exam(
        exam, user_id=owner
    ) == 1

    result = generate_schedule(
        get_lectures(user_id=owner),
        get_exams(user_id=owner),
        [{
            "study_date": "2099-06-16",
            "start_time": "10:00",
            "end_time": "11:00"
        }],
        [],
        current_datetime=datetime(
            2099, 6, 14, 9, 0
        )
    )

    assert len(result["sessions"]) == 1


def test_exam_operations_preserve_integrity(exam_data):
    owner, _, _, exam, _ = exam_data

    update_exam(
        exam,
        "Updated Exam",
        "2099-06-25",
        user_id=owner
    )

    delete_exam(
        exam, user_id=owner
    )

    with closing(db.get_connection()) as conn:
        assert conn.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
