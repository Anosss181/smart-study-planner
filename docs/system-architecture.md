
# Smart Study Planner - System Architecture

## 1. Architecture Overview

The Smart Study Planner follows a layered architecture consisting of a frontend presentation layer, Flask application layer, business logic layer, and SQLite database layer.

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
        APP["app.py - Flask Application"]

        subgraph Routes["Flask Routes / Blueprints"]
            DASH["Dashboard & Session Routes"]
            COURSES["Courses Blueprint"]
            LECTURES["Lectures API"]
            EXAMS["Exams API"]
            DATA["Study Data Blueprint"]
            SCHEDULE["Schedule Blueprint"]
        end
    end

    subgraph Business["Business Logic Layer"]
        SCHEDULER["Scheduler Service"]
        OPS["Database Operations"]
    end

    subgraph Database["Database Layer"]
        DB["SQLite Database"]
        TABLES["Subjects | Lectures | Exams | Availability | Weekly Availability | Study Sessions"]
    end

    U --> UI
    UI --> PAGES
    CSS --> UI
    JS -->|"POST complete session"| APP
    PAGES <-->|"HTTP Requests / Responses"| APP

    APP --> DASH
    APP --> COURSES
    APP --> LECTURES
    APP --> EXAMS
    APP --> DATA
    APP --> SCHEDULE

    DASH --> OPS
    COURSES --> OPS
    LECTURES --> OPS
    EXAMS --> OPS
    DATA --> OPS

    SCHEDULE --> SCHEDULER
    SCHEDULER --> OPS

    OPS <-->|"SQL Queries"| DB
    DB --- TABLES
```

## 3. Main Components

### Frontend Layer
- HTML templates rendered using Jinja2.
- Bootstrap and CSS for responsive styling.
- JavaScript handles frontend interactions, including completing study sessions.
- Shared layout is defined in `base.html`.

### Flask Application Layer
- `app.py` initializes the Flask application and database.
- Registers the application blueprints.
- Handles dashboard and study-session completion routes.

### Routes Layer
- `courses.py`: Subject management.
- `lectures.py`: Lecture management API.
- `exams.py`: Exam management API.
- `study_data.py`: Lectures, exams, and availability management.
- `schedule.py`: Weekly calendar and schedule generation.

### Business Logic Layer
- `scheduler.py`: Generates study sessions based on lecture durations, exam dates, availability, and existing sessions.
- `operations.py`: Provides database operations for all application features.

### Database Layer
- SQLite stores application data.
- `schema.sql` defines tables, relationships, constraints, and indexes.
- `db.py` manages database connections and initialization.

## 4. Main Data Flow

1. The user interacts with the frontend.
2. HTTP requests are sent to Flask routes.
3. Routes process requests and call database operations or the scheduler service.
4. The scheduler generates study sessions when requested.
5. Database operations execute SQL queries against SQLite.
6. Results are returned to Flask and displayed in the frontend.

## 5. Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- Bootstrap 5
- Jinja2
- Mermaid
