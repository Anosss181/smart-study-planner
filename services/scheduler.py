
from datetime import date, datetime, timedelta


SESSION_MINUTES = 60


def generate_schedule(
    lectures,
    exams,
    availability,
    existing_sessions,
    session_minutes=SESSION_MINUTES,
    break_minutes=0,
    current_datetime=None,
):

    """
    Generate study sessions based on:
    - Lecture duration
    - Nearest exam deadline
    - Available study time
    - Existing study sessions
    """

    if current_datetime is None:
        current_datetime = datetime.now()

    if (
        type(session_minutes) is not int
        or not 15 <= session_minutes <= 180
    ):
        raise ValueError(
            "Session duration must be between 15 and 180."
        )
    if type(break_minutes) is not int or not 0 <= break_minutes <= 60:
        raise ValueError("Break duration must be between 0 and 60.")
    # Find the nearest valid exam date for each subject
    exam_dates = {}

    for exam in exams:
        subject_id = exam["subject_id"]

        try:
            exam_date = date.fromisoformat(exam["exam_date"])
        except (ValueError, TypeError):
            continue

        if (
            subject_id not in exam_dates
            or exam_date < exam_dates[subject_id]
        ):
            exam_dates[subject_id] = exam_date

    # Calculate already scheduled minutes for each lecture
    scheduled_minutes = {}

    for session in existing_sessions:
        lecture_id = session["lecture_id"]

        start = datetime.strptime(
            session["start_time"], "%H:%M"
        )
        end = datetime.strptime(
            session["end_time"], "%H:%M"
        )

        minutes = int((end - start).total_seconds() / 60)

        scheduled_minutes[lecture_id] = (
            scheduled_minutes.get(lecture_id, 0) + minutes
        )

    # Prepare available time slots
    slots = []

    for item in availability:

        try:
            study_date = date.fromisoformat(item["study_date"])
        except (ValueError, TypeError):
            continue

        if study_date < current_datetime.date():
            continue

        start = datetime.strptime(
            item["start_time"], "%H:%M"
        )
        end = datetime.strptime(
            item["end_time"], "%H:%M"
        )

        if study_date == current_datetime.date():
            cutoff = current_datetime.replace(
                second=0,
                microsecond=0
            )

            if current_datetime.second or current_datetime.microsecond:
                cutoff += timedelta(minutes=1)

            cutoff = cutoff.replace(
                year=1900,
                month=1,
                day=1
            )

            start = max(start, cutoff)

        if end <= start:
            continue

        slots.append({
            "date": study_date,
            "start": start,
            "end": end
        })

    slots.sort(key=lambda slot: (slot["date"], slot["start"]))

    # Merge overlapping availability slots
    merged_slots = []

    for slot in slots:
        if (
            merged_slots
            and merged_slots[-1]["date"] == slot["date"]
            and slot["start"] <= merged_slots[-1]["end"]
        ):
            merged_slots[-1]["end"] = max(
                merged_slots[-1]["end"],
                slot["end"]
            )
        else:
            merged_slots.append(slot.copy())

    slots = merged_slots

    # Remove time occupied by existing sessions
    free_slots = []

    for slot in slots:
        busy = []

        for session in existing_sessions:
            if session["study_date"] != slot["date"].isoformat():
                continue

            busy_start = datetime.strptime(
                session["start_time"], "%H:%M"
            )
            busy_end = datetime.strptime(
                session["end_time"], "%H:%M"
            )

            break_end = busy_end + timedelta(minutes=break_minutes)

            if busy_start < slot["end"] and break_end > slot["start"]:
                busy.append((
                    max(busy_start, slot["start"]),
                    min(break_end, slot["end"])
                ))

        busy.sort()

        current = slot["start"]

        for busy_start, busy_end in busy:
            if current < busy_start:
                free_slots.append({
                    "date": slot["date"],
                    "start": current,
                    "end": busy_start
                })

            current = max(current, busy_end)

        if current < slot["end"]:
            free_slots.append({
                "date": slot["date"],
                "start": current,
                "end": slot["end"]
            })

    # Sort incomplete lectures by nearest exam
    pending = [
        lecture for lecture in lectures
        if not lecture["is_completed"]
    ]

    pending.sort(
        key=lambda lecture: (
            exam_dates.get(lecture["subject_id"], date.max),
            lecture["id"]
        )
    )

    generated = []
    unscheduled = []
    last_session_end_by_date = {}

    # Allocate available time to lectures
    for lecture in pending:
        lecture_id = lecture["id"]

        remaining = (
            lecture["duration"]
            - scheduled_minutes.get(lecture_id, 0)
        )

        if remaining <= 0:
            continue

        deadline = exam_dates.get(
            lecture["subject_id"], date.max
        )

        for slot in free_slots:
            if remaining <= 0:
                break

            if slot["date"] >= deadline:
                continue

            next_allowed_start = last_session_end_by_date.get(
                slot["date"]
            )

            if next_allowed_start is not None:
                slot["start"] = max(
                    slot["start"],
                    next_allowed_start
                )

            while remaining > 0:
                available_minutes = int(
                    (slot["end"] - slot["start"]).total_seconds() / 60
                )

                if available_minutes <= 0:
                    break

                duration = min(
                    session_minutes,
                    remaining,
                    available_minutes
                )

                session_start = slot["start"]
                session_end = session_start + timedelta(minutes=duration)

                generated.append({
                    "lecture_id": lecture_id,
                    "study_date": slot["date"].isoformat(),
                    "start_time": session_start.strftime("%H:%M"),
                    "end_time": session_end.strftime("%H:%M")
                })

                remaining -= duration
                slot["start"] = session_end

                next_allowed_start = session_end + timedelta(
                    minutes=break_minutes
                )

                last_session_end_by_date[slot["date"]] = next_allowed_start
                slot["start"] = next_allowed_start

        if remaining > 0:
            unscheduled.append({
                "lecture_id": lecture_id,
                "remaining_minutes": remaining
            })

    return {
        "sessions": generated,
        "unscheduled": unscheduled
    }
