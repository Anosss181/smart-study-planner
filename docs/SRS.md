# Smart Study Planner — Software Requirements Specification (SRS)

| Document information | Value |
|---|---|
| Project | Smart Study Planner |
| Phase | Phase 2 — Comprehensive Engineering, Agile & DevOps |
| Version | 1.1 (final implementation update) |
| Date | 2026-12-23 |
| Document owner | Anas — Team Leader |
| Related issue | [#56](https://github.com/Anosss181/smart-study-planner/issues/56) |
| Historical implementation baseline | [`d0f8daa`](https://github.com/Anosss181/smart-study-planner/commit/d0f8daaa8c642895769713bb4462b0a6f18b96af), following [PR #97](https://github.com/Anosss181/smart-study-planner/pull/97) |

## 1. Introduction

### 1.1 Purpose

This SRS specifies the functional and non-functional requirements, business rules, interfaces, constraints and acceptance criteria for Smart Study Planner. It provides a common reference for developers, testers, the project leader and academic evaluators during Phase 2 development and final acceptance.

### 1.2 Problem statement

University students must balance courses, lectures, examinations and limited study time. Manually preparing study plans can result in conflicting sessions, missed deadlines and difficulty monitoring progress. Smart Study Planner organizes academic records and generates personalized study plans from the student's available time and academic workload.

### 1.3 Scope

The system is a browser-based, multi-user study planner. It supports individual accounts, academic management, availability management, automatic study scheduling, session completion, progress analytics and a weekly calendar. Phase 2 extends this foundation with multiple availability slots, date-specific exceptions, personalized session settings and smart rescheduling. The final release must be accessible online and supported by automated testing and deployment.

The system does not include institutional learning-management integration, automatic examination imports, payments, social features, native mobile applications or an administrative user-management portal. These are outside the current agreed Phase 2 issue scope.

### 1.4 Definitions

| Term | Meaning |
|---|---|
| Subject / course | An academic subject owned by a student. |
| Lecture | A study item associated with a course and a required duration in minutes. |
| Exam | An assessment associated with a course and a calendar-date deadline. |
| Availability slot | A time interval during which a student can study. |
| Weekly availability | Availability repeated on selected weekdays. |
| Availability exception | A planned date-specific override or exclusion of recurring availability. |
| Study session | A scheduled time interval allocated to a lecture. |
| CSRF | Cross-Site Request Forgery. |
| CI/CD | Continuous Integration and Continuous Delivery/Deployment; this project requires automated deployment. |
| SRS | Software Requirements Specification. |

## 2. Overall description

### 2.1 Stakeholders and actors

| Stakeholder / actor | Role |
|---|---|
| Visitor | Opens registration and login pages before authentication. |
| Registered student | Manages personal academic data, availability, schedule and progress. |
| Anas | Team leadership, authentication, isolation, security testing, SRS, project planning and acceptance. |
| Hamza | Database design, migration, lecture/exam management and academic tests. |
| Nour | Availability management, availability validation, related tests, user stories and use case documentation. |
| Merna | Scheduling and rescheduling, session preferences, scheduler tests and behavioral diagrams. |
| Aliaa | Dashboard, calendar, responsive UI, architecture, deployment and CI/CD. |
| Academic evaluator | Reviews the system, requirements, engineering evidence and final demonstration. |

The student and unauthenticated visitor are application actors. Developers and evaluators are project stakeholders, not privileged application roles. The deployment platform and GitHub Actions are supporting external systems.

### 2.2 Product perspective and architecture

The application uses Python, Flask, Jinja2, HTML, CSS, Bootstrap, JavaScript and SQLite. Flask blueprints coordinate HTTP requests. The application factory `create_app()` initializes the database, registers routes and applies authentication and access checks. Authentication logic resides in `services/auth_service.py` and `utils/auth_validation.py`; request protection is provided by `utils/auth_guard.py`. Academic persistence uses `database/operations.py`, and the scheduling service in `services/scheduler.py` produces sessions from prepared availability and academic deadlines. The scheduling route persists generated sessions. GitHub Actions runs automated tests.

### 2.3 Operating environment and constraints

- Python 3.13 is the repository CI baseline; other Python versions require compatibility verification.
- A web browser with HTML, CSS and JavaScript support is required for the full interface.
- SQLite is the default and deployed database; PostgreSQL is supported through DATABASE_URL. Deployment must provide persistent storage and an appropriate production WSGI server.
- Dates use `YYYY-MM-DD`, times use 24-hour `HH:MM`, and study durations are measured in minutes.
- The current scheduler uses application-local date and time; per-user time zones and cross-midnight study slots are not defined in the current scope. Production time-zone configuration must be documented and verified.
- Network access is needed for the deployed service and externally hosted frontend assets when used.
- No real production credentials, secrets or personal test data shall be committed to the repository.

### 2.4 Assumptions and dependencies

Students enter accurate course details, lecture durations, exam dates and available study hours. The scheduler can only allocate time within supplied availability and cannot guarantee completion of all lectures when study time is insufficient. PythonAnywhere hosting, automated deployment and the integrated availability and scheduling enhancements are implemented. The team will update this SRS when approved requirements or implementation behavior changes.

### 2.5 Implementation status

`Implemented` means the functionality is present in the verified baseline; it does not imply final production acceptance. `Partial` means some functionality is present but additional work or verification is required. `Planned` means the complete required feature is not yet confirmed in the baseline. All requirements below are mandatory within their stated Phase 2 scope. Implementation status must not be confused with issue closure or final acceptance.

| Phase 2 feature | Issue | Status at baseline |
|---|---|---|
| User registration | #44 | Implemented |
| Login, logout and session management | #45 | Implemented |
| Multi-user database and migration (foundation) | #46 | Implemented |
| User data isolation | #47 | Implemented |
| Edit/delete lectures | #48 | Implemented; issue closed |
| Edit/delete exams | #49 | Implemented; issue closed |
| Multiple availability slots | #50 | Implemented; multiple slots verified |
| Date-specific exceptions | #51 | Implemented; date exceptions verified |
| Smart rescheduling | #52 | Implemented; rescheduling verified |
| Custom session duration and breaks | #53 | Implemented; preferences verified |
| Advanced progress analytics | #54 | Implemented |
| Weekly calendar | #55 | Implemented |
| Availability saving bug | #43 | Closed; local persistence verified; original root cause unconfirmed |
| Responsive/authentication UI review | #66 | Implemented; mobile smoke testing passed |
| Automated CI/CD | #73 | Implemented; test and deployment workflow passed |
| Live production deployment | #74 | Implemented; public HTTPS deployment verified |

## 3. Functional requirements

Each requirement has a stable identifier, an implementation status and a measurable acceptance criterion. Acceptance tests must use isolated test data and authenticated accounts where applicable.

### 3.1 Registration and authentication

| ID | Requirement | Status | Acceptance criterion |
|---|---|---|---|
| FR-AUTH-01 | The system shall allow registration using username, email, password and password confirmation. | Implemented | Submit valid unique credentials; exactly one account is created and can subsequently log in. |
| FR-AUTH-02 | The system shall validate required fields, username length (3–50 characters), email format and length (maximum 254), password length (15–128) and matching confirmation. | Implemented | Reject blank, malformed, out-of-range or mismatched inputs without creating an account. |
| FR-AUTH-03 | The system shall normalize email addresses and enforce case-insensitive uniqueness. | Implemented | Register an email, then submit the same email in different case; the second account is rejected. |
| FR-AUTH-04 | The system shall authenticate registered users by verifying email and password against stored password hashes. | Implemented | Correct credentials open the dashboard; incorrect password or unknown email does not authenticate. |
| FR-AUTH-05 | The system shall establish an authenticated session and reject access to protected pages when no valid user session exists. | Implemented | Authenticated requests succeed; anonymous or invalid sessions cannot retrieve protected data. |
| FR-AUTH-06 | The system shall support CSRF-protected POST logout and clear the active session. | Implemented | Logout through the UI redirects to login; subsequent protected-page access requires authentication; GET logout is rejected. |
| FR-AUTH-07 | The system shall show understandable registration and login validation errors without displaying passwords. | Implemented | Invalid input produces an error and does not echo password values into the form. |

### 3.2 Academic management

| ID | Requirement | Status | Acceptance criterion |
|---|---|---|---|
| FR-COURSE-01 | The student shall be able to create, view, edit and delete eligible courses. A course has a required name and an optional code. | Implemented | Create, edit, reload and delete a course without dependent records. |
| FR-COURSE-02 | Course codes shall be unique per user when provided; deletion shall preserve relational integrity. | Implemented | Reject a duplicate code for the same owner; allow the same code for another owner; reject a deletion that violates dependencies. |
| FR-LECT-01 | The student shall be able to create and view lectures belonging to their courses with a title and positive integer duration in minutes. | Implemented | Create a valid lecture; reject blank titles, nonpositive durations and foreign course IDs. |
| FR-LECT-02 | The student shall be able to edit a lecture's title and duration using its existing values and validated input. | Implemented | Open a prefilled form, update a lecture, reload and verify persisted values; invalid inputs do not change the record. |
| FR-LECT-03 | The student shall be able to delete eligible lectures after confirmation without corrupting associated study sessions. | Implemented | Delete an eligible lecture; refuse deletion of a lecture with linked sessions and preserve those sessions. |
| FR-EXAM-01 | The student shall be able to create and view exams for owned courses with a title and valid calendar date. | Implemented | Save a valid exam; reject missing fields, invalid dates and foreign course IDs. |
| FR-EXAM-02 | The student shall be able to edit exam titles and dates through a prefilled form and delete exams after confirmation. | Implemented | Update and reload an exam, reject invalid updates, then confirm deletion and verify removal. |
| FR-EXAM-03 | Future schedule generation shall use the current examination deadlines. | Implemented | Edit an upcoming exam date before generating a new schedule; newly allocated sessions respect the updated deadline. Existing-session replacement is covered by FR-RES-01. |

### 3.3 Availability management

| ID | Requirement | Status | Acceptance criterion |
|---|---|---|---|
| FR-AV-01 | The student shall be able to save and retrieve recurring weekly availability and date-specific study intervals. | Implemented | Save valid weekly and dated intervals, reload the corresponding pages and verify the saved values for the same user. |
| FR-AV-02 | The system shall validate weekdays, real dates, canonical time formats and end time strictly later than start time. | Implemented | Reject invalid dates, unsupported weekdays, malformed times and zero-length or reversed intervals. |
| FR-AV-03 | Saved availability shall remain available after application restart and be used by schedule generation. | Local restart verified; original cause unconfirmed (#43) | Save, reload and restart with the same database, then generate a schedule using persisted intervals. See [verification](availability-persistence.md). |
| FR-AV-04 | The student shall be able to create, edit and delete individual non-overlapping availability slots, including multiple recurring slots on the same weekday. | Implemented; reported manual pass | Save two Monday slots, reload, edit one, delete the other, and reject an overlapping slot. |
| FR-AV-05 | The student shall be able to create, edit and remove date-specific exceptions that either disable study for a date or override that date's recurring intervals. | Implemented; reported manual pass | Disable a date that normally has availability; no new sessions are scheduled there. Replace the exclusion with a valid override; generation uses only that override. Remove it and verify recurring rules are restored. |
| FR-AV-06 | Availability slots and exceptions shall be isolated by authenticated owner. | Implemented; isolation regression passed | Two accounts save different intervals or exceptions for the same date; neither can read or modify the other's values. |

### 3.4 Scheduling and study sessions

| ID | Requirement | Status | Acceptance criterion |
|---|---|---|---|
| FR-SCH-01 | The system shall generate study sessions for incomplete lectures from owned academic data and available time, prioritizing courses with the nearest upcoming examination deadline. | Implemented | With equal workloads and differing upcoming exam dates, earlier-deadline lectures receive priority. |
| FR-SCH-02 | New sessions shall not overlap one another or existing sessions, exceed available intervals or begin in the past. | Implemented | Generate using overlapping availability and existing busy intervals; verify every new session is within a valid free interval and no pair overlaps for that user. |
| FR-SCH-03 | New sessions for an examined course shall occur strictly before its nearest upcoming exam date. | Implemented | Generate with availability on the day before, on and after an exam; no newly allocated session for the course is on or after the deadline. |
| FR-SCH-04 | The scheduler shall account for already scheduled lecture minutes, use a default maximum session length of 60 minutes, and report remaining unscheduled minutes. | Implemented | A 90-minute lecture in a sufficiently long free slot produces sessions of 60 and 30 minutes; insufficient time yields the correct remainder. Repeating generation without changing inputs does not duplicate allocated minutes. |
| FR-SCH-05 | The student shall be able to view generated sessions and mark owned sessions as completed. | Implemented | Complete an existing session and reload; its completion state and related dashboard statistics are updated. Another user cannot complete it. |
| FR-SCH-06 | Schedule generation shall use the authenticated student's own lectures, exams, availability and sessions. | Implemented | Generate independently for two accounts; each receives sessions only for their own lectures and available time. |
| FR-SET-01 | The student shall be able to save and update their own preferred study-session duration and break duration, with sensible defaults and server-side validation. | Implemented (#53) | Save valid preferences, reload and verify persistence; reject invalid values; another account retains independent preferences. Session duration is 15-180 minutes (default 60); break duration is 0-60 minutes (default 10). |
| FR-SET-02 | Schedule generation and rescheduling shall respect the stored session duration and required breaks without exceeding available study time. | Implemented (#53) | Set 30-minute sessions and 10-minute breaks; generated consecutive sessions respect the selected limit and minimum break within available intervals. |
| FR-RES-01 | The student shall be able to regenerate incomplete sessions after changing availability, lecture durations or exam deadlines while preserving completed sessions. | Implemented (#52) | Complete one session, change availability or deadline, reschedule and confirm completed records remain unchanged while affected incomplete sessions are replaced appropriately. |
| FR-RES-02 | Rescheduling shall recompute remaining lecture durations, respect updated availability, exceptions and preferences, avoid overlap and past time, report unscheduled work, and prevent duplicate sessions after repeated requests. | Implemented (#52) | Reschedule twice with unchanged inputs; no duplicate allocations occur, all new sessions meet current constraints, and unscheduled minutes are accurate. |
| FR-RES-03 | Rescheduling shall modify only the authenticated user's data and preserve database consistency if an update fails. | Implemented (#52) | Reschedule one account without altering another; simulate a failed replacement and verify that no partially replaced schedule remains. |

### 3.5 Dashboard, analytics and calendar

| ID | Requirement | Status | Acceptance criterion |
|---|---|---|---|
| FR-DASH-01 | The dashboard shall display the authenticated student's course count, upcoming exams, completed sessions and overall study progress. | Implemented | Seed a known account dataset and compare displayed counts to stored records; another user's data does not contribute. |
| FR-DASH-02 | The system shall display scheduled, completed and remaining study hours, session counts, and course-specific progress with understandable visual indicators. | Implemented | Use sessions with known durations and completion states, verify calculated totals and percentages, and complete another session to verify updates. |
| FR-DASH-03 | The dashboard shall handle accounts with no academic or scheduling data without errors or division by zero. | Implemented | Open a newly registered account dashboard; empty statistics and indicators render successfully. |
| FR-CAL-01 | The system shall display a seven-day weekly calendar containing course names, lecture titles, session times and completion status. | Implemented | Seed sessions within and outside a selected week; only owned sessions within that week appear on the correct dates and times. |
| FR-CAL-02 | The student shall be able to navigate to previous and next weeks; empty weeks shall display an understandable empty state. | Implemented | Navigate both directions, verify week boundaries and open a week without sessions. |

## 4. Non-functional requirements

These requirements specify quality and operational constraints. Production is available on PythonAnywhere. Detailed security and representative performance verification remain subject to final acceptance.

| ID | Requirement | Status | Acceptance / verification |
|---|---|---|---|
| NFR-SEC-01 | Passwords shall be stored as secure one-way hashes using Werkzeug password-hashing functions, never as plaintext. | Implemented | Inspect a test user record; stored hash differs from the password and verifies using the password-checking function. |
| NFR-SEC-02 | Every protected academic read and write shall derive identity from a verified authenticated session and enforce server-side record ownership. | Implemented | Attempt cross-account reads, edits, deletions, session completion and foreign-parent creation through direct requests; no unauthorized data is returned or modified. |
| NFR-SEC-03 | Registration, login, logout and other protected state-changing requests shall reject missing or invalid CSRF tokens. | Implemented | Submit valid, missing, incorrect and other-account tokens; invalid requests are rejected without mutation. |
| NFR-SEC-04 | Sessions shall use HttpOnly and SameSite=Lax cookies, an eight-hour configured permanent-session lifetime, and Secure cookies in production. Successful login shall replace the prior session and rotate its CSRF token. | Implemented configuration; production verification pending | Inspect session settings and response cookies under production configuration; verify token rotation and logout. The configured lifetime does not assert an absolute non-renewable eight-hour login limit. |
| NFR-SEC-05 | Production shall require a secret key supplied outside source control, disable debug mode and serve HTTPS. | Partial | Confirm startup rejects a missing `SECRET_KEY`, production debug is disabled, cookies are secure, and the public URL uses HTTPS without committed credentials. |
| NFR-SEC-06 | Requests exceeding the configured 1 MiB body limit shall be rejected when the body is processed. | Implemented configuration | Submit an oversized form request to a body-reading endpoint and verify HTTP 413 with no stored changes. |
| NFR-DATA-01 | The database shall enforce foreign keys, required values, user-specific uniqueness and valid integrity constraints. | Implemented | Use test records to attempt invalid relationships, duplicate user emails or course codes, and invalid durations; verify rejection. |
| NFR-DATA-02 | Schema migration shall be versioned and transactional, preserve valid legacy records and require explicit owner assignment when migrating nonempty legacy data. | Implemented | Migrate a controlled legacy database, verify IDs and relationships, then simulate a failed migration and verify rollback; repeat initialization without duplicating records. |
| NFR-DATA-03 | Production records shall survive application restart and redeployment on persistent storage, with a documented backup and restore procedure. | Partial verification; restart and local restore passed | Create a test account and data, restart/redeploy and verify persistence; restore a test backup and verify integrity. |
| NFR-USE-01 | Authentication pages, forms, navigation and calendar shall remain usable on desktop and mobile displays, with understandable validation and deletion confirmation. | Implemented; mobile smoke testing passed | Manually review desktop and mobile viewport sizes (proposed test widths: 1280 px and 375 px); complete core flows without inaccessible controls or unintended horizontal page overflow. |
| NFR-REL-01 | Invalid input and unauthorized operations shall not produce unintended changes or expose another user's data. | Implemented; regression verification ongoing | Compare records before and after rejected requests and verify the application remains usable. |
| NFR-PERF-01 | Core pages and schedule generation should respond within agreed demonstration-time limits under a representative student workload. | Partial verification; observed workload measured | Proposed acceptance target: dashboard within 2 seconds and schedule generation within 5 seconds for one account with 10 courses, 100 lectures and 30 days of availability on the final host. Confirm target and test environment with the team; record measured results before final acceptance. |
| NFR-MAINT-01 | The system shall maintain a modular structure with separate routes, services, database operations, templates and automated tests. | Implemented | Review the repository structure and verify the full automated test suite runs with isolated test databases. |
| NFR-CI-01 | Automated tests shall execute on pushes and pull requests. | Implemented | Verify a successful GitHub Actions run for a reviewed change and a failed run when a controlled test fails on a disposable branch. |
| NFR-CD-01 | A successful change to `main` shall trigger automated deployment only after tests pass, using securely configured deployment credentials. | Implemented; deployment passed | Demonstrate successful main-branch deployment after green CI and show a controlled failed test prevents deployment. |
| NFR-DEP-01 | The final system shall be available at a public HTTPS URL through a production application server. | Implemented; live smoke testing passed | Open the live URL and complete registration, login, academic management, availability, schedule generation, completion, isolation and logout with test accounts. |
| NFR-DOC-01 | Project documentation shall reflect the delivered system and include requirements, relevant UML and architecture diagrams, deployment instructions, milestones, real Scrum records and final README links. | Final consistency and acceptance review | Review linked documentation and compare requirements, diagrams, implementation and final test evidence; resolve outdated descriptions. |

## 5. External interfaces and use cases

### 5.1 User interfaces

| Interface | Purpose |
|---|---|
| `/register`, `/login` | Account creation and authentication. |
| `/dashboard` | Personal summary, progress and completion. |
| `/courses` | Course management. |
| `/study-data` | Academic records and date-specific availability. |
| `/availability` | Recurring weekly availability. |
| `/schedule` | Schedule generation and weekly calendar navigation. |
| POST `/logout` | End the authenticated session. |

Lecture/exam editing and deletion use their dedicated routes and templates. Exception management, multiple availability slots and personalized session settings are implemented. Protected state-changing forms and requests require valid CSRF tokens.

### 5.2 Main use cases

| ID | Actor | Main flow | Alternate / failure flow |
|---|---|---|---|
| UC-01 | Visitor | Open registration, submit valid account data, receive confirmation. | Invalid input, duplicate email or invalid CSRF token is rejected. |
| UC-02 | Student | Submit valid credentials, establish session, view dashboard. | Invalid credentials do not authenticate; protected pages require login. |
| UC-03 | Student | Create courses, lectures and exams; edit or delete eligible records. | Invalid data, foreign ownership or dependent-record constraints prevent changes. |
| UC-04 | Student | Save valid recurring or dated availability, retrieve saved values. | Invalid intervals are rejected; overlapping slots are rejected and date exceptions are supported. |
| UC-05 | Student | Generate schedule, view sessions and unscheduled work, navigate weeks. | Insufficient availability is reported; constraints are respected. |
| UC-06 | Student | Mark a session complete and inspect updated analytics. | Invalid or foreign session cannot be completed. |
| UC-07 | Student | Configure duration/breaks or exceptions, regenerate incomplete sessions. | Invalid settings are rejected; completed sessions remain unchanged. |
| UC-08 | Student | Submit logout and return to login. | Invalid CSRF token is rejected; protected access after logout requires authentication. |

### 5.3 Software and data interfaces

HTTP requests are handled by Flask routes. HTML is rendered using Jinja2, with JSON responses for selected operations. Database operations receive explicit `user_id` arguments for academic records. SQLite connections enforce foreign keys. The scheduler receives lectures, exams, prepared availability and existing sessions, and returns generated sessions and unscheduled minutes. GitHub Actions deploys the application to PythonAnywhere after successful tests on main.

## 6. Data requirements and business rules

### 6.1 Logical data model

| Entity | Principal attributes | Ownership / relationship |
|---|---|---|
| users | id, username, email, password_hash | One account per unique email. |
| subjects | id, user_id, name, code | Owned by one user. |
| lectures | id, subject_id, title, duration, is_completed | Belongs to one subject; owner derived from subject. |
| exams | id, subject_id, title, exam_date | Belongs to one subject; owner derived from subject. |
| availability | id, user_id, study_date, start_time, end_time | Owned by one user. |
| weekly_availability | id, user_id, day, start_time, end_time | Owned by one user. |
| study_sessions | id, lecture_id, study_date, start_time, end_time, is_completed | Belongs to one lecture; owner derived through lecture and subject. |

Additional entities in the final schema:

| Entity | Principal attributes | Ownership / relationship |
|---|---|---|
| user_preferences | user_id, session_duration, break_duration | One preference record per user. |
| availability_exceptions | id, user_id, exception_date, exception_type, start_time, end_time | One exception per user and date. |

The final SQLite schema contains nine tables and uses schema version 3. PostgreSQL has a separate supported schema.

### 6.2 Business rules

| ID | Rule |
|---|---|
| BR-01 | User email addresses are case-insensitively unique. Course-code uniqueness is scoped to the user. |
| BR-02 | An academic record must have a valid parent and authenticated owner; record IDs supplied by the client do not establish authorization. |
| BR-03 | Lecture duration must be a positive integer in minutes. Completion flags are either 0 or 1. |
| BR-04 | A study interval must end after its start on the same date. Adjacent intervals are permitted; overlapping slot management must be rejected under FR-AV-04. |
| BR-05 | Weekly availability may contain multiple non-overlapping slots per weekday. Adjacent slots are permitted. |
| BR-06 | Date-specific availability supplements weekly availability unless a date exception applies. An unavailable exception excludes the date and an override replaces its normal availability. |
| BR-07 | Current scheduling prepares availability from today through the latest upcoming exam date, or today plus 30 days when no upcoming exam exists. Each lecture's new sessions must occur before its applicable nearest upcoming deadline. |
| BR-08 | New schedules account for already scheduled minutes, exclude completed lectures, avoid occupied and past time, and report any unallocated minutes. The current generation flow does not replace existing incomplete sessions. |
| BR-09 | Completed sessions must remain unchanged during the rescheduling operation. Required breaks must fit within available study time. |
| BR-10 | Deletion must not leave orphaned records. A lecture with linked study sessions is not eligible for deletion in the current implementation. |
| BR-11 | Legacy data must not be assigned silently to an arbitrary account; migration of existing academic data requires an explicit owner and rollback on failure. |

## 7. Requirements traceability and verification

Test files below provide relevant coverage for the baseline, not proof that every acceptance criterion has already been exercised. New feature tests and production checks must be added before final release acceptance.

| Issue | Requirement IDs | Verification evidence / planned evidence |
|---|---|---|
| #44 | FR-AUTH-01–03, FR-AUTH-07, NFR-SEC-01 | `test_registration.py` |
| #45 | FR-AUTH-04–07, NFR-SEC-03–04 | `test_authentication.py`; browser authentication review |
| #46 | NFR-DATA-01–02, BR-01–02, BR-11 | `test_database.py`, `test_migration.py` |
| #47, #67 | FR-AV-06, FR-SCH-06, NFR-SEC-01–04 | `test_user_data_isolation.py`, `test_analytics_isolation.py`, authentication and academic tests |
| Existing course management | FR-COURSE-01–02 | `test_courses.py`, `test_database.py` |
| #48 | FR-LECT-01–03 | `test_lectures.py`, `test_study_data.py` |
| #49 | FR-EXAM-01–03 | `test_exams.py`, `test_exam_enhancement.py`, `test_exam_api_enhancement.py`, schedule integration |
| #43, #69 | FR-AV-01–03 | `test_study_data.py`, `test_schedule_integration.py`; original bug reproduction and persistence verification pending |
| #50, #51, #69 | FR-AV-04–06, BR-04–06 | Multiple-slot, exception and persistence regression tests |
| #52, #53, #70, #72 | FR-SCH-01–06, FR-SET-01–02, FR-RES-01–03 | `test_scheduler.py`, `test_schedule_integration.py`; preference and rescheduling tests included in final regression |
| #54, #55, #71 | FR-DASH-01–03, FR-CAL-01–02 | `test_dashboard.py`, `test_analytics_isolation.py`, `test_schedule_integration.py` |
| #66 | NFR-USE-01 | Desktop/mobile browser review and regression tests |
| #73, #74, #75 | NFR-SEC-05, NFR-DATA-03, NFR-CI-01, NFR-CD-01, NFR-DEP-01 | Workflow results, deployment logs, HTTPS and persistence verification |
| #56, #64, #65, #76, #77 | NFR-DOC-01 and final acceptance | Documentation review, actual Scrum records, final README and acceptance report |

### 7.1 Baseline evidence

- PR #97 integrated the multi-user application on 2026-12-13 following team approval.
- Reported local regression result: **347 automated tests passed and 24 subtests passed**.
- The verified post-merge GitHub Actions check on `main` succeeded: [CI run](https://github.com/Anosss181/smart-study-planner/actions/runs/49065567544).
- The baseline contains 11 dedicated cross-account isolation/security tests in `tests/test_user_data_isolation.py`.
- Browser logout was manually verified during integration. Full browser acceptance, production security, performance, persistence and deployment verification remain separate tasks.

### 7.2 Final acceptance criteria

The final release is acceptable when:

- All mandatory functional requirements and agreed non-functional acceptance criteria are satisfied, including planned Phase 2 enhancements.
- The Phase 1 availability issue has documented reproduction, resolution and regression evidence.
- Complete automated tests and CI/CD checks pass on the final release.
- A public HTTPS deployment supports core workflows and preserves data across restart/redeployment.
- The SRS, use case, class, sequence, activity, architecture, deployment and database diagrams, flowchart, README, milestones and actual Scrum records are consistent with the final implementation.
- Each team member has evidence of at least two completed features, dedicated branches, focused commits and reviewed pull requests, as required by the project evaluation.
- Final acceptance results are documented under #77, including any unresolved defects or limitations.

## 8. Related documentation and maintenance

| Reference | Purpose |
|---|---|
| [README](../README.md) | Setup, overview and final live URL (update under #76). |
| [Database ERD](database-erd.md) | Logical schema and ownership relationships. |
| [Class diagram](class-diagram.md) | Conceptual domain and service model. |
| [System architecture](system-architecture.md) | Application components and data flow. |
| [Scheduling flowchart](scheduling-flowchart.md) | Scheduling control flow. |
| [Scheduling logic](scheduling-logic.md) | Algorithm design. |
| [Scheduling sequence diagram](scheduling-sequence-diagram.md) | Existing scheduling interaction model. |
| [Deployment diagram](uml-deployment-diagram.md) | Deployment structure. |
| [CI/CD documentation](ci-cd-workflow.md) | Existing CI and planned CD. |
| [Deployment guide](DEPLOYMENT.md) | Hosting and operational guidance. |
| [Phase 2 issues](https://github.com/Anosss181/smart-study-planner/issues) | Feature, testing and documentation backlog. |

### 8.1 Known documentation reconciliation items

The existing architecture diagram describes a six-table model and omits the authentication components. The class diagram describes authentication as planned and analytics as single-user. At the verified baseline, the users table, authentication service, request guard and user-scoped analytics are implemented. The deployment guide and README also require updates to reflect the application factory, required secret key and versioned database migration. These are documentation discrepancies, not claims that the corresponding code is missing. The responsible owners should update their diagrams and documents to the actual final implementation. Pending use case/user stories (#11, #12), sequence/activity/flowchart updates (#59–61), deployment (#73–75), milestones (#64), Scrum records (#65), README (#76) and acceptance (#77) are tracked separately.

### 8.2 Open decisions and limitations

- Final hosting provider, persistent storage configuration, production time zone and deployment pipeline are not yet confirmed.
- User preference ranges and default break duration must be agreed during #53 implementation.
- Proposed performance targets in NFR-PERF-01 and responsive test widths in NFR-USE-01 are document proposals, not measured results or official evaluation thresholds.
- This baseline does not establish production hardening such as login rate limiting, server-side session revocation or an account recovery workflow; assess additional security needs before public release.
- Final acceptance and review of pending requirements will be recorded with actual evidence. No planned feature is marked completed solely because it appears in this SRS.

### 8.3 Revision history

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-13 | Initial Phase 2 requirements baseline, including implemented and planned features, acceptance criteria, traceability and known documentation gaps. |

Subsequent revisions shall reference the relevant issue or reviewed pull request and update requirements, status and test evidence when the implementation changes.


## 9. Final implementation update - 23 December 2026

- Tested integrated application: b33fba8.
- All ten planned team features are implemented and their feature issues closed.
- Local regression: 423 passed, 51 subtests passed, zero failures or skips.
- All six local PostgreSQL integration tests passed.
- All 15 local manual testing categories reported PASS.
- Live deployment, persistence after reload, mobile smoke testing and isolated SQLite backup/restore reported PASS.
- Observed dashboard response: 245 ms; schedule response: 309 ms.
- CI/CD workflow #217 succeeded after retry.
- Final README and Scrum documentation merged through PRs #106 and #125.
- Historical baseline evidence and proposals above are retained for traceability; this section records the latest implementation state.

Live application: https://smartstudyplanner.pythonanywhere.com

Performance measurements do not establish a representative load benchmark.
Detailed production security checks and separate redeployment retention
remain subject to acceptance review.

See [Final Acceptance](final-acceptance.md) for evidence and residual checks.
