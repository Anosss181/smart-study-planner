
# System UML Activity Diagrams

This document presents UML activity diagrams for the main Smart Study Planner workflows. The diagrams reflect the implemented application behavior, including decision points, alternative paths, validation, and error handling.

## 1. Registration and Authentication

This activity diagram describes user registration, login, and logout, including input validation, CSRF protection, password hashing, and session management.

```mermaid
flowchart TD
    Start((Start)) --> Choice{Choose action}

    Choice -->|Register| RegForm[Submit registration form]
    RegForm --> RegCSRF{CSRF token valid?}
    RegCSRF -->|No| BadRegCSRF[Return HTTP 400]
    BadRegCSRF --> RegEnd((End))

    RegCSRF -->|Yes| NormalizeReg[Normalize username and email]
    NormalizeReg --> ValidateReg[Validate username, email, password and confirmation]
    ValidateReg --> RegValid{Validation successful?}

    RegValid -->|No| RegErrors[Display validation errors]
    RegErrors --> RegEnd

    RegValid -->|Yes| EmailExists{Email already registered?}
    EmailExists -->|Yes| DuplicateEmail[Display duplicate email error]
    DuplicateEmail --> RegEnd

    EmailExists -->|No| HashPassword[Generate password hash]
    HashPassword --> SaveUser[Create user account]
    SaveUser --> SaveConflict{Database integrity conflict?}
    SaveConflict -->|Duplicate email| DuplicateEmail
    SaveConflict -->|Other integrity error| RegDBError[Propagate database error]
    SaveConflict -->|No conflict| RegSuccess[Clear registration CSRF token]
    RegDBError --> RegEnd
    RegSuccess --> RegRedirect[Redirect to registration success page]
    RegRedirect --> RegEnd

    Choice -->|Login| LoginForm[Submit login form]
    LoginForm --> LoginCSRF{CSRF token valid?}
    LoginCSRF -->|No| BadLoginCSRF[Return HTTP 400]
    BadLoginCSRF --> LoginEnd((End))

    LoginCSRF -->|Yes| NormalizeLogin[Normalize email]
    NormalizeLogin --> ValidateLogin[Validate email and password]
    ValidateLogin --> LoginValid{Input valid?}
    LoginValid -->|No| LoginErrors[Display validation errors]
    LoginErrors --> LoginEnd

    LoginValid -->|Yes| CheckCredentials[Find user and verify password hash]
    CheckCredentials --> CredentialsValid{Credentials correct?}
    CredentialsValid -->|No| InvalidCredentials[Display invalid email or password]
    InvalidCredentials --> LoginEnd

    CredentialsValid -->|Yes| ClearSession[Clear previous session]
    ClearSession --> CreateSession[Set permanent session, user ID and new CSRF token]
    CreateSession --> Home[Redirect to home page]
    Home --> LoginEnd

    Choice -->|Logout| LogoutForm[Submit logout request]
    LogoutForm --> LogoutCSRF{CSRF token valid?}
    LogoutCSRF -->|No| BadLogoutCSRF[Return HTTP 400]
    BadLogoutCSRF --> LogoutEnd((End))

    LogoutCSRF -->|Yes| ClearLogout[Clear session]
    ClearLogout --> LoginPage[Redirect to login page]
    LoginPage --> LogoutEnd
```
