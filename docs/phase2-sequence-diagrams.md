# Phase 2 System UML Sequence Diagrams

This document describes the main Smart Study Planner workflows and their interactions between the user, frontend, Flask backend, application services, database operations, and database.

## 1. User Registration

This diagram illustrates registration, including CSRF protection, input validation, duplicate email handling, password hashing, and creation of default user preferences.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Browser as Frontend / Browser
    participant Route as Flask Auth Route
    participant Service as Auth Service
    participant Validator as Auth Validation
    participant Operations as Database Operations
    participant DB as Database

    User->>Browser: Open registration page
    Browser->>Route: GET /register
    Route->>Route: Generate CSRF token if absent
    Route-->>Browser: Render register.html with CSRF token

    User->>Browser: Submit username, email, password and confirmation
    Browser->>Route: POST /register with form data and CSRF token

    Route->>Route: Compare submitted and stored CSRF tokens

    alt CSRF token is invalid
        Route-->>Browser: Abort request with HTTP 400
    else CSRF token is valid
        Route->>Route: Normalize username and email
        Route->>Service: register_user(username, email, password, confirmation)

        Service->>Validator: validate_registration(...)
        Validator->>Validator: Check required fields and length limits
        Validator->>Validator: Check email format and password confirmation
        Validator-->>Service: Return validation errors

        alt Validation errors exist
            Service-->>Route: Return None and validation errors
            Route-->>Browser: Re-render registration page with errors
        else Input is valid
            Service->>Operations: get_user_by_email(email)
            Operations->>DB: SELECT user by email
            DB-->>Operations: Existing user or no result
            Operations-->>Service: Return query result

            alt Email is already registered
                Service-->>Route: Return duplicate email error
                Route-->>Browser: Re-render registration page with error
            else Email is available
                Service->>Service: Generate password hash
                Service->>Operations: add_user(username, email, password_hash)
                Operations->>DB: Begin transaction
                Operations->>DB: INSERT user record
                Operations->>DB: INSERT default user_preferences (60, 10)

                alt User and preferences are inserted successfully
                    DB-->>Operations: Commit transaction
                    Operations-->>Service: Return new user_id
                    Service-->>Route: Return user_id and no errors
                    Route->>Route: Remove registration CSRF token
                    Route-->>Browser: Redirect to /register?success=1
                    Browser-->>User: Display registration success
                else Integrity constraint error
                    DB-->>Operations: Raise integrity error and rollback
                    Operations-->>Service: Raise integrity error
                    Service->>Operations: Check whether email now exists
                    Operations->>DB: SELECT user by email
                    DB-->>Operations: Existing user or no result
                    Operations-->>Service: Return query result

                    alt Email now exists
                        Service-->>Route: Return duplicate email error
                        Route-->>Browser: Re-render registration page with error
                    else No matching email
                        Service-->>Route: Re-raise database integrity error
                        Route-->>Browser: Handle as server error
                    end
                end
            end
        end
    end
``

```
## 2. User Login and Logout

This diagram illustrates user authentication, session creation, CSRF protection, and logout.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Browser as Frontend / Browser
    participant Route as Flask Auth Route
    participant Service as Auth Service
    participant Validator as Auth Validation
    participant Operations as Database Operations
    participant DB as Database

    User->>Browser: Open login page
    Browser->>Route: GET /login
    Route->>Route: Generate CSRF token if absent
    Route-->>Browser: Render login.html with CSRF token

    User->>Browser: Submit email and password
    Browser->>Route: POST /login with credentials and CSRF token
    Route->>Route: Compare submitted and stored CSRF tokens

    alt CSRF token is invalid
        Route-->>Browser: Abort request with HTTP 400
    else CSRF token is valid
        Route->>Route: Normalize email
        Route->>Service: authenticate_user(email, password)
        Service->>Validator: validate_login(email, password)
        Validator->>Validator: Check email format and password requirements
        Validator-->>Service: Return validation errors

        alt Validation errors exist
            Service-->>Route: Return None and validation errors
            Route-->>Browser: Re-render login page with errors
        else Credentials format is valid
            Service->>Operations: get_user_by_email(email)
            Operations->>DB: SELECT user by email
            DB-->>Operations: Return user record or no result
            Operations-->>Service: Return query result

            alt User does not exist
                Service-->>Route: Return generic invalid credentials error
                Route-->>Browser: Re-render login page with error
            else User exists
                Service->>Service: Verify password against stored hash

                alt Password is incorrect
                    Service-->>Route: Return generic invalid credentials error
                    Route-->>Browser: Re-render login page with error
                else Password is correct
                    Service-->>Route: Return user_id and no errors
                    Route->>Route: Clear existing session
                    Route->>Route: Set permanent session and user_id
                    Route->>Route: Generate a new CSRF token
                    Route-->>Browser: Redirect to home page
                    Browser-->>User: Display authenticated home page
                end
            end
        end
    end

    opt User logs out
        User->>Browser: Click logout
        Browser->>Route: POST /logout with CSRF token
        Route->>Route: Compare submitted token with stored token

        alt CSRF token is missing or invalid
            Route-->>Browser: Abort request with HTTP 400
        else CSRF token is valid
            Route->>Route: Clear session
            Route-->>Browser: Redirect to login page
            Browser-->>User: Display login page
        end
    end
``

```
## 3. Course Management

This diagram illustrates viewing, creating, editing, and deleting courses, including input validation, user ownership checks, database constraints, and error handling.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Browser as Frontend / Browser
    participant Route as Flask Courses Route
    participant Operations as Database Operations
    participant DB as Database

    %% View courses
    User->>Browser: Open courses page
    Browser->>Route: GET /courses
    Route->>Route: Read authenticated user_id from g.user
    Route->>Operations: get_subjects(user_id)
    Operations->>DB: SELECT subjects WHERE user_id = ?
    DB-->>Operations: Return user's courses
    Operations-->>Route: Return courses
    Route-->>Browser: Render courses.html
    Browser-->>User: Display course list

    %% Add course
    User->>Browser: Open add course page
    Browser->>Route: GET /courses/add
    Route-->>Browser: Render add_course.html

    User->>Browser: Submit course name and code
    Browser->>Route: POST /courses/add
    Route->>Route: Read user_id from g.user
    Route->>Route: Trim name and normalize code to uppercase

    alt Name or code is missing
        Route-->>Browser: Render form with HTTP 400 error
    else Required fields are valid
        Route->>Operations: add_subject(name, code, user_id)
        Operations->>Operations: Validate user_id
        Operations->>DB: INSERT subject within transaction

        alt Insert succeeds
            DB-->>Operations: Commit and return inserted ID
            Operations-->>Route: Return course ID
            Route-->>Browser: Redirect to /courses
            Browser->>Route: GET /courses
            Route-->>Browser: Display updated course list
        else Integrity constraint error
            DB-->>Operations: Raise integrity error and rollback
            Operations-->>Route: Raise integrity error
            Route-->>Browser: Render add form with HTTP 400 duplicate-code message
        end
    end

    %% Edit course
    User->>Browser: Select a course to edit
    Browser->>Route: GET /courses/edit/{course_id}
    Route->>Route: Read user_id from g.user
    Route->>Operations: get_subjects(user_id)
    Operations->>DB: SELECT courses owned by user
    DB-->>Operations: Return user's courses
    Operations-->>Route: Return courses

    alt Course does not exist or is not owned by user
        Route-->>Browser: Return HTTP 404 Course not found
    else Course belongs to user
        Route-->>Browser: Render edit_course.html with course data

        User->>Browser: Submit updated name and code
        Browser->>Route: POST /courses/edit/{course_id}
        Route->>Route: Trim name and normalize code to uppercase

        alt Name or code is missing
            Route-->>Browser: Render edit form with HTTP 400 error
        else Required fields are valid
            Route->>Operations: update_subject(course_id, name, code, user_id)
            Operations->>Operations: Validate user_id
            Operations->>DB: UPDATE subject WHERE id = ? AND user_id = ? within transaction

            alt Update succeeds
                DB-->>Operations: Commit transaction
                Operations-->>Route: Return affected row count
                Route-->>Browser: Redirect to /courses
                Browser->>Route: GET /courses
                Route-->>Browser: Display updated course list
            else Integrity constraint error
                DB-->>Operations: Raise integrity error and rollback
                Operations-->>Route: Raise integrity error
                Route-->>Browser: Render edit form with HTTP 400 duplicate-code message
            end
        end
    end

    %% Delete course
    User->>Browser: Select delete for a course
    Browser->>Route: POST /courses/delete/{course_id}
    Route->>Route: Read user_id from g.user
    Route->>Operations: get_subjects(user_id)
    Operations->>DB: SELECT courses owned by user
    DB-->>Operations: Return user's courses
    Operations-->>Route: Return courses

    alt Course does not exist or is not owned by user
        Route-->>Browser: Return HTTP 404 Course not found
    else Course belongs to user
        Route->>Operations: delete_subject(course_id, user_id)
        Operations->>Operations: Validate user_id
        Operations->>DB: DELETE subject WHERE id = ? AND user_id = ? within transaction

        alt Delete succeeds
            DB-->>Operations: Commit transaction
            Operations-->>Route: Return affected row count
            Route-->>Browser: Redirect to /courses
            Browser->>Route: GET /courses
            Route-->>Browser: Display updated course list
        else Related lectures or exams prevent deletion
            DB-->>Operations: Raise integrity error and rollback
            Operations-->>Route: Raise integrity error
            Route->>Operations: get_subjects(user_id)
            Operations->>DB: SELECT user's courses
            DB-->>Operations: Return current courses
            Operations-->>Route: Return courses
            Route-->>Browser: Render courses page with HTTP 400 dependency error
        end
    end
``

```
## 4. Lecture Management

This diagram illustrates lecture listing, creation, retrieval, editing, completion, and deletion through the JSON API and HTML forms, including authentication, CSRF protection, ownership checks, validation, and linked study session handling.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Browser as Frontend / Browser
    participant Route as Flask Lectures Blueprint
    participant Operations as Database Operations
    participant DB as Database

    Note over Route: Every request requires an authenticated user
    Note over Route: POST, PUT, PATCH and DELETE also require a valid CSRF token

    %% List lectures
    User->>Browser: Open lectures
    Browser->>Route: GET /api/lectures
    Route->>Operations: get_lectures(user_id)
    Operations->>DB: SELECT lectures owned by user
    DB-->>Operations: Return lecture records
    Operations-->>Route: Return lectures
    Route-->>Browser: Return JSON lecture list
    Browser-->>User: Display lectures

    %% Create lecture
    User->>Browser: Submit subject_id, title and duration
    Browser->>Route: POST /api/lectures with JSON and CSRF token
    Route->>Route: Validate authentication and CSRF token

    alt Authentication or CSRF check fails
        Route-->>Browser: Return HTTP 401 or HTTP 400
    else Request identity checks pass
        Route->>Route: Parse JSON and validate required fields
        Note over Route: subject_id and duration must be positive integers; title must be non-empty

        alt Request data is invalid
            Route-->>Browser: Return HTTP 400 validation error
        else Request data is valid
            Route->>Operations: get_subjects(user_id)
            Operations->>DB: SELECT subjects WHERE user_id = ?
            DB-->>Operations: Return user's subjects
            Operations-->>Route: Return subjects

            alt Subject does not belong to user or does not exist
                Route-->>Browser: Return HTTP 404 Subject not found
            else Subject belongs to user
                Route->>Operations: add_lecture(subject_id, title, duration, user_id)
                Operations->>DB: INSERT lecture using owned subject SELECT

                alt Lecture inserted successfully
                    DB-->>Operations: Commit and return lecture ID
                    Operations-->>Route: Return lecture ID
                    Route-->>Browser: Return HTTP 201 and success message
                    Browser-->>User: Display creation confirmation
                else Database operation fails
                    DB-->>Operations: Raise database or ownership error
                    Operations-->>Route: Raise error
                    Route-->>Browser: Return appropriate HTTP 400 error
                end
            end
        end
    end

    %% Retrieve lecture details
    User->>Browser: Open a lecture
    Browser->>Route: GET /api/lectures/{lecture_id}
    Route->>Operations: get_lecture_by_id(lecture_id, user_id)
    Operations->>DB: SELECT lecture joined with owned subject
    DB-->>Operations: Return lecture or no result
    Operations-->>Route: Return query result

    alt Lecture not found or not owned by user
        Route-->>Browser: Return HTTP 404 Lecture not found
    else Lecture belongs to user
        Route-->>Browser: Return lecture details as JSON
        Browser-->>User: Display lecture details
    end

    %% Update lecture through API
    User->>Browser: Submit updated title and duration
    Browser->>Route: PUT /api/lectures/{lecture_id} with JSON and CSRF token
    Route->>Route: Validate identity, CSRF token and request data

    alt Request data is invalid
        Route-->>Browser: Return HTTP 400 validation error
    else Request data is valid
        Route->>Operations: update_lecture(lecture_id, title, duration, user_id)
        Operations->>DB: UPDATE lecture WHERE id and owner match
        DB-->>Operations: Return affected row count
        Operations-->>Route: Return affected row count

        alt No lecture was updated
            Route-->>Browser: Return HTTP 404 Lecture not found
        else Lecture updated
            Route-->>Browser: Return success JSON response
            Browser-->>User: Display update confirmation
        end
    end

    %% Complete lecture
    User->>Browser: Mark lecture as completed
    Browser->>Route: PATCH /api/lectures/{lecture_id}/complete with CSRF token
    Route->>Route: Validate authentication and CSRF token
    Route->>Operations: complete_lecture(lecture_id, user_id)
    Operations->>DB: UPDATE is_completed = 1 for owned lecture
    DB-->>Operations: Return affected row count
    Operations-->>Route: Return affected row count

    alt Lecture not found or not owned by user
        Route-->>Browser: Return HTTP 404 Lecture not found
    else Lecture marked completed
        Route-->>Browser: Return success JSON response
        Browser-->>User: Display completion confirmation
    end

    %% Delete lecture through API
    User->>Browser: Request lecture deletion
    Browser->>Route: DELETE /api/lectures/{lecture_id} with CSRF token
    Route->>Route: Validate authentication and CSRF token
    Route->>Operations: delete_lecture(lecture_id, user_id)
    Operations->>DB: Begin transaction and lock owned lecture
    Note over DB: SQLite uses BEGIN IMMEDIATE; PostgreSQL locks the lecture row

    alt Lecture does not exist or is not owned by user
        DB-->>Operations: Return no matching lecture
        Operations-->>Route: Return affected count 0
        Route-->>Browser: Return HTTP 404 Lecture not found
    else Lecture exists and belongs to user
        Operations->>DB: Check for linked study sessions
        DB-->>Operations: Return linked session or no result

        alt Linked study sessions exist
            Operations-->>Route: Raise LectureHasStudySessionsError
            Route-->>Browser: Error handler returns HTTP 409 Conflict
        else No linked study sessions
            Operations->>DB: DELETE owned lecture
            DB-->>Operations: Commit transaction and return affected count
            Operations-->>Route: Return affected count

            alt Lecture deleted
                Route-->>Browser: Return success JSON response
                Browser-->>User: Display deletion confirmation
            else No lecture deleted
                Route-->>Browser: Return HTTP 404 Lecture not found
            end
        end
    end

    %% HTML edit and delete forms
    opt User uses HTML lecture edit form
        User->>Browser: Open edit form
        Browser->>Route: GET /lectures/{lecture_id}/edit
        Route->>Operations: get_lecture_by_id(lecture_id, user_id)
        Operations->>DB: SELECT owned lecture
        DB-->>Operations: Return lecture or no result
        Operations-->>Route: Return query result

        alt Lecture not found
            Route-->>Browser: Abort with HTTP 404
        else Lecture exists
            Route-->>Browser: Render lecture_form.html with CSRF token
            User->>Browser: Submit updated title and duration
            Browser->>Route: POST /lectures/{lecture_id}/edit with CSRF token
            Route->>Route: Validate form fields

            alt Invalid title or duration
                Route-->>Browser: Re-render form with HTTP 400 error
            else Valid form data
                Route->>Operations: update_lecture(lecture_id, title, duration, user_id)
                Operations->>DB: UPDATE owned lecture
                DB-->>Operations: Return affected row count
                Operations-->>Route: Return affected row count

                alt No lecture updated
                    Route-->>Browser: Abort with HTTP 404
                else Lecture updated
                    Route-->>Browser: Redirect to /study-data with HTTP 303
                end
            end
        end
    end

    opt User uses HTML lecture deletion form
        User->>Browser: Open delete confirmation
        Browser->>Route: GET /lectures/{lecture_id}/delete
        Route->>Operations: get_lecture_by_id(lecture_id, user_id)
        Operations->>DB: SELECT owned lecture
        DB-->>Operations: Return lecture or no result
        Operations-->>Route: Return query result

        alt Lecture not found
            Route-->>Browser: Abort with HTTP 404
        else Lecture exists
            Route-->>Browser: Render deletion confirmation with CSRF token
            User->>Browser: Confirm deletion
            Browser->>Route: POST /lectures/{lecture_id}/delete
            Route->>Operations: delete_lecture(lecture_id, user_id)

            alt Linked study sessions prevent deletion
                Operations-->>Route: Raise LectureHasStudySessionsError
                Route-->>Browser: Re-render confirmation with HTTP 409 error
            else Lecture can be deleted
                Operations->>DB: Delete owned lecture within transaction
                DB-->>Operations: Commit and return affected count
                Operations-->>Route: Return affected count

                alt No lecture deleted
                    Route-->>Browser: Abort with HTTP 404
                else Lecture deleted
                    Route-->>Browser: Redirect to /study-data with HTTP 303
                end
            end
        end
    end
```

## 5. Exam Management

This diagram illustrates exam listing, upcoming exam retrieval, creation, details retrieval, editing, and deletion through the JSON API and HTML forms, including authentication, CSRF protection, date validation, ownership checks, and error handling.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Browser as Frontend / Browser
    participant Route as Flask Exams Route
    participant Operations as Database Operations
    participant DB as Database

    Note over Route,DB: Before every request, the route validates the authenticated user and verifies that the user exists in the database.
    Note over Route: POST, PUT and DELETE requests also require a valid CSRF token.

    %% List all exams
    User->>Browser: Open exams
    Browser->>Route: GET /api/exams
    Route->>Operations: get_exams(user_id)
    Operations->>DB: SELECT exams joined with subjects WHERE user_id = ?
    DB-->>Operations: Return user's exams ordered by exam_date
    Operations-->>Route: Return exams
    Route-->>Browser: Return JSON exam list
    Browser-->>User: Display exams

    %% List upcoming exams
    User->>Browser: Request upcoming exams
    Browser->>Route: GET /api/exams/upcoming
    Route->>Operations: get_upcoming_exams(user_id)
    Operations->>DB: SELECT owned exams WHERE exam_date >= today
    DB-->>Operations: Return upcoming exams ordered by exam_date
    Operations-->>Route: Return upcoming exams
    Route-->>Browser: Return JSON upcoming exam list
    Browser-->>User: Display upcoming exams

    %% Create exam
    User->>Browser: Submit subject_id, title and exam_date
    Browser->>Route: POST /api/exams with JSON and CSRF token
    Route->>Route: Validate CSRF token
    Route->>Route: Parse JSON and validate subject_id, title and exam_date

    Note over Route: subject_id must be a positive integer; title must be non-empty; date must be valid YYYY-MM-DD.

    alt Invalid JSON or input data
        Route-->>Browser: Return HTTP 400 validation error
    else Input data is valid
        Route->>Operations: get_subjects(user_id)
        Operations->>DB: SELECT subjects WHERE user_id = ?
        DB-->>Operations: Return user's subjects
        Operations-->>Route: Return subjects

        alt Subject does not exist or is not owned by user
            Route-->>Browser: Return HTTP 404 Subject not found
        else Subject belongs to user
            Route->>Operations: add_exam(subject_id, title, exam_date, user_id)
            Operations->>DB: INSERT exam using owned subject SELECT

            alt Exam inserted successfully
                DB-->>Operations: Commit and return inserted exam ID
                Operations-->>Route: Return exam ID
                Route-->>Browser: Return HTTP 201 with success message and ID
                Browser-->>User: Display creation confirmation
            else Database constraint violation
                DB-->>Operations: Raise integrity error and rollback
                Operations-->>Route: Raise integrity error
                Route-->>Browser: Return HTTP 400 database constraint error
            end
        end
    end

    %% Retrieve exam details
    User->>Browser: Open exam details
    Browser->>Route: GET /api/exams/{exam_id}
    Route->>Operations: get_exam_by_id(exam_id, user_id)
    Operations->>DB: SELECT exam joined with its subject WHERE exam ID and owner match
    DB-->>Operations: Return exam or no result
    Operations-->>Route: Return query result

    alt Exam not found or not owned by user
        Route-->>Browser: Return HTTP 404 Exam not found
    else Exam belongs to user
        Route-->>Browser: Return exam details as JSON
        Browser-->>User: Display exam details
    end

    %% Update exam through API
    User->>Browser: Submit updated title and exam_date
    Browser->>Route: PUT /api/exams/{exam_id} with JSON and CSRF token
    Route->>Route: Validate CSRF token and request data

    alt Invalid JSON, title or date
        Route-->>Browser: Return HTTP 400 validation error
    else Input data is valid
        Route->>Operations: update_exam(exam_id, title, exam_date, user_id)
        Operations->>Operations: Validate exam identity, title and ISO date
        Operations->>DB: UPDATE exam WHERE ID and subject ownership match
        DB-->>Operations: Return affected row count
        Operations-->>Route: Return affected row count

        alt No exam was updated
            Route-->>Browser: Return HTTP 404 Exam not found
        else Exam updated successfully
            Route-->>Browser: Return success JSON response
            Browser-->>User: Display update confirmation
        end
    end

    %% Delete exam through API
    User->>Browser: Request exam deletion
    Browser->>Route: DELETE /api/exams/{exam_id} with CSRF token
    Route->>Route: Validate CSRF token
    Route->>Operations: delete_exam(exam_id, user_id)
    Operations->>DB: DELETE exam WHERE ID and subject ownership match
    DB-->>Operations: Commit transaction and return affected row count
    Operations-->>Route: Return affected row count

    alt No exam was deleted
        Route-->>Browser: Return HTTP 404 Exam not found
    else Exam deleted successfully
        Route-->>Browser: Return success JSON response
        Browser-->>User: Display deletion confirmation
    end

    %% HTML edit form
    opt User edits an exam through the HTML form
        User->>Browser: Open exam edit page
        Browser->>Route: GET /api/exams/{exam_id}/edit
        Route->>Operations: get_exam_by_id(exam_id, user_id)
        Operations->>DB: SELECT owned exam
        DB-->>Operations: Return exam or no result
        Operations-->>Route: Return query result

        alt Exam not found or not owned by user
            Route-->>Browser: Return HTTP 404 Exam not found
        else Exam exists
            Route->>Route: Read CSRF token from session
            Route-->>Browser: Render edit_exam.html with exam and CSRF token
            User->>Browser: Submit updated title and date
            Browser->>Route: POST /api/exams/{exam_id}/edit with form data and CSRF token
            Route->>Route: Validate CSRF token, title and ISO date

            alt Invalid form data
                Route-->>Browser: Re-render edit form with HTTP 400 error
            else Form data is valid
                Route->>Operations: update_exam(exam_id, title, exam_date, user_id)
                Operations->>DB: UPDATE owned exam
                DB-->>Operations: Return affected row count
                Operations-->>Route: Return affected row count

                alt No exam updated
                    Route-->>Browser: Return HTTP 404 Exam not found
                else Exam updated
                    Route-->>Browser: Redirect to /study-data with HTTP 303
                    Browser-->>User: Display updated study data page
                end
            end
        end
    end

    %% HTML deletion confirmation
    opt User deletes an exam through the HTML form
        User->>Browser: Open exam deletion confirmation
        Browser->>Route: GET /api/exams/{exam_id}/delete
        Route->>Operations: get_exam_by_id(exam_id, user_id)
        Operations->>DB: SELECT owned exam
        DB-->>Operations: Return exam or no result
        Operations-->>Route: Return query result

        alt Exam not found or not owned by user
            Route-->>Browser: Return HTTP 404 Exam not found
        else Exam exists
            Route->>Route: Read CSRF token from session
            Route-->>Browser: Render confirm_delete_exam.html
            User->>Browser: Confirm exam deletion
            Browser->>Route: POST /api/exams/{exam_id}/delete with CSRF token
            Route->>Route: Validate CSRF token
            Route->>Operations: delete_exam(exam_id, user_id)
            Operations->>DB: DELETE owned exam
            DB-->>Operations: Commit and return affected row count
            Operations-->>Route: Return affected row count

            alt No exam deleted
                Route-->>Browser: Return HTTP 404 Exam not found
            else Exam deleted successfully
                Route-->>Browser: Redirect to /study-data with HTTP 303
                Browser-->>User: Display updated study data page
            end
        end
    end

    Note over Route,Browser: Invalid or missing input and database constraint violations are handled with HTTP 400 responses; unauthenticated requests receive HTTP 401.
```

## 6. Availability Management

### 6.1 Direct-Date Availability

This diagram illustrates viewing study data and adding availability for a specific calendar date, including global authentication, CSRF protection, date and time validation, and database persistence.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Browser as Frontend / Browser
    participant Guard as Global Authentication Guard
    participant Route as Flask Study Data Route
    participant Operations as Database Operations
    participant DB as Database

    User->>Browser: Open study data page
    Browser->>Guard: GET /study-data
    Guard->>Guard: Read user_id from session
    Guard->>Operations: get_user_by_id(user_id)
    Operations->>DB: SELECT user by ID
    DB-->>Operations: Return user or no result
    Operations-->>Guard: Return user record

    alt Session is invalid or user does not exist
        Guard->>Guard: Clear session
        Guard-->>Browser: Redirect to login
    else User is authenticated
        Guard->>Guard: Set g.user
        Guard-->>Route: Continue request
        Route->>Operations: get_availability(user_id)
        Operations->>DB: SELECT user's direct-date availability
        DB-->>Operations: Return availability records
        Operations-->>Route: Return availability
        Route-->>Browser: Render study_data.html
        Browser-->>User: Display study data and availability
    end

    User->>Browser: Submit date, start time and end time
    Browser->>Guard: POST /availability/add with form data and CSRF token
    Guard->>Guard: Validate session and user
    Guard->>Operations: get_user_by_id(user_id)
    Operations->>DB: SELECT user by ID
    DB-->>Operations: Return user record
    Operations-->>Guard: Return user

    alt User is not authenticated
        Guard-->>Browser: Redirect to login
    else User is authenticated
        Guard->>Guard: Compare submitted and stored CSRF tokens

        alt CSRF token is invalid
            Guard-->>Browser: Abort request with HTTP 400
        else CSRF token is valid
            Guard->>Guard: Set g.user
            Guard-->>Route: Continue request
            Route->>Route: Read study_date, start_time and end_time

            alt One or more required fields are missing
                Route->>Route: Reload study data with validation error
                Route-->>Browser: Render study_data.html with HTTP 400
            else Required fields are present
                Route->>Route: Parse date using YYYY-MM-DD
                Route->>Route: Parse times using HH:MM

                alt Date or time format is invalid
                    Route->>Route: Reload study data with validation error
                    Route-->>Browser: Render study_data.html with HTTP 400
                else Date and time formats are valid
                    Route->>Route: Check end time is after start time

                    alt End time is not after start time
                        Route->>Route: Reload study data with validation error
                        Route-->>Browser: Render study_data.html with HTTP 400
                    else Time interval is valid
                        Route->>Operations: add_availability(study_date, start_time, end_time, user_id)
                        Operations->>Operations: Validate user_id
                        Operations->>DB: INSERT availability with user_id
                        DB-->>Operations: Commit transaction and return inserted ID
                        Operations-->>Route: Return availability ID
                        Route-->>Browser: Redirect to /study-data
                        Browser->>Guard: GET /study-data
                        Guard->>Guard: Validate authenticated session
                        Guard-->>Route: Continue request
                        Route->>Operations: get_availability(user_id)
                        Operations->>DB: SELECT updated availability
                        DB-->>Operations: Return updated records
                        Operations-->>Route: Return availability
                        Route-->>Browser: Render updated study data
                        Browser-->>User: Display saved availability
                    end
                end
            end
        end
    end
```

### 6.2 Weekly Availability

This diagram illustrates viewing and replacing recurring weekly availability, including global authentication, CSRF protection, input validation, user ownership, and transactional database updates.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Browser as Frontend / Browser
    participant Guard as Global Authentication Guard
    participant Route as Flask Study Data Route
    participant Operations as Database Operations
    participant DB as Database

    %% View weekly availability
    User->>Browser: Open weekly availability page
    Browser->>Guard: GET /availability
    Guard->>Guard: Validate session user_id
    Guard->>Operations: get_user_by_id(user_id)
    Operations->>DB: SELECT user by ID
    DB-->>Operations: Return user or no result
    Operations-->>Guard: Return user record

    alt Session is invalid or user does not exist
        Guard->>Guard: Clear session
        Guard-->>Browser: Redirect to login
    else User is authenticated
        Guard->>Guard: Set g.user
        Guard-->>Route: Continue request
        Route->>Operations: get_weekly_availability(user_id)
        Operations->>DB: SELECT weekly availability for user
        DB-->>Operations: Return weekly availability
        Operations-->>Route: Return weekly records

        Route->>Operations: get_availability_exceptions(user_id)
        Operations->>DB: SELECT availability exceptions for user
        DB-->>Operations: Return exception records
        Operations-->>Route: Return exceptions

        Route-->>Browser: Render availability.html
        Browser-->>User: Display weekly availability and exceptions
    end

    %% Replace weekly availability
    User->>Browser: Submit selected days and time intervals
    Browser->>Guard: POST /weekly-availability/add with form data and CSRF token
    Guard->>Guard: Validate session and authenticated user
    Guard->>Operations: get_user_by_id(user_id)
    Operations->>DB: SELECT user by ID
    DB-->>Operations: Return user record
    Operations-->>Guard: Return user

    alt User is not authenticated
        Guard-->>Browser: Clear session and redirect to login
    else User is authenticated
        Guard->>Guard: Compare submitted and stored CSRF tokens

        alt CSRF token is missing or invalid
            Guard-->>Browser: Abort request with HTTP 400
        else CSRF token is valid
            Guard->>Guard: Set g.user
            Guard-->>Route: Continue request

            Route->>Route: Read day, start_time and end_time arrays

            alt No days selected or array lengths do not match
                Route-->>Browser: Return JSON HTTP 400 invalid days and times
            else Arrays are present and aligned
                Route->>Route: Check for duplicate days

                alt A day is selected more than once
                    Route-->>Browser: Return JSON HTTP 400 duplicate-day error
                else All selected days are unique
                    loop For each selected day and time interval
                        Route->>Route: Validate weekday name

                        alt Weekday is invalid
                            Route-->>Browser: Return JSON HTTP 400 invalid-day error
                        else Weekday is valid
                            Route->>Route: Parse start and end times using HH:MM

                            alt Time format is invalid
                                Route-->>Browser: Return JSON HTTP 400 invalid-time error
                            else Time format is valid
                                Route->>Route: Check end time is after start time

                                alt End time is not after start time
                                    Route-->>Browser: Return JSON HTTP 400 invalid-interval error
                                else Time interval is valid
                                    Route->>Route: Append validated day and time interval
                                end
                            end
                        end
                    end

                    opt All selected intervals pass validation
                        Route->>Operations: replace_weekly_availability(availability_list, user_id)
                        Operations->>Operations: Validate user_id
                        Operations->>DB: Open database transaction
                        Operations->>DB: SELECT user by ID

                        alt User does not exist
                            DB-->>Operations: Return no matching user
                            Operations-->>Route: Raise ValueError
                            Note over Operations,DB: Transaction is rolled back
                        else User exists
                            Operations->>DB: DELETE existing weekly availability for user
                            Operations->>DB: INSERT all validated weekly availability records

                            alt All insertions succeed
                                DB-->>Operations: Commit transaction
                                Operations-->>Route: Return successfully
                                Route-->>Browser: Return JSON HTTP 200 success message
                                Browser-->>User: Display availability saved confirmation
                            else An insertion fails
                                DB-->>Operations: Raise database error
                                Operations->>DB: Roll back transaction
                                Operations-->>Route: Propagate database error
                                Note over Route,Browser: No route-specific database error response is defined here
                            end
                        end
                    end
                end
            end
        end
    end
```

### 6.3 Date-Specific Availability Exceptions

This diagram illustrates creating, updating, listing, and deleting date-specific availability exceptions, including global authentication, CSRF protection, validation, duplicate-date handling, and user ownership.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Browser as Frontend / Browser
    participant Guard as Global Authentication Guard
    participant Route as Flask Study Data Route
    participant Operations as Database Operations
    participant DB as Database

    %% List exceptions
    User->>Browser: Open weekly availability page
    Browser->>Guard: GET /availability
    Guard->>Guard: Validate session and authenticated user
    Guard->>Operations: get_user_by_id(user_id)
    Operations->>DB: SELECT user by ID
    DB-->>Operations: Return user record
    Operations-->>Guard: Return user
    Guard->>Guard: Set g.user
    Guard-->>Route: Continue request

    Route->>Operations: get_availability_exceptions(user_id)
    Operations->>DB: SELECT exceptions WHERE user_id = ?
    DB-->>Operations: Return user's exceptions ordered by date
    Operations-->>Route: Return exceptions
    Route->>Operations: get_weekly_availability(user_id)
    Operations->>DB: SELECT weekly availability WHERE user_id = ?
    DB-->>Operations: Return weekly availability
    Operations-->>Route: Return weekly availability
    Route-->>Browser: Render availability.html with exceptions and weekly availability
    Browser-->>User: Display availability settings

    %% Create exception
    User->>Browser: Submit exception date, type and optional times
    Browser->>Guard: POST /availability-exceptions/add with form data and CSRF token
    Guard->>Guard: Validate session and authenticated user
    Guard->>Operations: get_user_by_id(user_id)
    Operations->>DB: SELECT user by ID
    DB-->>Operations: Return user record
    Operations-->>Guard: Return user

    alt User is not authenticated
        Guard-->>Browser: Clear session and redirect to login
    else User is authenticated
        Guard->>Guard: Validate submitted CSRF token

        alt CSRF token is missing or invalid
            Guard-->>Browser: Abort request with HTTP 400
        else CSRF token is valid
            Guard->>Guard: Set g.user
            Guard-->>Route: Continue request

            Route->>Route: Parse exception_date as YYYY-MM-DD

            alt Date is invalid
                Route-->>Browser: Return JSON HTTP 400 invalid-date error
            else Date is valid
                Route->>Route: Validate exception_type

                alt Type is neither unavailable nor override
                    Route-->>Browser: Return JSON HTTP 400 invalid-type error
                else Type is unavailable
                    Route->>Route: Set start_time and end_time to None
                else Type is override
                    Route->>Route: Parse start_time and end_time using HH:MM

                    alt Time format is invalid
                        Route-->>Browser: Return JSON HTTP 400 invalid-time error
                    else Time format is valid
                        Route->>Route: Verify end_time is after start_time

                        alt End time is not after start time
                            Route-->>Browser: Return JSON HTTP 400 invalid-interval error
                        else Time interval is valid
                            Route->>Route: Keep validated override times
                        end
                    end
                end

                opt Exception type and required times are valid
                    Route->>Operations: get_availability_exceptions(user_id)
                    Operations->>DB: SELECT exception dates WHERE user_id = ?
                    DB-->>Operations: Return existing exceptions
                    Operations-->>Route: Return existing exceptions

                    alt Exception already exists for this date
                        Route-->>Browser: Return JSON HTTP 409 duplicate-date error
                    else Date has no existing exception
                        Route->>Operations: add_availability_exception(date, type, start, end, user_id)
                        Operations->>DB: INSERT exception with user_id

                        alt Insert succeeds
                            DB-->>Operations: Commit and return inserted ID
                            Operations-->>Route: Return exception ID
                            Route-->>Browser: Return JSON HTTP 200 success message
                            Browser-->>User: Display saved confirmation
                        else Database uniqueness constraint is violated
                            DB-->>Operations: Raise integrity error
                            Operations-->>Route: Propagate integrity error
                            Route-->>Browser: Return JSON HTTP 409 duplicate-date error
                        end
                    end
                end
            end
        end
    end

    %% Update exception
    User->>Browser: Change exception type or override times
    Browser->>Guard: POST /availability-exceptions/{exception_id}/update with form data and CSRF token
    Guard->>Guard: Validate session, user and CSRF token

    alt Authentication or CSRF check fails
        Guard-->>Browser: Return login redirect or HTTP 400
    else Request passes global protection
        Guard-->>Route: Continue request
        Route->>Route: Validate exception_type

        alt Exception type is invalid
            Route-->>Browser: Return JSON HTTP 400 invalid-type error
        else Type is unavailable
            Route->>Route: Set start_time and end_time to None
        else Type is override
            Route->>Route: Validate start_time and end_time in HH:MM format

            alt Time format is invalid
                Route-->>Browser: Return JSON HTTP 400 invalid-time error
            else Time format is valid
                Route->>Route: Check end_time is after start_time

                alt End time is not after start time
                    Route-->>Browser: Return JSON HTTP 400 invalid-interval error
                else Interval is valid
                    Route->>Operations: update_availability_exception(exception_id, type, start, end, user_id)
                    Operations->>DB: UPDATE exception WHERE id = ? AND user_id = ?
                    DB-->>Operations: Return affected row count
                    Operations-->>Route: Return affected row count

                    alt Exception was not found or is not owned by user
                        Route-->>Browser: Return JSON HTTP 404 not-found error
                    else Exception updated
                        Route-->>Browser: Return JSON HTTP 200 success message
                        Browser-->>User: Display update confirmation
                    end
                end
            end
        end

        opt Exception type is unavailable
            Route->>Operations: update_availability_exception(exception_id, unavailable, None, None, user_id)
            Operations->>DB: UPDATE exception WHERE id = ? AND user_id = ?
            DB-->>Operations: Return affected row count
            Operations-->>Route: Return affected row count

            alt Exception was not found or is not owned by user
                Route-->>Browser: Return JSON HTTP 404 not-found error
            else Exception updated
                Route-->>Browser: Return JSON HTTP 200 success message
                Browser-->>User: Display update confirmation
            end
        end
    end

    %% Delete exception
    User->>Browser: Delete an availability exception
    Browser->>Guard: POST /availability-exceptions/{exception_id}/delete with CSRF token
    Guard->>Guard: Validate session, user and CSRF token

    alt Authentication or CSRF check fails
        Guard-->>Browser: Return login redirect or HTTP 400
    else Request passes global protection
        Guard-->>Route: Continue request
        Route->>Operations: delete_availability_exception(exception_id, user_id)
        Operations->>DB: DELETE exception WHERE id = ? AND user_id = ?
        DB-->>Operations: Return affected row count
        Operations-->>Route: Return affected row count

        alt Exception was not found or is not owned by user
            Route-->>Browser: Return JSON HTTP 404 not-found error
        else Exception deleted
            Route-->>Browser: Return JSON HTTP 200 success message
            Browser-->>User: Display deletion confirmation
        end
    end
```

## 7. Study Schedule Generation

This diagram illustrates generating a study schedule from lectures, upcoming exams, user availability, completed sessions, and saved study preferences.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Browser as Frontend / Browser
    participant Guard as Global Authentication Guard
    participant Route as Flask Schedule Route
    participant Operations as Database Operations
    participant Scheduler as Scheduler Service
    participant DB as Database

    User->>Browser: Request schedule generation
    Browser->>Guard: POST /schedule with CSRF token

    Guard->>Guard: Validate session user_id
    Guard->>Operations: get_user_by_id(user_id)
    Operations->>DB: SELECT user by ID
    DB-->>Operations: Return user record or no result
    Operations-->>Guard: Return user

    alt User is not authenticated
        Guard->>Guard: Clear session
        Guard-->>Browser: Redirect to login
    else User is authenticated
        Guard->>Guard: Validate submitted CSRF token

        alt CSRF token is invalid
            Guard-->>Browser: Abort request with HTTP 400
        else CSRF token is valid
            Guard->>Guard: Set g.user
            Guard-->>Route: Continue request

            Route->>Operations: get_user_preferences(user_id)
            Operations->>DB: SELECT session_duration and break_duration
            DB-->>Operations: Return saved preferences
            Operations-->>Route: Return preferences

            Route->>Operations: get_upcoming_exams(user_id)
            Operations->>DB: SELECT user's upcoming exams
            DB-->>Operations: Return upcoming exams
            Operations-->>Route: Return exams

            Route->>Route: prepare_availability(exams, user_id)

            Route->>Operations: get_weekly_availability(user_id)
            Operations->>DB: SELECT weekly rules
            DB-->>Operations: Return weekly rules
            Operations-->>Route: Return weekly rules

            Route->>Operations: get_availability_exceptions(user_id)
            Operations->>DB: SELECT date-specific exceptions
            DB-->>Operations: Return exceptions
            Operations-->>Route: Return exceptions

            Route->>Operations: get_availability(user_id)
            Operations->>DB: SELECT direct-date availability
            DB-->>Operations: Return direct-date slots
            Operations-->>Route: Return direct-date slots

            Route->>Route: Determine planning date range
            Note over Route: Use the last valid upcoming exam date, or 30 days when no valid exam date exists.

            loop For each date in the planning range
                Route->>Route: Check for a date-specific exception

                alt Exception type is unavailable
                    Route->>Route: Exclude direct-date and weekly availability
                else Exception type is override
                    Route->>Route: Use only the exception time interval
                else No exception exists
                    Route->>Route: Use matching weekly rules and direct-date availability
                end

                Route->>Route: Exclude past dates and invalid intervals
                opt Availability belongs to today
                    Route->>Route: Clip elapsed time and discard expired slots
                end
            end

            Route->>Route: Return prepared availability slots

            Route->>Operations: get_study_sessions(user_id)
            Operations->>DB: SELECT all user's study sessions
            DB-->>Operations: Return existing sessions
            Operations-->>Route: Return existing sessions

            Route->>Route: Separate completed sessions
            Note over Route: Only completed sessions are passed as existing sessions to the scheduler.

            Route->>Operations: get_lectures(user_id)
            Operations->>DB: SELECT user's lectures
            DB-->>Operations: Return lectures
            Operations-->>Route: Return lectures

            Route->>Scheduler: generate_schedule(lectures, exams, availability, completed_sessions, preferences)

            Scheduler->>Scheduler: Validate session and break duration
            Note over Scheduler: Session duration: 15–180 minutes. Break duration: 0–60 minutes.

            Scheduler->>Scheduler: Find nearest valid exam date per subject
            Scheduler->>Scheduler: Calculate already scheduled minutes from completed sessions
            Scheduler->>Scheduler: Remove past and invalid availability slots
            Scheduler->>Scheduler: Merge overlapping availability slots
            Scheduler->>Scheduler: Remove occupied periods and required breaks
            Scheduler->>Scheduler: Sort incomplete lectures by exam deadline

            loop For each incomplete lecture
                Scheduler->>Scheduler: Calculate remaining study minutes

                alt No remaining study time
                    Scheduler->>Scheduler: Skip lecture
                else Study time remains
                    loop For each available free slot
                        Scheduler->>Scheduler: Check exam deadline

                        alt Slot is on or after exam deadline
                            Scheduler->>Scheduler: Skip slot
                        else Slot is before exam deadline
                            Scheduler->>Scheduler: Allocate sessions within available time
                            Scheduler->>Scheduler: Respect session duration and break interval
                        end
                    end

                    opt Some lecture time remains unscheduled
                        Scheduler->>Scheduler: Record lecture ID and remaining minutes
                    end
                end
            end

            Scheduler-->>Route: Return generated sessions and unscheduled time

            Route->>Operations: replace_incomplete_study_sessions(sessions, user_id)
            Operations->>DB: Begin transaction
            Operations->>DB: Delete user's incomplete study sessions
            Note over DB: Completed sessions are preserved.

            loop For each generated session
                Operations->>DB: Insert session only for a lecture owned by user
                DB-->>Operations: Confirm insertion or report failure
            end

            alt All sessions inserted successfully
                DB-->>Operations: Commit transaction
                Operations-->>Route: Return inserted session count
                Route->>Route: Store unscheduled results for display
                Route->>Operations: get_study_sessions(user_id)
                Operations->>DB: SELECT updated study sessions
                DB-->>Operations: Return sessions
                Operations-->>Route: Return updated sessions
                Route->>Route: Filter sessions for selected week
                Route-->>Browser: Render schedule.html
                Browser-->>User: Display generated schedule and unscheduled time
            else Database operation fails
                Operations->>DB: Roll back transaction
                Operations-->>Route: Propagate database error
                Note over Route,DB: The previous incomplete sessions are restored and completed sessions remain unchanged.
            end
        end
    end
```

## 8. Smart Schedule Rescheduling

This diagram illustrates regenerating a study schedule after academic deadlines, availability, or study preferences have changed. Completed sessions are preserved while incomplete sessions are replaced transactionally.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Browser as Frontend / Browser
    participant Guard as Global Authentication Guard
    participant Route as Flask Schedule Route
    participant Operations as Database Operations
    participant Scheduler as Scheduler Service
    participant DB as Database

    Note over User,DB: Updated exams, availability, exceptions, or study preferences must be saved before requesting rescheduling.
    Note over User,Route: Rescheduling uses POST /schedule; there is no separate reschedule endpoint.

    User->>Browser: Request schedule regeneration
    Browser->>Guard: POST /schedule with CSRF token
    Guard->>Guard: Validate session user_id
    Guard->>Operations: get_user_by_id(user_id)
    Operations->>DB: SELECT user by ID
    DB-->>Operations: Return user record or no result
    Operations-->>Guard: Return user

    alt User is not authenticated
        Guard->>Guard: Clear session
        Guard-->>Browser: Redirect to login
    else User is authenticated
        Guard->>Guard: Validate CSRF token

        alt CSRF token is invalid
            Guard-->>Browser: Abort request with HTTP 400
        else CSRF token is valid
            Guard->>Guard: Set g.user
            Guard-->>Route: Continue request

            Route->>Operations: get_user_preferences(user_id)
            Operations->>DB: SELECT saved session and break durations
            DB-->>Operations: Return preferences
            Operations-->>Route: Return current preferences

            Route->>Operations: get_upcoming_exams(user_id)
            Operations->>DB: SELECT updated upcoming exams
            DB-->>Operations: Return exams and deadlines
            Operations-->>Route: Return updated exams

            Route->>Route: prepare_availability(exams, user_id)
            Route->>Operations: get_weekly_availability(user_id)
            Operations->>DB: SELECT weekly availability
            DB-->>Operations: Return weekly rules
            Operations-->>Route: Return weekly rules

            Route->>Operations: get_availability_exceptions(user_id)
            Operations->>DB: SELECT date-specific exceptions
            DB-->>Operations: Return exceptions
            Operations-->>Route: Return exceptions

            Route->>Operations: get_availability(user_id)
            Operations->>DB: SELECT direct-date availability
            DB-->>Operations: Return availability
            Operations-->>Route: Return direct-date availability

            loop For each date in the planning range
                Route->>Route: Apply date-specific exception rules

                alt Unavailable exception exists
                    Route->>Route: Exclude all availability for that date
                else Override exception exists
                    Route->>Route: Use only override time interval
                else No exception exists
                    Route->>Route: Combine matching weekly and direct-date availability
                end

                Route->>Route: Remove past dates and invalid slots
                opt Date is today
                    Route->>Route: Clip elapsed time and discard expired slots
                end
            end

            Route->>Operations: get_study_sessions(user_id)
            Operations->>DB: SELECT all existing user sessions
            DB-->>Operations: Return existing sessions
            Operations-->>Route: Return existing sessions

            Route->>Route: Separate completed sessions from incomplete sessions
            Note over Route: Completed sessions are retained as occupied study time. Old incomplete sessions are not passed to the scheduler.

            Route->>Operations: get_lectures(user_id)
            Operations->>DB: SELECT user's lectures
            DB-->>Operations: Return lectures
            Operations-->>Route: Return lectures

            Route->>Scheduler: generate_schedule(updated lectures, exams, availability, completed sessions, preferences)

            Scheduler->>Scheduler: Calculate remaining lecture time using completed sessions
            Scheduler->>Scheduler: Recalculate priorities using updated exam deadlines
            Scheduler->>Scheduler: Remove occupied periods and required breaks
            Scheduler->>Scheduler: Allocate new sessions before exam deadlines
            Scheduler->>Scheduler: Collect any remaining unscheduled minutes

            Scheduler-->>Route: Return replacement sessions and unscheduled time

            Route->>Operations: replace_incomplete_study_sessions(new sessions, user_id)
            Operations->>DB: Begin transaction
            Operations->>DB: Delete incomplete sessions owned by user
            Note over DB: Completed sessions and other users' sessions are preserved.

            loop For each newly generated session
                Operations->>DB: Insert session only if lecture belongs to user

                alt Lecture belongs to user
                    DB-->>Operations: Confirm insertion
                else Lecture is missing or belongs to another user
                    DB-->>Operations: Report insertion failure
                    Operations-->>Route: Raise ValueError
                    Operations->>DB: Roll back transaction
                    Note over DB: Previously scheduled incomplete sessions are restored.
                end
            end

            alt All replacement sessions are inserted
                Operations->>DB: Commit transaction
                Operations-->>Route: Return inserted session count
                Route->>Route: Store unscheduled time for display

                Route->>Operations: get_study_sessions(user_id)
                Operations->>DB: SELECT updated study sessions
                DB-->>Operations: Return completed and replacement sessions
                Operations-->>Route: Return updated sessions

                Route->>Route: Filter sessions for selected week
                Route-->>Browser: Render schedule.html with updated schedule
                Browser-->>User: Display regenerated schedule and unscheduled time

                opt User requests regeneration again
                    User->>Browser: Submit POST /schedule again
                    Note over Route,DB: The same process runs again. Existing incomplete sessions are replaced instead of duplicated.
                end
            end
        end
    end
```

## 9. Study Session Completion

This diagram illustrates marking an individual study session as completed from the dashboard, including global authentication, CSRF protection, ownership verification, database update, and frontend response handling.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Browser as Frontend / Browser
    participant JavaScript as Dashboard JavaScript
    participant Guard as Global Authentication Guard
    participant App as Flask Application Route
    participant Operations as Database Operations
    participant DB as Database

    %% Load dashboard
    User->>Browser: Open dashboard
    Browser->>Guard: GET /dashboard
    Guard->>Guard: Read user_id from session
    Guard->>Operations: get_user_by_id(user_id)
    Operations->>DB: SELECT user by ID
    DB-->>Operations: Return user record or no result
    Operations-->>Guard: Return user

    alt User is not authenticated
        Guard->>Guard: Clear session
        Guard-->>Browser: Redirect to login
    else User is authenticated
        Guard->>Guard: Set g.user
        Guard-->>App: Continue dashboard request
        App->>Operations: get_study_sessions(user_id)
        Operations->>DB: SELECT study sessions owned by user
        DB-->>Operations: Return session records and completion status
        Operations-->>App: Return sessions
        App-->>Browser: Render dashboard.html
        Note over Browser: base.html provides the CSRF meta tag and loads dashboard.js.
        Browser-->>User: Display study sessions and completion buttons
    end

    %% Complete a study session
    User->>Browser: Click Mark as Completed
    Browser->>JavaScript: completeSession(session_id)
    JavaScript->>Browser: Read CSRF token from meta tag

    alt CSRF token is missing
        JavaScript-->>User: Display invalid session alert
    else CSRF token is available
        JavaScript->>Browser: fetch POST /complete-session/{session_id}
        Note over JavaScript,Browser: Send token in the X-CSRF-Token request header.

        Browser->>Guard: POST /complete-session/{session_id}
        Guard->>Guard: Validate session user_id
        Guard->>Operations: get_user_by_id(user_id)
        Operations->>DB: SELECT user by ID
        DB-->>Operations: Return user record or no result
        Operations-->>Guard: Return user

        alt User is not authenticated or session is invalid
            Guard->>Guard: Clear session
            Guard-->>Browser: Redirect to login
            Browser-->>JavaScript: Return redirected response
            JavaScript->>Browser: Navigate to login URL
            Browser-->>User: Display login page
        else User is authenticated
            Guard->>Guard: Compare submitted and stored CSRF tokens

            alt CSRF token is missing or invalid
                Guard-->>Browser: Abort request with HTTP 400
                Browser-->>JavaScript: Return non-JSON error response
                JavaScript->>JavaScript: Reject invalid server response
                JavaScript-->>User: Display generic error alert
            else CSRF token is valid
                Guard->>Guard: Set g.user
                Guard-->>App: Continue completion request

                App->>Operations: get_study_sessions(user_id)
                Operations->>DB: SELECT user's study sessions
                DB-->>Operations: Return session records
                Operations-->>App: Return sessions

                App->>App: Check whether session_id belongs to user's sessions

                alt Session does not exist or is not owned by user
                    App-->>Browser: Return JSON HTTP 404 with success=false
                    Browser-->>JavaScript: Return JSON response
                    JavaScript->>JavaScript: Parse JSON response
                    JavaScript->>JavaScript: Check success field
                    JavaScript-->>User: Display Session not found message
                else Session belongs to user
                    App->>Operations: complete_study_session(session_id, user_id)
                    Operations->>DB: UPDATE study_sessions SET is_completed = 1 WHERE session ID and owner match
                    DB-->>Operations: Return affected row count
                    Operations-->>App: Return affected row count
                    Note over App: The route does not inspect the affected row count after the update.

                    App-->>Browser: Return JSON HTTP 200 with success=true
                    Browser-->>JavaScript: Return JSON response
                    JavaScript->>JavaScript: Parse JSON and check success field

                    alt Completion response indicates success
                        JavaScript-->>User: Display completion success alert
                        JavaScript->>Browser: Reload current page
                        Browser->>Guard: GET /dashboard
                        Guard->>Operations: Validate authenticated user
                        Operations->>DB: SELECT user by ID
                        DB-->>Operations: Return user record
                        Operations-->>Guard: Return user
                        Guard-->>App: Continue dashboard request
                        App->>Operations: get_study_sessions(user_id)
                        Operations->>DB: SELECT updated session status
                        DB-->>Operations: Return updated sessions
                        Operations-->>App: Return sessions
                        App-->>Browser: Render updated dashboard
                        Browser-->>User: Display session as Completed
                    else Completion response indicates failure
                        JavaScript-->>User: Display returned error message
                    end
                end
            end
        end
    end
```
