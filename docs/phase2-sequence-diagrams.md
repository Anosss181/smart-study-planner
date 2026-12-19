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
