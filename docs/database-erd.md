# Smart Study Planner - Database ER Diagram

## 1. Overview

The Smart Study Planner uses SQLite to store academic information,
student availability, user accounts, and personalized study schedules.

Phase 2 extends the original single-user database into a multi-user
database architecture.

> Implementation status: Final SQLite schema version 3, verified against `database/schema.sql` and `database/db.py` at integrated application revision `b33fba8`. Optional PostgreSQL support uses a separate schema.

The Phase 2 database contains nine main tables:

- Users
- User Preferences
- Availability Exceptions
- Subjects
- Lectures
- Exams
- Availability
- Weekly Availability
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
        "lineColor": "#0F766E",
        "textColor": "#1E293B",
        "mainBkg": "#F1F5F9",
        "attributeBackgroundColorOdd": "#F1F5F9",
        "attributeBackgroundColorEven": "#E2E8F0",
        "fontSize": "16px",
        "fontFamily": "Arial"
    }
}}%%

erDiagram

    USERS ||--o| USER_PREFERENCES : configures
    USERS ||--o{ AVAILABILITY_EXCEPTIONS : defines
    USERS ||--o{ SUBJECTS : owns
    USERS ||--o{ AVAILABILITY : defines
    USERS ||--o{ WEEKLY_AVAILABILITY : defines

    SUBJECTS ||--o{ LECTURES : contains
    SUBJECTS ||--o{ EXAMS : has
    LECTURES ||--o{ STUDY_SESSIONS : scheduled_in

    USERS {
        INTEGER id PK
        TEXT username
        TEXT email UK
        TEXT password_hash
    }

    USER_PREFERENCES {
        INTEGER user_id PK, FK
        INTEGER session_duration "15-180; default 60"
        INTEGER break_duration "0-60; default 10"
    }

    AVAILABILITY_EXCEPTIONS {
        INTEGER id PK
        INTEGER user_id FK
        TEXT exception_date
        TEXT exception_type "unavailable or override"
        TEXT start_time "nullable"
        TEXT end_time "nullable"
    }

    SUBJECTS {
        INTEGER id PK
        INTEGER user_id FK
        TEXT name
        TEXT code "Unique per user when provided"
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
        INTEGER user_id FK
        TEXT study_date
        TEXT start_time
        TEXT end_time
    }

    WEEKLY_AVAILABILITY {
        INTEGER id PK
        INTEGER user_id FK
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

**Legend**

- PK: Primary Key.
- FK: Foreign Key.
- UK: Unique Key.
- Most relationships are one-to-many. User preferences use a shared primary/foreign key: at most one preference record per user; initialized on account creation.

The subjects table uses a composite unique constraint on
(user_id, code). Neither column is independently unique.

## 3. Database Tables

| Table | Description |
|---|---|
| users | Stores user accounts, unique email addresses, and password hashes. |
| user_preferences | Stores per-user session and break durations. |
| availability_exceptions | Stores one dated unavailable or override exception per user and date. |
| subjects | Stores user-owned academic subjects and course codes. |
| lectures | Stores lecture titles, study durations, and completion status. |
| exams | Stores exam titles and academic deadlines. |
| availability | Stores user-owned date-specific study time slots. |
| weekly_availability | Stores user-owned recurring weekly study availability. |
| study_sessions | Stores scheduled lecture sessions and completion status. |

## 4. Database Relationships

| Parent Table | Child Table | Cardinality | Foreign Key |
|---|---|---|---|
| users | user_preferences | One-to-Zero-or-One | user_id |
| users | availability_exceptions | One-to-Many | user_id |
| users | subjects | One-to-Many | user_id |
| users | availability | One-to-Many | user_id |
| users | weekly_availability | One-to-Many | user_id |
| subjects | lectures | One-to-Many | subject_id |
| subjects | exams | One-to-Many | subject_id |
| lectures | study_sessions | One-to-Many | lecture_id |

### Relationship Explanation

- A user has at most one preference record and can have multiple date exceptions (one per date).
- One user can own zero or more subjects.
- One user can define zero or more availability records.
- One user can define zero or more weekly availability records.
- One subject can contain zero or more lectures.
- One subject can contain zero or more exams.
- One lecture can have zero or more study sessions.
- Every child record belongs to exactly one parent record.

## 5. User Ownership and Data Isolation

### Direct Ownership

The following tables contain an explicit user_id foreign key:

- subjects
- availability
- weekly_availability
- user_preferences
- availability_exceptions

### Indirect Ownership

The following tables inherit ownership through existing relationships:

| Table | Ownership Path |
|---|---|
| lectures | lectures -> subjects -> users |
| exams | exams -> subjects -> users |
| study_sessions | study_sessions -> lectures -> subjects -> users |

This design avoids storing redundant user identifiers in dependent tables.

Database operations require an explicit user_id argument to scope
academic reads, updates, and deletions.

Ownership-aware joins and conditions prevent database operations
from accessing or modifying another user's academic records.

Application-level authentication must provide a verified user identity.
The database schema alone does not enforce request-level authorization.

## 6. Database Constraints

The database implements the following integrity constraints:

- All tables have INTEGER primary keys; user_preferences uses user_id as its shared primary/foreign key rather than AUTOINCREMENT.
- Foreign keys enforce referential integrity.
- User email addresses must be unique, using NOCASE collation.
- Usernames and password hashes cannot be NULL.
- Subject codes are unique per user when provided.
- The subjects table enforces UNIQUE (user_id, code).
- Required fields and foreign keys cannot contain NULL values.
- Lecture duration must be greater than zero.
- Lecture and study session completion values must be 0 or 1.
- Completion status defaults to 0.
- End time must be greater than start time.
- Weekly availability days must be valid weekday names.
- Preferences enforce session duration 15-180 and break duration 0-60 minutes, defaults 60 and 10.
- Exceptions are unique per user and date. Unavailable exceptions have no times; overrides require end time later than start time.

Dates are expected to use the YYYY-MM-DD format.

Times are expected to use the HH:MM format.

Calendar validity, time format, non-empty text, and password hashing
require appropriate application-level validation.

The schema does not enable automatic cascading deletion.
Referenced parent records cannot be deleted while dependent records
remain, with foreign key enforcement enabled.

## 7. Database Indexes

| Index | Table | Columns |
|---|---|---|
| idx_subjects_user | subjects | user_id |
| idx_lectures_subject | lectures | subject_id |
| idx_exams_subject | exams | subject_id |
| idx_exams_date | exams | exam_date |
| idx_sessions_lecture | study_sessions | lecture_id |
| idx_availability_user_date | availability | user_id, study_date |
| idx_weekly_availability_user_day | weekly_availability | user_id, day |

These seven explicitly declared indexes support ownership filtering,
foreign key lookups, date filtering, and scheduling queries.

SQLite also creates internal indexes for unique constraints.

## 8. Database Migration

Phase 2 migrates the original six-table database through the seven-table schema (version 1) to the final nine-table schema (version 3).

The migration implementation:

- Introduces the users table.
- Adds user ownership to existing academic data.
- Requires explicit ownership assignment for non-empty legacy databases.
- Preserves existing academic records and primary key values.
- Preserves relationships and AUTOINCREMENT sequences.
- Recreates the required database indexes.
- Uses a transaction to prevent partially applied migrations.
- Rolls back changes when migration fails.
- Performs database integrity and foreign key checks.
- Prevents repeated migration through schema versioning.

| Property | Value |
|---|---|
| Legacy Schema Version | 0 |
| Phase 2 Schema Version | 3 |
| Version Tracking | PRAGMA user_version |
| Migration Implementation | database/db.py |
| Schema Definition | database/schema.sql |

Deployment of migrated data requires an agreed legacy ownership policy.

## 9. Phase 1 and Phase 2 Comparison

| Component | Phase 1 | Phase 2 |
|---|---|---|
| Database Engine | SQLite | SQLite |
| Architecture | Single-user | Multi-user |
| Tables | 6 | 9 |
| Primary Keys | 6 | 9 |
| Foreign Key Relationships | 3 | 8 |
| Explicit Indexes | 4 | 7 |
| User Accounts | No | Supported by database |
| User Ownership | No | Direct and indirect |
| Subject Code Uniqueness | Global | Per user |
| Password Hash Storage | No | Yes |
| Schema Versioning | No | Yes |
| Versioned Migration | No | Yes |
| Transactional Migration Rollback | No | Yes |

## 10. Design and Color Palette

The diagram retains the 60-30-10 UI/UX color design principle
introduced during Phase 1.

| Proportion | Color | HEX Code | Purpose |
|---|---|---|---|
| 60% | Light Slate | #F1F5F9 | Main table backgrounds |
| 30% | Dark Slate | #1E293B | Text and table borders |
| 10% | Dark Teal | #0F766E | Relationship lines and accents |

Dark teal replaces the original bright teal to improve
relationship-line contrast against light backgrounds.

## 11. Database Testing Results

| Test Suite | Passed | Failed |
|---|---:|---:|
| Original Phase 1 Database Tests | 10 | 0 |
| Phase 2 Database Tests - Issue #46 | 30 | 0 |
| Phase 2 Migration Tests - Issue #46 | 12 | 0 |
| Issue #46 Combined Results | 42 | 0 |

The Phase 2 database and migration tests passed on the implementation
branch associated with Draft PR #78.

Testing covers user ownership, data isolation, database constraints,
migration integrity, and transactional rollback.

Additional lecture management tests are maintained on the separate
Issue #48 feature branch.

Final local regression: 423 tests and 51 subtests passed, including all six local PostgreSQL tests. See [final acceptance](final-acceptance.md).

## 12. Implementation Details

| Property | Value |
|---|---|
| Project | Smart Study Planner |
| Database Engine | SQLite |
| Programming Language | Python |
| Web Framework | Flask |
| Total Tables | 9 |
| Foreign Key Relationships | 8 |
| Explicit Database Indexes | 7 |
| Schema Version | 3 |
| Original Database Developer | Hamza Ahmed |
| Weekly Availability Contributor | Nour Bahaa |
| Database Branch | feature/multi-user-database |
| ERD Branch | docs/update-phase2-erd |
| Related Issues | #46, #57 |
| Milestone | Phase 2 |

## 13. Related Development History

### Phase 1

- fcbcc73 - Add Git ignore configuration.
- 3c35a19 - Implement SQLite database schema and connection.
- a80f95f - Implement database CRUD operations.
- 03a923b - Add 10 automated database unit tests.
- 93fd28e - Add database ER diagram and documentation.
- 5b67776 - Implement weekly study availability and schedule integration.

### Phase 2

- e93ba27 - Implement multi-user database schema and safe migration.
- fc6eea4 - Implement user management and user-scoped database operations.
- 148bc34 - Expand database tests and add migration rollback coverage.

### Related Pull Requests

- PR #22 - SQLite Database.
- PR #23 - Entity Relationship Diagram.
- PR #26 - Lecture Management.
- PR #29 - Exam Management.
- PR #33 - Weekly Study Availability.
- PR #78 - Multi-user Database, Migration and Data Isolation (Draft).

## 14. Implementation Status

- [x] Multi-user database design.
- [x] Users table.
- [x] Direct and indirect user ownership.
- [x] Updated primary and foreign key relationships.
- [x] Composite subject code uniqueness.
- [x] Updated database indexes.
- [x] Schema versioning.
- [x] Transactional database migration.
- [x] User-scoped database operations.
- [x] Targeted database and migration testing.
- [x] Phase 2 ER diagram documentation.
- [x] Authentication integration.
- [x] Full application regression testing.
- [x] Final Phase 2 database merge.
- [x] Preferences and date exceptions included in final schema.
- [ ] Review and approval of final ERD update.
