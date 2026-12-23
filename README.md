# Smart Study Planner

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Flask](https://img.shields.io/badge/Flask-Web_Framework-black)
![Database](https://img.shields.io/badge/Database-SQLite%20%7C%20PostgreSQL-blue)
[![Python Tests and Deployment](https://github.com/Anosss181/smart-study-planner/actions/workflows/python-tests.yml/badge.svg)](https://github.com/Anosss181/smart-study-planner/actions/workflows/python-tests.yml)

**Live application:** [Smart Study Planner on PythonAnywhere](https://smartstudyplanner.pythonanywhere.com)

**Phase 2 status:** All assigned application features are integrated. Local regression, manual functional checks, the live smoke test and post-reload persistence checks passed as reported by the team leader. Final documentation review and acceptance are tracked in the [Phase 2 milestone](https://github.com/Anosss181/smart-study-planner/milestone/2).

Documentation baseline: 23 December 2026, tested application revision [`b33fba8`](https://github.com/Anosss181/smart-study-planner/commit/b33fba86cc0e8c3c12b0a91460c286404cd27cbc).

## Project Overview

Smart Study Planner is a multi-user web application developed for a university Software Engineering team project. It helps students organize courses, lectures and exams, define available study hours, generate personalized study schedules and monitor their progress.

The scheduler prioritizes academic deadlines, allocates work within available time and reports remaining unscheduled study time. Each student signs in to an independent account with separate academic records, availability, preferences and study progress.

## Implemented Features

| Area | Current functionality |
| --- | --- |
| Accounts | Registration, login, logout, password hashing and authenticated sessions. |
| Data isolation | User-scoped academic records, availability, preferences and analytics; ownership checks on protected operations. |
| Courses | Add, view, edit and delete eligible courses; validate input and enforce course-code uniqueness per account. |
| Lectures | Add, view, edit and delete eligible lectures; validate titles and durations and protect linked study sessions. |
| Exams | Add, view, edit and delete exams; validate exam dates and use updated deadlines in schedule generation. |
| Availability | Save dated and recurring weekly availability, manage multiple non-overlapping slots on a day, and exclude or override recurring hours for a specific date. Validate ranges and overlaps. |
| Schedule generation | Prioritize upcoming exams, exclude past availability, respect date exceptions and breaks, avoid overlaps and report unscheduled work. |
| Smart rescheduling | Regenerate incomplete sessions using current inputs while preserving completed sessions, avoiding duplicates and protecting updates transactionally. |
| Study preferences | Per-user study sessions of 15–180 minutes and breaks of 0–60 minutes; defaults of 60 and 10 minutes respectively. |
| Weekly calendar | Display scheduled sessions for the selected week and navigate between weeks. |
| Progress analytics | Track total, completed and remaining study time, session counts and course-level progress. |
| Responsive interface | Shared navigation, forms, authentication pages and responsive layouts. |
| Deployment | PythonAnywhere hosting, PostgreSQL support and a GitHub Actions test-and-deploy workflow. |

## Phase 2 Delivery Status

- Multiple availability slots and overlap validation ([#50](https://github.com/Anosss181/smart-study-planner/issues/50)), date exceptions ([#51](https://github.com/Anosss181/smart-study-planner/issues/51)) and smart rescheduling ([#52](https://github.com/Anosss181/smart-study-planner/issues/52)) are integrated.
- Availability saving and restart regression coverage are documented in [availability persistence](docs/availability-persistence.md). The original Phase 1 failure's root cause was not confirmed; current behavior and regression coverage were verified.
- User stories, use case, sequence and activity diagrams, updated scheduling flowchart, and deployment guide are available under `docs/`.
- Final Scrum records, documentation reconciliation and sign-off remain tracked in [#65](https://github.com/Anosss181/smart-study-planner/issues/65), [#76](https://github.com/Anosss181/smart-study-planner/issues/76) and [#77](https://github.com/Anosss181/smart-study-planner/issues/77).

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python 3.13, Flask | Application runtime and web framework |
| Jinja2, HTML, CSS, Bootstrap, JavaScript | Templates, presentation and interaction |
| SQLite | Default local database |
| PostgreSQL, psycopg | Optional PostgreSQL database backend |
| Werkzeug | Password hashing and web utilities |
| Pytest | Automated tests |
| Git, GitHub, GitHub Projects | Version control, collaboration and backlog management |
| GitHub Actions | Continuous integration and automated deployment |
| PythonAnywhere | Hosted application and WSGI environment |

## Team Members

| Member | GitHub | Phase 2 responsibilities |
| --- | --- | --- |
| Anas | [Anosss181](https://github.com/Anosss181) | Team leadership, registration, authentication, isolation, security tests, SRS, milestones, Scrum, shared deployment, README and final acceptance. |
| Hamza | [Hamzahmad6](https://github.com/Hamzahmad6) | Multi-user database, migration, lecture and exam management, ERD, class diagram and academic database tests. |
| Nour | [nournasr20](https://github.com/nournasr20) | Availability defect, multiple slots, exceptions, availability tests, user stories and use case diagram. |
| Merna | [MerIAmrR13](https://github.com/MerIAmrR13) | Custom session settings, smart rescheduling, scheduler and integration tests, behavioral diagrams. |
| Aliaa | [aliaa619](https://github.com/aliaa619) | Analytics, calendar, responsive UI, architecture, deployment diagrams, dashboard tests, CI/CD, hosting and deployment documentation. |

Responsibilities reflect the project's assigned work. All ten required Phase 2 feature issues (#44, #45, #48–#55) and the supporting data-isolation issue #47 are closed; final release sign-off remains separate.

## Architecture and Project Structure

The Flask application factory configures the application, initializes the database, registers Blueprints and applies authentication and CSRF protection. Routes connect Jinja templates and request handling to service modules and user-scoped database operations. The scheduler is separated from request handling.

```text
smart-study-planner/
├── .github/
│   ├── scripts/deploy.py
│   └── workflows/python-tests.yml
├── database/
│   ├── db.py
│   ├── errors.py
│   ├── operations.py
│   ├── schema.sql
│   └── schema_postgresql.sql
├── docs/
│   └── scrum/
├── routes/
│   ├── auth.py
│   ├── courses.py
│   ├── exams.py
│   ├── lectures.py
│   ├── schedule.py
│   ├── settings.py
│   └── study_data.py
├── services/
│   ├── auth_service.py
│   └── scheduler.py
├── static/
├── templates/
├── tests/
├── utils/
│   ├── auth_guard.py
│   └── auth_validation.py
├── app.py
├── config.py
├── requirements.txt
└── README.md
```

## Database Design and Security

Both supported database schemas define nine main tables:

| Table | Purpose / ownership |
| --- | --- |
| `users` | Account details and password hashes. |
| `user_preferences` | Per-user session and break durations. |
| `subjects` | Courses owned by a user. |
| `lectures` | Lectures belonging to a course. |
| `exams` | Exam deadlines belonging to a course. |
| `availability` | User-owned date-specific availability. |
| `weekly_availability` | User-owned recurring availability, including multiple slots per day. |
| `availability_exceptions` | User-owned date-specific exclusion or override of recurring hours. |
| `study_sessions` | Scheduled study sessions belonging to lectures. |

Course ownership determines access to associated lectures, exams and study sessions. Foreign keys, constraints and user-scoped queries protect relationships and data access. Account email addresses are normalized before registration and login.

- Passwords are hashed using Werkzeug rather than stored in plaintext.
- Flask sessions identify authenticated users; protected operations apply ownership checks and CSRF validation.
- Session cookies use HttpOnly and SameSite=Lax. Secure cookies are enabled when `APP_ENV=production`.
- The configured permanent session lifetime is eight hours. Debug mode is disabled by default.

SQLite is the default backend; setting `DATABASE_URL` selects PostgreSQL. SQLite schema version 3 includes user preferences and availability exceptions; the database module migrates supported earlier schemas. A populated legacy Phase 1 database requires an explicit owner for migration; back up old databases and do not assign legacy data to an arbitrary account. PostgreSQL initialization uses its separate schema and backfills missing preferences. These are distinct initialization/migration paths, not an automatic SQLite-to-PostgreSQL data transfer.

Production database credentials, session secrets and private data must never be committed. The [deployment guide](docs/DEPLOYMENT.md) identifies SQLite as the hosted backend. Anas reported that previously saved course data remained available after a PythonAnywhere application reload performed by Aliaa on 23 December 2026. Backup restoration and full infrastructure auditing were not performed in this check.

## Local Installation and Setup

### 1. Prerequisites and clone

Install Python 3.13 and Git. Clone the repository if you do not already have a local copy:

```bash
git clone https://github.com/Anosss181/smart-study-planner.git
cd smart-study-planner
python -m venv .venv
```

### 2. Activate the environment and install dependencies

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` and retry activation.

Linux/macOS:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Reinstall requirements after pulling changes that introduce new dependencies, including psycopg.

### 3. Configure a local development environment

Use a fresh development database file instead of an existing Phase 1 database or a production database. Generate a development-only secret for the current shell. Keep the same secret while running a local session; a new secret invalidates previously signed session cookies.

Windows PowerShell:

```powershell
Remove-Item Env:DATABASE_URL -ErrorAction SilentlyContinue
Remove-Item Env:TEST_DATABASE_URL -ErrorAction SilentlyContinue
$env:APP_ENV = "development"
$env:SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
$env:DB_PATH = (Join-Path (Get-Location) "database\development.db")
```

Linux/macOS:

```bash
unset DATABASE_URL TEST_DATABASE_URL
export APP_ENV=development
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_hex(32))')"
export DB_PATH="$PWD/database/development.db"
```

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Required Flask session-signing secret. |
| `APP_ENV` | Set to `production` for HTTPS-only session cookies in production. |
| `DB_PATH` | Optional SQLite file path; defaults to `database/study_planner.db`. |
| `DATABASE_URL` | Optional PostgreSQL connection URL; takes precedence over SQLite. |
| `TEST_DATABASE_URL` | Optional connection URL for a separate PostgreSQL test database. |

Do not reuse a production secret or connection URL locally. Environment values above are scoped to the current shell.

### 4. Initialize and run

```bash
python -m database.db
python app.py
```

Open [http://127.0.0.1:5000/](http://127.0.0.1:5000/). The application also initializes the configured database at startup. The local Flask server is for development, not a public production server.

## How to Use

1. Register a personal account and log in.
2. Add courses, lectures and upcoming exams.
3. Save recurring weekly availability or dated study hours; add multiple non-overlapping slots and date exceptions as needed.
4. Open Settings to choose study-session and break durations.
5. Generate a study schedule and inspect the weekly calendar.
6. Mark study sessions as completed and monitor dashboard analytics. Regenerate the schedule when inputs change; completed sessions are preserved.
7. Update academic data as needed and log out when finished.

## Automated Testing

Run the regression suite in a local development shell with no production database connection:

```bash
python -m pytest -q -rs --tb=short
```

Tests cover registration and authentication, CSRF and user data isolation, database operations and migrations, courses, lectures, exams, availability, scheduler behavior, settings, analytics and route integration.

Selected modules:

| Module | Coverage |
| --- | --- |
| [`test_registration.py`](tests/test_registration.py), [`test_authentication.py`](tests/test_authentication.py) | Account validation and session behavior |
| [`test_user_data_isolation.py`](tests/test_user_data_isolation.py), [`test_analytics_isolation.py`](tests/test_analytics_isolation.py) | Cross-account access and analytics isolation |
| [`test_database.py`](tests/test_database.py), [`test_migration.py`](tests/test_migration.py) | Database constraints and SQLite migration |
| [`test_postgresql.py`](tests/test_postgresql.py) | PostgreSQL connectivity, schema, preferences and constraints |
| [`test_academic_integration.py`](tests/test_academic_integration.py), [`test_study_data.py`](tests/test_study_data.py) | Academic data and availability integration |
| [`test_availability_regression.py`](tests/test_availability_regression.py), [`test_availability_restart.py`](tests/test_availability_restart.py), [`test_weekly_slot_clear.py`](tests/test_weekly_slot_clear.py) | Multiple slots, exceptions, persistence across processes and clearing weekly availability |
| [`test_scheduler.py`](tests/test_scheduler.py), [`test_schedule_integration.py`](tests/test_schedule_integration.py), [`test_settings.py`](tests/test_settings.py) | Scheduling, duration, breaks and saved preferences |
| [`test_dashboard.py`](tests/test_dashboard.py) | Dashboard and progress tracking |

### Verified regression and acceptance evidence

| Check | Result |
| --- | --- |
| Tested application revision | [`b33fba8`](https://github.com/Anosss181/smart-study-planner/commit/b33fba86cc0e8c3c12b0a91460c286404cd27cbc) |
| Local regression, 23 December 2026 | **423 passed, 51 subtests passed, 0 skipped, 0 failures** in 43.34 seconds |
| Local environment | Windows; Python 3.15.0; isolated SQLite fixtures and dedicated PostgreSQL 17 test database |
| Local manual testing | 15/15 reported categories passed (Anas); includes availability overlaps, both exception types, rescheduling and local restart persistence |
| CI/CD on current application revision | [Workflow run #209](https://github.com/Anosss181/smart-study-planner/actions/runs/51208281523): test and deployment jobs succeeded; CI uses Python 3.13 |
| Live smoke test | Registration, login and course data persistence between logins reported successful |
| Production reload persistence | Existing test course data remained available after authorized PythonAnywhere reload (Aliaa reloaded; Anas verified) |

Local results are based on terminal output and the team leader's reported browser checks. CI does not configure a PostgreSQL service, and a local Python 3.13 PostgreSQL run was not performed. The manual categories are not equivalent to individual verification of every SRS subcriterion; the detailed [acceptance report PR #109](https://github.com/Anosss181/smart-study-planner/pull/109) records coverage and remaining checks.

### PostgreSQL integration tests

Provision a disposable PostgreSQL test database whose name contains `test`, with a dedicated test account. Set `TEST_DATABASE_URL` in the current shell to its connection URL. Never use the production database or set the production `DATABASE_URL` for a test run. The test fixture initializes schema and may insert records into the test database.

Run the PostgreSQL module separately:

```bash
python -m pytest tests/test_postgresql.py -q -rs --tb=short
```

The fixture skips these cases when the test URL is absent and rejects an unsuitable database name or a test URL identical to the configured production URL. The test database must still be isolated independently; those safeguards do not replace proper database access controls.

## Continuous Integration and Deployment

The [GitHub Actions workflow](.github/workflows/python-tests.yml) runs on pushes and pull requests:

1. Check out the repository and configure Python 3.13.
2. Install the pinned requirements.
3. Validate Python syntax with `compileall`.
4. Run Pytest.
5. On a successful push to `main` only, execute the deployment job.
6. Upload tracked application files through the PythonAnywhere API, then reload the hosted website.

The [deployment script](.github/scripts/deploy.py) excludes local database files, environment files and virtual environments from uploads and retries rate-limited file requests. API credentials are supplied through GitHub Secrets (`PA_USERNAME`, `PA_API_TOKEN`). A failing test job prevents deployment. The workflow does not currently configure a PostgreSQL test service or install updated dependencies into the hosted virtual environment; dependency and hosting configuration changes need separate verification by the deployment maintainer.

Hosted application: <https://smartstudyplanner.pythonanywhere.com>

The main workflow succeeded for the tested revision, and the reported live smoke and post-reload persistence checks provide separate operational evidence. A successful deployment job alone does not establish all production security, performance or recovery criteria.

[View GitHub Actions](https://github.com/Anosss181/smart-study-planner/actions)

## Technical Documentation

| Document | Link |
| --- | --- |
| Software Requirements Specification | [SRS](docs/SRS.md) |
| Database design | [ER diagram](docs/database-erd.md) |
| UML class model | [Class diagram](docs/class-diagram.md) |
| User requirements | [User stories](docs/user-stories.md) · [Use case diagram](docs/use-case-diagram.md) |
| Scheduling and system behavior | [Phase 2 sequence diagrams](docs/phase2-sequence-diagrams.md) · [Activity diagrams](docs/activity-diagrams.md) · [Flowchart](docs/scheduling-flowchart.md) · [Scheduling logic](docs/scheduling-logic.md) |
| Availability | [Persistence verification](docs/availability-persistence.md) |
| System architecture | [Architecture diagram](docs/system-architecture.md) |
| Deployment architecture | [Deployment diagram](docs/uml-deployment-diagram.md) |
| DevOps | [CI/CD documentation](docs/ci-cd-workflow.md) · [Deployment guide](docs/DEPLOYMENT.md) |
| Agile planning | [Milestones and sprint goals](docs/milestones.md) · [Scrum records](docs/scrum/README.md) |
| Final acceptance | [Acceptance evidence and remaining checks](docs/final-acceptance.md) |

The links above were checked against the integrated repository. Earlier diagrams and dated planning documents may contain historical baseline descriptions; the current source, updated feature diagrams and acceptance evidence are authoritative for implementation status.

## Project Management and Contribution Workflow

- [Project board](https://github.com/users/Anosss181/projects/2)
- [Phase 2 milestone](https://github.com/Anosss181/smart-study-planner/milestone/2)
- [Issue tracker](https://github.com/Anosss181/smart-study-planner/issues)
- [Pull requests](https://github.com/Anosss181/smart-study-planner/pulls)

Work is assigned through issues, with focused branches such as `feature/*`, `fix/*`, `test/*`, `docs/*` and `devops/*`. Use focused atomic commits, run local tests, link the related issue in a pull request, obtain peer review and confirm CI results before merging. Keep the project board and Scrum records updated with actual progress, decisions and blockers.

Phase 1 delivered the core academic planning application. Phase 2 extends it with authenticated multi-user operation, enhanced scheduling and analytics, engineering documentation, testing and automated deployment. The application features are integrated; final delivery is subject to review of the documentation and completion or explicit disposition of remaining [system acceptance testing (#77)](https://github.com/Anosss181/smart-study-planner/issues/77) criteria.

---

Developed as a university Software Engineering team project.
