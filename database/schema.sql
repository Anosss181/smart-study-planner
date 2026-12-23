
-- =========================
-- Users
-- =========================

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    email TEXT NOT NULL COLLATE NOCASE UNIQUE,
    password_hash TEXT NOT NULL
);

-- =========================
-- User Preferences
-- =========================

CREATE TABLE IF NOT EXISTS user_preferences (
    user_id INTEGER PRIMARY KEY,
    session_duration INTEGER NOT NULL DEFAULT 60
        CHECK (session_duration BETWEEN 15 AND 180),
    break_duration INTEGER NOT NULL DEFAULT 10
        CHECK (break_duration BETWEEN 0 AND 60),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- =========================
-- Subjects
-- =========================

CREATE TABLE IF NOT EXISTS subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    code TEXT,
    UNIQUE (user_id, code),
    FOREIGN KEY (user_id) REFERENCES users(id)
);


-- =========================
-- Lectures
-- =========================

CREATE TABLE IF NOT EXISTS lectures (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    duration INTEGER NOT NULL CHECK (duration > 0),
    is_completed INTEGER NOT NULL DEFAULT 0
        CHECK (is_completed IN (0, 1)),
    FOREIGN KEY (subject_id) REFERENCES subjects(id)
);


-- =========================
-- Exams
-- =========================

CREATE TABLE IF NOT EXISTS exams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    exam_date TEXT NOT NULL,
    FOREIGN KEY (subject_id) REFERENCES subjects(id)
);


-- =========================
-- Availability
-- =========================

CREATE TABLE IF NOT EXISTS availability (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    study_date TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    CHECK (end_time > start_time),
    FOREIGN KEY (user_id) REFERENCES users(id)
);


-- =========================
-- Study Sessions
-- =========================

CREATE TABLE IF NOT EXISTS study_sessions (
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


-- =========================
-- Weekly Availability
-- =========================

CREATE TABLE IF NOT EXISTS weekly_availability (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    day TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,

    CHECK (
        day IN (
            'Sunday',
            'Monday',
            'Tuesday',
            'Wednesday',
            'Thursday',
            'Friday',
            'Saturday'
        )
    ),

    CHECK (end_time > start_time),
    FOREIGN KEY (user_id) REFERENCES users(id)
);


-- =========================
-- Availability Exceptions
-- =========================

CREATE TABLE IF NOT EXISTS availability_exceptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    exception_date TEXT NOT NULL,
    exception_type TEXT NOT NULL,
    start_time TEXT,
    end_time TEXT,

    CHECK (
        exception_type IN ('unavailable', 'override')
    ),

    CHECK (
        (
            exception_type = 'unavailable'
            AND start_time IS NULL
            AND end_time IS NULL
        )
        OR
        (
            exception_type = 'override'
            AND start_time IS NOT NULL
            AND end_time IS NOT NULL
            AND end_time > start_time
        )
    ),

    UNIQUE (user_id, exception_date),
    FOREIGN KEY (user_id) REFERENCES users(id)
);


-- =========================
-- Database Indexes
-- =========================

CREATE INDEX IF NOT EXISTS idx_subjects_user
ON subjects(user_id);

CREATE INDEX IF NOT EXISTS idx_lectures_subject
ON lectures(subject_id);

CREATE INDEX IF NOT EXISTS idx_exams_subject
ON exams(subject_id);

CREATE INDEX IF NOT EXISTS idx_exams_date
ON exams(exam_date);

CREATE INDEX IF NOT EXISTS idx_sessions_lecture
ON study_sessions(lecture_id);

CREATE INDEX IF NOT EXISTS idx_availability_user_date
ON availability(user_id, study_date);

CREATE INDEX IF NOT EXISTS idx_weekly_availability_user_day
ON weekly_availability(user_id, day);
