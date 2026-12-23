# Smart Study Planner

## Live Demo

[Visit Smart Study Planner](https://smartstudyplanner.pythonanywhere.com/)

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Flask](https://img.shields.io/badge/Flask-Web_Framework-black)
![SQLite](https://img.shields.io/badge/SQLite-Database-blue)
![Testing](https://github.com/Anosss181/smart-study-planner/actions/workflows/python-tests.yml/badge.svg)

## Project Overview

Smart Study Planner is a web-based application designed to help university students organize their academic workload and manage their study time efficiently.

The system automatically generates study schedules based on lecture durations, exam deadlines, and student availability.

The application supports multiple users, with authentication and user-specific data management.

## Problem Statement

University students often struggle to balance multiple courses, lectures, exam deadlines, and limited study time.

Smart Study Planner provides a centralized solution for academic organization, automated scheduling, and study progress tracking.

## Project Objectives

- Organize academic courses.
- Manage lectures and exam deadlines.
- Manage available study hours.
- Automatically generate study schedules.
- Prevent overlapping study sessions.
- Prioritize subjects based on exam deadlines.
- Track study progress.
- Provide secure user authentication and separate user data.

## Implemented Features

### User Authentication

- User registration and login.
- User authentication and session management.
- User-specific data isolation.
- Protected application routes.

### Course Management

- Add, view, edit, and delete courses.
- Validate required course information.
- Prevent duplicate course codes.
- Protect database relationships.

### Lecture and Exam Management

- Add lectures with study durations.
- Associate lectures with courses.
- Manage exam information and deadlines.
- Validate academic data.

### Study Availability

- Configure weekly study availability.
- Support date-specific availability.
- Save and retrieve availability information.
- Validate dates and time ranges.

### Automatic Schedule Generation

- Prioritize lectures based on exam deadlines.
- Divide lectures into manageable study sessions.
- Allocate sessions within available study hours.
- Prevent overlapping study sessions.
- Exclude past availability.
- Report remaining unscheduled study time.

### Dashboard and Progress Tracking

- Display total courses.
- Display upcoming exams.
- Display completed study sessions.
- Calculate study progress percentage.
- Mark study sessions as completed.
- Store progress in the database.

### User Interface

- Shared navigation sidebar.
- Consistent page layouts.
- Unified colors and typography.
- Styled forms and tables.
- Validation error messages.

## Technology Stack

| **Technology** | **Purpose** |
|---|---|
| Python 3.13 | Backend development |
| Flask 3.1.3 | Web framework |
| HTML | Frontend structure |
| CSS | User interface styling |
| Bootstrap | UI components |
| JavaScript | Interactive functionality |
| SQLite | Production database |
| PostgreSQL | Alternative database support |
| Pytest | Automated testing |
| Git | Version control |
| GitHub | Team collaboration |
| GitHub Projects | Project management |
| GitHub Actions | Continuous Integration and Deployment |
| PythonAnywhere | Production hosting |
| WSGI | Production application server |

## Team Members

| Member | Role | Responsibilities |
|---|---|---|
| Anas | Team Leader | Course management, project coordination, README, CI improvements, and integration |
| Hamza | Database Developer | Database design, lectures, exams, and ER diagram |
| Nour | Availability Developer | Study availability and time validation |
| Merna | Algorithm Developer | Scheduling algorithm, schedule page, testing, and algorithm documentation |
| Aliaa | Frontend and DevOps Developer | Shared UI, dashboard, progress tracking, CI, deployment, and GitHub templates |

## System Architecture

The application follows a modular architecture using Flask, routes, HTML templates, service modules, and database operations.

The presentation layer communicates with Flask routes. The routes handle application requests, authentication, and business logic.

The application uses a database layer to manage user accounts, academic information, study availability, and generated study sessions.

The application is deployed on PythonAnywhere using a WSGI configuration.

## Project Structure

```text
smart-study-planner/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   ├── scripts/
│   │   └── deploy.py
│   ├── workflows/
│   └── pull_request_template.md
├── database/
│   ├── db.py
│   ├── operations.py
│   ├── errors.py
│   └── schema_postgresql.sql
├── docs/
├── routes/
│   ├── auth.py
│   ├── courses.py
│   ├── exams.py
│   ├── lectures.py
│   ├── schedule.py
│   └── study_data.py
├── services/
│   └── scheduler.py
├── static/
│   ├── css/
│   └── js/
├── templates/
├── tests/
├── app.py
├── config.py
├── requirements.txt
└── README.md
```

## Database Design

The database manages user accounts and academic information.

The main tables include:

| Table | Purpose |
|---|---|
| users | Stores registered user accounts |
| subjects | Stores academic courses |
| lectures | Stores lectures and durations |
| exams | Stores examination deadlines |
| availability | Stores date-specific study availability |
| weekly_availability | Stores recurring weekly availability |
| study_sessions | Stores generated sessions and completion status |

The database uses primary keys, foreign keys, unique constraints, and validation constraints to maintain data integrity.

The application uses SQLite in production and also supports PostgreSQL through the `DATABASE_URL` environment variable.

## Installation and Setup

### Prerequisites

- Python 3.13 recommended
- Git
- VS Code recommended

### 1. Clone the Repository

```bash
git clone https://github.com/Anosss181/smart-study-planner.git
cd smart-study-planner
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Initialize the Database

```bash
python -m database.db
```

### 6. Configure Environment Variables

Configure the required application environment variables before running the application.

At minimum, provide a `SECRET_KEY` for the Flask application.

For PostgreSQL, configure `DATABASE_URL` with the database connection string. If it is not configured, the application uses its SQLite database configuration.

### 7. Run the Application

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000/
```

## How to Use

1. Register a new account or log in.
2. Open the dashboard.
3. Add academic courses.
4. Add lectures and exam deadlines.
5. Configure study availability.
6. Generate a study schedule.
7. Review generated study sessions.
8. Mark completed sessions.
9. Monitor study progress from the dashboard.

## Automated Testing

The project uses Pytest for automated testing.

Run the complete test suite:

```bash
python -m pytest -v
```

### Test Modules

| Test Module | Coverage Area |
|---|---|
| test_courses.py | Course management |
| test_database.py | Database operations |
| test_lectures.py | Lecture management |
| test_exams.py | Exam management |
| test_scheduler.py | Scheduling algorithm |
| test_schedule_integration.py | Scheduling integration |
| test_study_data.py | Academic data and input validation |
| test_postgresql.py | PostgreSQL database support |

The automated test suite runs through GitHub Actions as part of the CI pipeline.

## Continuous Integration and Deployment (CI/CD)

The project uses GitHub Actions to automate testing and deployment.

### Continuous Integration (CI)

Whenever code is pushed or a pull request is created, the workflow:

1. Checks out the repository.
2. Sets up Python 3.13.
3. Installs project dependencies.
4. Checks Python files using `compileall`.
5. Runs automated tests using `pytest`.

A failed automated test causes the CI workflow to fail.

### Continuous Deployment (CD)

After a successful test run, pushes to the `main` branch trigger automatic deployment:

1. The deployment script uploads project files to PythonAnywhere.
2. Unnecessary files, including local databases, virtual environments, and cache files, are excluded.
3. The PythonAnywhere web application is reloaded to apply the latest changes.

Deployment credentials are stored securely as GitHub Actions secrets:

- `PA_USERNAME`
- `PA_API_TOKEN`

**Deployment Status:** CI and CD are operational.

[View GitHub Actions](https://github.com/Anosss181/smart-study-planner/actions)

## Documentation

- [Database ER Diagram](docs/database-erd.md)
- [Scheduling Algorithm Flowchart](docs/scheduling-flowchart.md)
- [Scheduling Logic](docs/scheduling-logic.md)
- [Scheduling Sequence Diagram](docs/scheduling-sequence-diagram.md)

## Project Management

The team uses GitHub Projects and GitHub Issues to organize tasks and track development progress.

Project statuses include:

- Todo
- In Progress
- In Review
- Done

[Project Board](https://github.com/users/Anosss181/projects/2)

[Project Issues](https://github.com/Anosss181/smart-study-planner/issues)

[Pull Requests](https://github.com/Anosss181/smart-study-planner/pulls)

## Git Workflow

The project uses a branch-based development workflow.

- `main`: Integrated application branch.
- `feature/*`: Feature development.
- `fix/*`: Bug fixes and improvements.
- `docs/*`: Documentation updates.

Changes are submitted through pull requests.

Automated testing and peer review should be performed before merging changes into the main branch.

## Current Scope and Limitations

- The application supports user registration and authentication.
- User-specific data isolation is implemented to keep each user's data separate.
- The application is deployed on PythonAnywhere and accessible through the live demo.
- SQLite is used as the production database.
- PostgreSQL is also supported through the `DATABASE_URL` environment variable.
- Advanced features and additional improvements may be considered for future development.

## Project Milestones

### Phase 1

- Core application implementation.
- Database integration.
- Automatic scheduling.
- Progress tracking.
- GitHub collaboration.
- Automated testing.
- Continuous integration.
- Preliminary technical documentation.

Evaluation date: December 2, 2026.

### Phase 2

Future improvements will be determined according to the course requirements and team priorities.

## Project Status

The core application has been implemented and integrated into the main branch.

The application supports user authentication, user-specific data management, and automatic study scheduling.

The project is deployed and accessible online through PythonAnywhere.

The automated testing and deployment pipelines are operational.

## Repository

[Smart Study Planner on GitHub](https://github.com/Anosss181/smart-study-planner)

## Deployment

The Smart Study Planner is deployed and available online using PythonAnywhere.

**Live Website:** [https://smartstudyplanner.pythonanywhere.com/](https://smartstudyplanner.pythonanywhere.com/)

The deployed application currently uses SQLite for data storage.

---

Developed as a university Software Engineering team project.
