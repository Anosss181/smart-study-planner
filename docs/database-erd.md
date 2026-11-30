
# Smart Study Planner — Database ER Diagram

## 1. Overview

The Smart Study Planner uses SQLite as its database engine
to store and manage academic information, student availability,
and personalized study schedules.

The database consists of six main tables:

- Subjects
- Lectures
- Exams
- Availability
- Study Sessions
- Weekly Availability

## 2. Entity Relationship Diagram (ERD)

```mermaid
%%{init: {
    "theme": "base",
    "themeVariables": {
        "background": "#FFFFFF",
        "primaryColor": "#F1F5F9",
        "primaryTextColor": "#1E293B",
        "primaryBorderColor": "#1E293B",
        "secondaryColor": "#E2E8F0",
        "secondaryTextColor": "#1E293B",
        "tertiaryColor": "#CCFBF1",
        "tertiaryTextColor": "#1E293B",
        "lineColor": "#2DD4BF",
        "textColor": "#1E293B",
        "mainBkg": "#F1F5F9",
        "attributeBackgroundColorOdd": "#F1F5F9",
        "attributeBackgroundColorEven": "#E2E8F0",
        "fontSize": "16px",
        "fontFamily": "Arial"
    }
}}%%

erDiagram

    SUBJECTS ||--o{ LECTURES : contains
    SUBJECTS ||--o{ EXAMS : has
    LECTURES ||--o{ STUDY_SESSIONS : scheduled_in

    SUBJECTS {
        INTEGER id PK
        TEXT name
        TEXT code UK
    }

    LECTURES {
        INTEGER id PK
        INTEGER subject_id FK
        TEXT title
        INTEGER duration
        INTEGER is_completed
    }

    EXAMS {
        INTEGER id PK
        INTEGER subject_id FK
        TEXT title
        TEXT exam_date
    }

    AVAILABILITY {
        INTEGER id PK
        TEXT study_date
        TEXT start_time
        TEXT end_time
    }

    WEEKLY_AVAILABILITY {
        INTEGER id PK
        TEXT day
        TEXT start_time
        TEXT end_time
    }

    STUDY_SESSIONS {
        INTEGER id PK
        INTEGER lecture_id FK
        TEXT study_date
        TEXT start_time
        TEXT end_time
        INTEGER is_completed
    }
```

## 3. Database Tables

| Table | Description |
|---|---|
| subjects | Stores academic subjects and course codes. |
| lectures | Stores lectures, study durations, and completion status. |
| exams | Stores exam titles and academic deadlines. |
| availability | Stores available study time slots. |
| study_sessions | Stores scheduled study sessions and completion status. |
| weekly_availability | Stores recurring weekly study availability by weekday and time range. |

## 4. Database Relationships

| Parent Table | Child Table | Relationship | Foreign Key |
|---|---|---|---|
| subjects | lectures | One-to-Many | subject_id |
| subjects | exams | One-to-Many | subject_id |
| lectures | study_sessions | One-to-Many | lecture_id |

### Relationship Explanation

- One subject can contain multiple lectures.
- One subject can have multiple exams.
- One lecture can have multiple study sessions.
- Each lecture belongs to exactly one subject.
- Each exam belongs to exactly one subject.
- Each study session belongs to exactly one lecture.

The availability and weekly_availability tables are
independent because they do not contain any foreign keys.

The availability table stores date-specific study time slots.

The weekly_availability table stores recurring weekday-based
time slots used by the scheduling algorithm.

The current implementation uses a shared single-user database
without user accounts or user-specific data isolation.

## 5. Database Constraints

The database implements the following constraints to maintain
data consistency and integrity:

- Primary keys uniquely identify records.
- Foreign keys enforce referential integrity.
- Subject codes must be unique when provided.
- Required fields cannot contain NULL values.
- Lecture duration must be greater than zero.
- Completion status must be either 0 or 1.
- End time must be greater than start time.
- Weekly availability days must be valid weekday names.

Dates are expected to use the YYYY-MM-DD format.

Times are expected to use the HH:MM format.

Calendar date and clock time validity require application-level
validation. The current database schema does not fully enforce
these formats.

## 6. Database Indexes

| Index | Table | Column |
|---|---|---|
| idx_lectures_subject | lectures | subject_id |
| idx_exams_subject | exams | subject_id |
| idx_exams_date | exams | exam_date |
| idx_sessions_lecture | study_sessions | lecture_id |

These indexes improve the performance of commonly used
database queries and relationships.

## 7. Design and Color Palette

The ER diagram follows the 60-30-10 UI/UX color principle.

| Percentage | Color | HEX Code | Purpose |
|---|---|---|---|
| 60% | Light Slate | #F1F5F9 | Main table backgrounds |
| 30% | Dark Slate | #1E293B | Text and table borders |
| 10% | Teal | #2DD4BF | Relationship lines and accents |

This color palette is intended to improve readability,
visual hierarchy, and contrast.

## 8. Database Testing Results

| Metric | Result |
|---|---|
| Total Tests | 10 |
| Passed Tests | 10 |
| Failed Tests | 0 |
| Errors | 0 |
| Test Pass Rate | 100% |
| Execution Time | 0.858 seconds |

All initial automated database unit tests passed successfully.

## 9. Implementation Details

| Property | Value |
|---|---|
| Project | Smart Study Planner |
| Database Engine | SQLite |
| Programming Language | Python |
| Web Framework | Flask |
| Total Tables | 6 |
| Foreign Key Relationships | 3 |
| Database Indexes | 4 |
| Original Database Developer | Hamza Ahmed |
| Weekly Availability Contributor | Nour Bahaa |
| Database Branch | feature/database-schema |
| ERD Branch | feature/database-erd |
| Weekly Availability Branch | feature/study-availability |
| Related Issue | #8 |
| Milestone | Phase 1 |

## 10. Related Commits

- fcbcc73 - Add Git ignore configuration.
- 3c35a19 - Implement SQLite database schema and connection.
- a80f95f - Implement database CRUD operations.
- 03a923b - Add 10 automated database unit tests.
- 93fd28e - Add database ER diagram and documentation.
- 5b67776 - Implement weekly study availability and schedule integration.

### Related Pull Requests

- PR #22 - SQLite Database.
- PR #23 - Entity Relationship Diagram.
- PR #26 - Lecture Management.
- PR #29 - Exam Management.
- PR #33 - Weekly Study Availability.

## 11. Implementation Status

- [x] Database design
- [x] Database connection
- [x] Database schema
- [x] Primary and foreign keys
- [x] Database constraints
- [x] Database indexes
- [x] CRUD operations
- [x] Automated database testing
- [x] Entity Relationship Diagram
- [x] Flask integration
- [ ] Code review
- [x] Database merged into main (PR #22)
- [x] ER diagram merged into main (PR #23)
- [x] Weekly availability integrated (PR #33)
- [x] ERD documentation synchronized with six-table schema
