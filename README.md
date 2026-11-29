# smart-study-planner
A smart study planning web application that automatically generates personalized study schedules based on academic deadlines and student availability




# Smart Study Planner

## Project Overview

Smart Study Planner is a web-based application designed
to help university students organize their study time,
manage academic subjects, and prepare for exams.

The system aims to generate study schedules based on
academic requirements and available study time.

## Problem Statement

University students often struggle with managing multiple
subjects, lectures, exam deadlines, and limited study time.

Smart Study Planner aims to solve this problem by providing
an organized and automated study planning system.

## Project Objectives

- Organize academic subjects.
- Manage lectures and exam dates.
- Manage available study time.
- Automatically generate study schedules.
- Track study progress.
- Improve students' time management.

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Backend programming |
| Flask | Web framework |
| HTML | Frontend structure |
| CSS | User interface styling |
| JavaScript | User interaction |
| SQLite | Database |
| Pytest | Automated testing |
| GitHub | Version control |
| GitHub Projects | Project management |
| GitHub Actions | Planned continuous integration |

## Team Members

| Member | Role | Responsibility |
|--------|------|----------------|
| Anas | Team Leader | Course Management and Project Management |
| Hamza | Database Developer | Database, Lectures and Exams |
| Nour | Availability Developer | Study Availability and Validation |
| Merna | Algorithm Developer | Automatic Schedule Generation |
| Aliaa | Frontend and DevOps Developer | Dashboard, Progress Tracking and CI |

## Phase 1 Features

### Implemented Features

- Course Management (CRUD)
- SQLite database integration
- Course input validation
- Duplicate course code prevention
- Database relationship validation
- Automated database and course management tests

### Features Under Development

- Lecture Management
- Exam Management
- Study Availability
- Automatic Schedule Generation
- Dashboard and Progress Tracking
- GitHub Actions CI

## System Architecture

The application follows a modular architecture using
Flask Blueprints, HTML templates, and SQLite.

The frontend communicates with Flask routes, which
use database operations to retrieve and modify data.

## Database Structure

The database contains five main tables:

- subjects
- lectures
- exams
- availability
- study_sessions

SQLite is used to provide lightweight and persistent
data storage.

## Installation and Setup

### Prerequisites

- Python
- Git
- VS Code (recommended)

### Clone the Repository

```bash
git clone https://github.com/Anosss181/smart-study-planner.git
cd smart-study-planner
```

### Create a Virtual Environment

```bash
python -m venv .venv
```

### Activate the Environment (Windows PowerShell)

```powershell
.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Initialize the Database

```bash
python -m database.db
```

### Run the Application

```bash
python app.py
```

Open the application at:

http://127.0.0.1:5000/

## Automated Testing

Run the automated tests using:

```bash
python -m pytest -v
```

### Verified Local Testing Results

| Test Suite | Passed |
|------------|--------|
| Course Management | 8/8 |
| Database | 10/10 |
| Total | 18/18 |

These results represent the locally tested course
management and database implementation.

## Agile Development Workflow

The project uses an Agile development approach.

Tasks are managed through GitHub Issues and GitHub Projects.

Project statuses:

- Backlog
- Todo
- In Progress
- In Review
- Done

## Git Workflow

- main: Stable application branch.
- feature/*: Feature development.
- fix/*: Bug fixes.
- docs/*: Documentation.

Team members work on separate branches and submit
pull requests linked to their assigned issues.

Changes should be reviewed and tested before merging
into the main branch.

## Project Milestones

### Phase 1

- Core application features.
- Database integration.
- GitHub collaboration.
- Automated testing.
- Continuous integration.
- Preliminary documentation.

Evaluation: December 2, 2026.

### Phase 2

- Authentication.
- Smart rescheduling.
- Weekly calendar.
- Advanced study analytics.
- Complete software requirements documentation.
- UML diagrams.
- Application deployment.

## Project Status

Phase 1 is currently under development.

## Repository

https://github.com/Anosss181/smart-study-planner
