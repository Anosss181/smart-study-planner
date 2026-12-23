# Smart Study Planner - UML Class Diagram

## 1. Overview

The Smart Study Planner is a Flask-based web application that
manages academic subjects, lectures, exams, study availability,
personalized schedules, and study progress.

This document presents the logical UML class model for Phase 2.

The application primarily uses Python functions and Flask
Blueprints rather than implemented object-oriented domain classes.
Therefore, the classes below represent conceptual domain entities
and logical service abstractions mapped to existing source code.

The multi-user model reflects the final integrated application at `b33fba8`: nine domain entities, implemented authentication, user-scoped analytics, preferences and exceptions.

## 2. UML Class Diagram

```mermaid
%%{init: {
    "theme": "base",
    "themeVariables": {
        "background": "#FFFFFF",
        "primaryColor": "#F1F5F9",
        "primaryTextColor": "#1E293B",
        "primaryBorderColor": "#1E293B",
        "secondaryColor": "#E2E8F0",
        "tertiaryColor": "#CCFBF1",
        "lineColor": "#0F766E",
        "textColor": "#1E293B",
        "fontSize": "16px",
        "fontFamily": "Arial"
    }
}}%%

classDiagram
    direction TB

    class User {
        +int id
        +string username
        +string email
        -string password_hash
    }

    class UserPreferences {
        +int user_id
        +int session_duration
        +int break_duration
    }
    class AvailabilityException {
        +int id
        +int user_id
        +string exception_date
        +string exception_type
        +string start_time
        +string end_time
    }
    class Subject {
        +int id
        +int user_id
        +string name
        +string code
    }

    class Lecture {
        +int id
        +int subject_id
        +string title
        +int duration
        +bool is_completed
    }

    class Exam {
        +int id
        +int subject_id
        +string title
        +string exam_date
    }

    class Availability {
        +int id
        +int user_id
        +string study_date
        +string start_time
        +string end_time
    }

    class WeeklyAvailability {
        +int id
        +int user_id
        +string day
        +string start_time
        +string end_time
    }

    class StudySession {
        +int id
        +int lecture_id
        +string study_date
        +string start_time
        +string end_time
        +bool is_completed
    }

    class AuthenticationService {
        <<logical service>>
        +register_user()
        +authenticate_user(email, password)
    }

    class RequestGuard {
        <<module>>
        +protect_application(app)
        +login_required(view)
    }
    class DatabaseManager {
        <<module>>
        +get_connection()
        +init_db(legacy_owner)
    }

    class DatabaseOperations {
        <<module>>
        +add_user(username, email, password_hash)
        +get_user_by_id(user_id)
        +get_user_by_email(email)
        +add_subject(name, code, user_id)
        +get_subjects(user_id)
        +update_subject(subject_id, name, code, user_id)
        +delete_subject(subject_id, user_id)
        +add_lecture(subject_id, title, duration, user_id)
        +get_lectures(user_id)
        +update_lecture(lecture_id, title, duration, user_id)
        +delete_lecture(lecture_id, user_id)
        +add_exam(subject_id, title, exam_date, user_id)
        +get_exams(user_id)
        +update_exam(exam_id, title, exam_date, user_id)
        +delete_exam(exam_id, user_id)
        +get_availability(user_id)
        +get_weekly_availability(user_id)
        +get_availability_exceptions(user_id)
        +get_user_preferences(user_id)
        +update_user_preferences(session_duration, break_duration, user_id)
        +replace_incomplete_study_sessions(sessions, user_id)
        +get_study_sessions(user_id)
        +complete_study_session(session_id, user_id)
    }

    class SchedulerService {
        <<module>>
        +int SESSION_MINUTES
        +generate_schedule(lectures, exams, availability, existing_sessions, session_minutes, break_minutes, current_datetime)
    }

    class ProgressAnalytics {
        <<logical service>>
        +get_study_hours(user_id)
        +get_session_statistics(user_id)
        +get_course_progress(user_id)
    }

    User "1" -- "0..1" UserPreferences : configures
    User "1" -- "0..*" AvailabilityException : defines
    User "1" -- "0..*" Subject : owns
    User "1" -- "0..*" Availability : defines
    User "1" -- "0..*" WeeklyAvailability : defines

    Subject "1" -- "0..*" Lecture : contains
    Subject "1" -- "0..*" Exam : has
    Lecture "1" -- "0..*" StudySession : scheduled into

    RequestGuard ..> User : verifies identity
    RequestGuard ..> DatabaseOperations : account lookup
    AuthenticationService ..> User : authenticates
    AuthenticationService ..> DatabaseOperations : account lookup

    DatabaseOperations ..> DatabaseManager : uses

    DatabaseOperations ..> UserPreferences : manages
    DatabaseOperations ..> AvailabilityException : manages
    DatabaseOperations ..> User : manages
    DatabaseOperations ..> Subject : manages
    DatabaseOperations ..> Lecture : manages
    DatabaseOperations ..> Exam : manages
    DatabaseOperations ..> Availability : manages
    DatabaseOperations ..> WeeklyAvailability : manages
    DatabaseOperations ..> StudySession : manages

    SchedulerService ..> Lecture : reads
    SchedulerService ..> Exam : prioritizes by
    SchedulerService ..> UserPreferences : uses supplied durations
    SchedulerService ..> Availability : consumes prepared intervals
    SchedulerService ..> StudySession : generates

    ProgressAnalytics ..> Subject : summarizes
    ProgressAnalytics ..> Lecture : references
    ProgressAnalytics ..> StudySession : analyzes
```

## 3. Domain Model

| Logical Class | Responsibility | Database Table |
|---|---|---|
| User | Represents a student account and academic data owner. | users |
| UserPreferences | Stores study and break preferences. | user_preferences |
| AvailabilityException | Stores a dated exclusion or override. | availability_exceptions |
| Subject | Represents an academic course belonging to a user. | subjects |
| Lecture | Represents a lecture, duration, and completion status. | lectures |
| Exam | Represents an academic examination and deadline. | exams |
| Availability | Represents a date-specific available study interval. | availability |
| WeeklyAvailability | Represents recurring weekly availability. | weekly_availability |
| StudySession | Represents a scheduled lecture study interval. | study_sessions |

The domain model contains nine conceptual entities corresponding to the final database schema.

The Boolean completion attributes represent SQLite INTEGER
values restricted to 0 and 1.

Dates and times are stored as TEXT values in SQLite.

The minus sign on password_hash represents intended restricted
visibility in the logical model. It does not imply that a private
Python class attribute currently exists.

## 4. Associations and Multiplicity

| Source | Target | Multiplicity | Meaning |
|---|---|---|---|
| User | UserPreferences | 1 to 0..1 | One preference row at most; initialized for new accounts. |
| User | AvailabilityException | 1 to 0..* | At most one exception per date. |
| User | Subject | 1 to 0..* | A user can own multiple subjects. |
| User | Availability | 1 to 0..* | A user can define multiple study intervals. |
| User | WeeklyAvailability | 1 to 0..* | A user can define recurring availability. |
| Subject | Lecture | 1 to 0..* | A subject can contain multiple lectures. |
| Subject | Exam | 1 to 0..* | A subject can contain multiple exams. |
| Lecture | StudySession | 1 to 0..* | A lecture can have multiple study sessions. |

Every dependent record references exactly one parent.

Ordinary associations are used rather than composition because
the current database does not define automatic cascading deletion.

No inheritance relationships are introduced because no domain
class hierarchy exists in the current implementation.

## 5. Database Access Layer

### DatabaseManager

Source: database/db.py

Responsibilities:

- Establish SQLite or PostgreSQL database connections.
- Initialize the database schema.
- Enable foreign key enforcement.
- Support schema versioning and migration in Phase 2.

### DatabaseOperations

Source: database/operations.py

Responsibilities:

- Manage user account records.
- Manage subjects, lectures, and exams.
- Manage availability, weekly availability, exceptions and preferences.
- Transactionally replace incomplete study sessions.
- Create and retrieve study sessions.
- Update lecture and study session completion.
- Enforce user ownership in Phase 2 database operations.

The diagram presents selected public operations for readability.
The underlying implementation also includes database execution
helpers and additional retrieval and update functions.

In Phase 2, academic operations receive user_id as a
keyword-only argument in Python. UML signatures are simplified
to show the logical parameters.

## 6. Scheduler Service

Source: services/scheduler.py

The scheduler provides the generate_schedule function.

Inputs:

- Lectures.
- Exams.
- Available study intervals.
- Existing study sessions.
- Configurable session duration, defaulting to 60 minutes.
- Break duration (application preference defaults to 10 minutes).
- Optional current date and time.

Responsibilities:

- Identify incomplete lectures.
- Prioritize lectures by the nearest valid exam deadline.
- Merge overlapping availability intervals.
- Exclude past and already occupied study time.
- Allocate study sessions according to remaining lecture duration.
- Avoid generating sessions on or after the associated exam date.

The function returns generated sessions and unscheduled lecture
minutes. It does not directly write to the database.

The scheduling route resolves weekly availability and exceptions into dated intervals, reads preferences, and persists generated or replacement sessions while preserving completed sessions.

## 7. Progress Analytics

Source: database/operations.py and app.py on main.

ProgressAnalytics is a logical grouping of the existing functions:

- get_study_hours(user_id)
- get_session_statistics(user_id)
- get_course_progress(user_id)

Responsibilities:

- Calculate total, completed, and remaining study hours.
- Calculate completed and incomplete session counts.
- Calculate progress percentages for academic subjects.

Analytics functions require user_id and apply owner-scoped queries. The dashboard uses authenticated identity from Flask g.user.

No analytics implementation is modified by this documentation.

## 8. Application Integration

| Application Component | Source File |
|---|---|
| Dashboard and session routes | app.py |
| Authentication routes | routes/auth.py |
| Authentication service | services/auth_service.py |
| Authentication and CSRF guard | utils/auth_guard.py |
| Preferences | routes/settings.py |
| Course management | routes/courses.py |
| Lecture management API | routes/lectures.py |
| Exam management API | routes/exams.py |
| Study data and availability | routes/study_data.py |
| Scheduling and weekly calendar | routes/schedule.py |
| Scheduling algorithm | services/scheduler.py |
| Database operations | database/operations.py |
| Database initialization | database/db.py |
| Database schema | database/schema.sql |

Flask routes coordinate HTTP requests and database operations.
The scheduling route prepares inputs for the scheduler and
persists generated sessions using database operations.

### Implemented Authentication Component

AuthenticationService is a conceptual Phase 2 component
representing registration, login, logout, authenticated
identity retrieval, and access control.

Related issues: #44, #45, and #47.

Registration and password verification are implemented in services/auth_service.py; authentication routes handle sessions; utils/auth_guard.py enforces request protection and verified identity. UML signatures are simplified abstractions.

Database initialization supports an optional legacy_owner
argument for migration of existing academic records.

No authentication implementation is introduced by this document.

## 9. User Ownership

Direct ownership:

- User to Subject.
- User to Availability.
- User to WeeklyAvailability.
- User to UserPreferences.
- User to AvailabilityException.

Indirect ownership:

- Lecture through Subject.
- Exam through Subject.
- StudySession through Lecture and Subject.

Database ownership checks require the application to supply
a verified user identity.

Authentication and request-level authorization are integrated. The diagram describes conceptual entities, not literal Python classes.

## 10. UML Notation

| Notation | Meaning |
|---|---|
| + | Public conceptual attribute or operation. |
| - | Restricted conceptual attribute. |
| 1 | Exactly one associated entity. |
| 0..* | Zero or more associated entities. |
| Solid line | Domain association. |
| Dashed arrow | Logical dependency. |
| Module stereotype | Abstraction of an existing Python module. |
| Logical service stereotype | Abstraction of implemented functions. |

## 11. Design and Color Palette

The diagram retains the color palette used in the database ERD.

| Proportion | Color | HEX Code | Purpose |
|---|---|---|---|
| 60% | Light Slate | #F1F5F9 | Class backgrounds |
| 30% | Dark Slate | #1E293B | Text and borders |
| 10% | Dark Teal | #0F766E | Relationships and accents |

## 12. Source References

| Component | Reference |
|---|---|
| Final application baseline | b33fba8 |
| Multi-user database | feature/multi-user-database at 148bc34 |
| Database implementation | Draft PR #78 |
| Updated database ERD | Draft PR #85 |
| Progress analytics | PR #79 |
| System architecture | PR #81 |
| Related issue | #58 |
| Documentation branch | docs/class-diagram |
| Milestone | Phase 2 |
| Documentation author | Hamza Ahmed |

## 13. Implementation Status

- [x] Reviewed existing application functions.
- [x] Reviewed the Phase 2 database schema.
- [x] Identified all nine logical domain entities.
- [x] Documented attributes and data types.
- [x] Documented associations and multiplicities.
- [x] Documented database access operations.
- [x] Documented scheduling responsibilities.
- [x] Documented progress analytics responsibilities.
- [x] Documented integrated dependencies.
- [x] Included implemented authentication responsibilities.
- [x] Structural verification.
- [ ] Mermaid rendering verification.
- [ ] Team review and approval of final update.
- [ ] Final diagram update merge.
