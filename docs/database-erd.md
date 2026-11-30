
# Smart Study Planner — Database ER Diagram

## 1. Overview

The Smart Study Planner uses SQLite as its database engine
to store and manage academic information, student availability,
and personalized study schedules.

The database consists of five main tables:

- Subjects
- Lectures
- Exams
- Availability
- Study Sessions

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

The availability table is independent because it does not
contain any foreign keys. It provides available time slots
for the scheduling algorithm.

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

Dates use the YYYY-MM-DD format.

Times use the HH:MM format.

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
| Total Tables | 5 |
| Foreign Key Relationships | 3 |
| Database Indexes | 4 |
| Developer | Hamza Ahmed |
| Development Branch | feature/database |
| Related Issue | #8 |
| Milestone | Phase 1 |

## 10. Related Commits

- 90a44c0 — Add Git ignore configuration.
- af5b5a1 — Implement SQLite database schema and connection.
- 2204ab7 — Implement database CRUD operations.
- 3725fdb — Add 10 automated database unit tests.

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
- [ ] Flask integration
- [ ] Code review
- [x] Database merged into main (PR #22)
- [ ] ER diagram merged into main
