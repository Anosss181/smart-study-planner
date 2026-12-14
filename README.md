
# Smart Study Planner
## Live Demo

[Visit Smart Study Planner](https://smartstudyplanner.pythonanywhere.com)

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Flask](https://img.shields.io/badge/Flask-Web_Framework-black)
![SQLite](https://img.shields.io/badge/SQLite-Database-blue)
![Testing](https://github.com/Anosss181/smart-study-planner/actions/workflows/python-tests.yml/badge.svg)

## Project Overview

Smart Study Planner is a web-based application designed
to help university students organize their academic
workload and manage their study time efficiently.

The system automatically generates study schedules
based on lecture durations, exam deadlines, and
student availability.

## Problem Statement

University students often struggle to balance multiple
courses, lectures, exam deadlines, and limited study time.

Smart Study Planner provides a centralized solution
for academic organization, automated scheduling,
and study progress tracking.

## Project Objectives

- Organize academic courses.
- Manage lectures and exam deadlines.
- Manage available study hours.
- Automatically generate study schedules.
- Prevent overlapping study sessions.
- Prioritize subjects based on exam deadlines.
- Track study progress.

## Implemented Features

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

| Technology | Purpose |
|------------|---------|
| Python | Backend development |
| Flask | Web framework |
| HTML | Frontend structure |
| CSS | User interface styling |
| Bootstrap | UI components |
| JavaScript | Interactive functionality |
| SQLite | Database |
| Pytest | Automated testing |
| Git | Version control |
| GitHub | Team collaboration |
| GitHub Projects | Project management |
| GitHub Actions | Continuous integration |

## Team Members

| Member | Role | Responsibilities |
|--------|------|------------------|
| Anas | Team Leader | Course management, project coordination, README, CI improvements, and integration |
| Hamza | Database Developer | Database design, lectures, exams, and ER diagram |
| Nour | Availability Developer | Study availability and time validation |
| Merna | Algorithm Developer | Scheduling algorithm, schedule page, testing, and algorithm documentation |
| Aliaa | Frontend and DevOps Developer | Shared UI, dashboard, progress tracking, CI, and GitHub templates |

## System Architecture

The application follows a modular architecture using
Flask Blueprints, HTML templates, service modules,
and SQLite database operations.

The presentation layer communicates with Flask routes.
The routes communicate with the database and scheduling
service to process requests.

## Project Structure

```text
smart-study-planner/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   ├── workflows/
│   └── pull_request_template.md
├── database/
│   ├── db.py
│   ├── operations.py
│   └── schema.sql
├── docs/
├── routes/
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
├── requirements.txt
└── README.md
```

## Database Design

The SQLite database contains six main tables:

| Table | Purpose |
|-------|---------|
| subjects | Stores academic courses |
| lectures | Stores lectures and durations |
| exams | Stores examination deadlines |
| availability | Stores date-specific study availability |
| weekly_availability | Stores recurring weekly availability |
| study_sessions | Stores generated sessions and completion status |

The database uses primary keys, foreign keys,
unique constraints, and validation constraints
to maintain data integrity.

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

### 6. Run the Application

```bash
python app.py
```

Open the application in your browser:

http://127.0.0.1:5000/

## How to Use

1. Open the dashboard.
2. Add academic courses.
3. Add lectures and exam deadlines.
4. Configure study availability.
5. Generate a study schedule.
6. Review generated study sessions.
7. Mark completed sessions.
8. Monitor study progress from the dashboard.

## Automated Testing

The project uses Pytest for automated testing.

Run the complete test suite:

```bash
python -m pytest -v
```

### Test Modules

| Test Module | Coverage Area |
|-------------|---------------|
| test_courses.py | Course management |
| test_database.py | Database operations |
| test_lectures.py | Lecture management |
| test_exams.py | Exam management |
| test_scheduler.py | Scheduling algorithm |
| test_schedule_integration.py | Scheduling integration |
| test_study_data.py | Academic data and input validation |

The latest verified CI run successfully executed
the automated test suite.

## Continuous Integration

GitHub Actions automatically runs on pushes
and pull requests.

The CI pipeline performs:

1. Repository checkout.
2. Python environment setup.
3. Dependency installation.
4. Python syntax validation.
5. Automated Pytest execution.

A failed automated test causes the CI workflow to fail.

[View GitHub Actions](https://github.com/Anosss181/smart-study-planner/actions)

## Documentation

- [Database ER Diagram](docs/database-erd.md)
- [Scheduling Algorithm Flowchart](docs/scheduling-flowchart.md)
- [Scheduling Logic](docs/scheduling-logic.md)
- [Scheduling Sequence Diagram](docs/scheduling-sequence-diagram.md)

## Project Management

The team uses GitHub Projects and GitHub Issues
to organize tasks and track development progress.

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

- main: Integrated application branch.
- feature/*: Feature development.
- fix/*: Bug fixes and improvements.
- docs/*: Documentation updates.

Changes are submitted through pull requests.

Automated testing and peer review should be performed
before merging changes into the main branch.

## Current Scope and Limitations

- The application is designed for local, single-user use.
- User registration and authentication are not implemented.
- Data is stored in a local SQLite database.
- User-specific data isolation is not supported.
- Advanced automatic rescheduling is outside the current scope.
- Public deployment is outside the current Phase 1 scope.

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

Future improvements will be determined according
to the course requirements and team priorities.

## Project Status

The core Phase 1 application has been implemented
and integrated into the main branch.

The automated CI pipeline is operational.

## Repository

https://github.com/Anosss181/smart-study-planner

## Deployment

The Smart Study Planner is deployed and available online using PythonAnywhere.

**Live Website:** https://smartstudyplanner.pythonanywhere.com

The deployed application currently uses SQLite for data storage.
---

Developed as a university Software Engineering
team project.
