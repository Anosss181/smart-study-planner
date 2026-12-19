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
    database DB as Database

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
    database DB as Database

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

## 3. Course Management

This diagram illustrates viewing, creating, editing, and deleting courses, including input validation, user ownership checks, database constraints, and error handling.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Browser as Frontend / Browser
    participant Route as Flask Courses Route
    participant Operations as Database Operations
    database DB as Database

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
