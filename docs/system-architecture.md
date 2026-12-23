
# Smart Study Planner - System Architecture

## 1. Architecture Overview

The Smart Study Planner follows a layered architecture consisting of a frontend presentation layer, Flask application layer, business logic layer, and a database layer supporting SQLite (default/production) or PostgreSQL.

## 2. System Architecture Diagram

```mermaid
flowchart TB
    U["Student / User"]

    subgraph Frontend["Frontend Layer"]
        UI["HTML Templates + Jinja2"]
        CSS["CSS + Bootstrap"]
        JS["JavaScript"]
        PAGES["Dashboard, Courses, Lectures, Exams, Availability, Schedule"]
    end

    subgraph Backend["Flask Application Layer"]
        APP["app.py - create_app()"]
        GUARD["Authentication / CSRF guard"]

        subgraph Routes["Flask Routes / Blueprints"]
            AUTH["Registration / Login / Logout"]
            SETTINGS["Study Preferences"]
            DASH["Dashboard & Session Routes"]
            COURSES["Courses Blueprint"]
            LECTURES["Lectures API"]
            EXAMS["Exams API"]
            DATA["Study Data Blueprint"]
            SCHEDULE["Schedule Blueprint"]
        end
    end

    subgraph Business["Business Logic Layer"]
        AUTHSVC["Authentication Service"]
        SCHEDULER["Scheduler Service"]
        OPS["Database Operations"]
    end

    subgraph Database["Database Layer"]
        DB["Database connection and initialization"]
        SQLITE[("SQLite - default / production")]
        PG[("PostgreSQL - optional")]
        TABLES["Users, Preferences, Subjects, Lectures, Exams, Availability, Weekly Availability, Exceptions, Study Sessions"]
    end

    U --> UI
    UI --> PAGES
    CSS --> UI
    JS -->|"POST complete session"| APP
    PAGES <-->|"HTTP Requests / Responses"| APP

    APP --> GUARD
    GUARD --> AUTH
    GUARD --> SETTINGS
    GUARD --> DASH
    GUARD --> COURSES
    GUARD --> LECTURES
    GUARD --> EXAMS
    GUARD --> DATA
    GUARD --> SCHEDULE

    AUTH --> AUTHSVC
    AUTHSVC --> OPS
    GUARD --> OPS
    SETTINGS --> OPS
    DASH --> OPS
    COURSES --> OPS
    LECTURES --> OPS
    EXAMS --> OPS
    DATA --> OPS

    SCHEDULE <-->|"Compute sessions"| SCHEDULER
    SCHEDULE -->|"Read inputs / persist sessions"| OPS

    OPS <-->|"SQL Queries"| DB
    DB --> SQLITE
    DB --> PG
    SQLITE --- TABLES
    PG --- TABLES
```

## 3. Main Components

### Frontend Layer
- HTML templates rendered using Jinja2.
- Bootstrap and CSS for responsive styling.
- JavaScript handles frontend interactions, including completing study sessions.
- Shared layout is defined in `base.html`.

### Flask Application Layer
- `app.py` initializes the Flask application and database.
- Registers application blueprints, including authentication and settings.
- `utils/auth_guard.py` verifies identity and enforces CSRF protection.
- Handles dashboard and study-session completion routes.

### Routes Layer
- `auth.py`: Registration, login, logout.
- `settings.py`: Per-user session and break preferences.
- `courses.py`: Subject management.
- `lectures.py`: Lecture management API.
- `exams.py`: Exam management API.
- `study_data.py`: Lectures, exams, and availability management.
- `schedule.py`: Weekly calendar and schedule generation.

### Business Logic Layer
- `auth_service.py`: Account registration and authentication.
- `scheduler.py`: Generates sessions using lecture durations, exam deadlines, prepared availability, existing sessions and preferences. Rescheduling and persistence are coordinated by the schedule route.
- `operations.py`: Provides database operations for all application features.

### Database Layer
- SQLite is default and production; `DATABASE_URL` selects optional PostgreSQL.
- `schema.sql` and `schema_postgresql.sql` define their respective schemas, with nine logical tables.
- `db.py` manages database connections and initialization.

## 4. Main Data Flow

1. The user interacts with the frontend.
2. Requests pass through Flask authentication and CSRF protection; public authentication routes are handled appropriately.
3. Protected routes use authenticated owner identity and call database operations or the scheduler service.
4. The scheduler generates study sessions when requested.
5. The schedule route persists sessions; database operations execute user-scoped SQL queries against the configured backend.
6. Results are returned to Flask and displayed in the frontend.

## 5. Technologies Used

- Python
- Flask
- SQLite and optional PostgreSQL
- HTML
- CSS
- JavaScript
- Bootstrap 5
- Jinja2
- Mermaid
