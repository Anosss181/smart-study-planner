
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

## 2. Academic Management

This activity diagram describes how an authenticated student manages courses, lectures, and exams. It includes input validation, ownership checks, database operations, and error handling.

```mermaid
flowchart TD
    Start((Start)) --> View[Open academic management]
    View --> Select{Choose academic operation}

    Select -->|Courses| CourseAction{Choose course action}
    CourseAction -->|Add| AddCourse[Submit course name and code]
    CourseAction -->|Edit| EditCourse[Select and edit course]
    CourseAction -->|Delete| DeleteCourse[Select course to delete]
    CourseAction -->|View| ViewCourses[Retrieve user's courses]

    AddCourse --> ValidateCourse{Name and code provided?}
    ValidateCourse -->|No| CourseInputError[Return HTTP 400]
    ValidateCourse -->|Yes| SaveCourse[Save course for current user]
    SaveCourse --> CourseConflict{Duplicate course code?}
    CourseConflict -->|Yes| DuplicateCourse[Display duplicate code error]
    CourseConflict -->|No| CourseSuccess[Display updated course list]

    EditCourse --> CourseExists{Course belongs to current user?}
    CourseExists -->|No| NotFound[Return HTTP 404]
    CourseExists -->|Yes| ValidateEditCourse{Valid name and code?}
    ValidateEditCourse -->|No| CourseInputError
    ValidateEditCourse -->|Yes| UpdateCourse[Update course]
    UpdateCourse --> EditConflict{Duplicate course code?}
    EditConflict -->|Yes| DuplicateCourse
    EditConflict -->|No| CourseSuccess

    DeleteCourse --> DeleteCourseExists{Course belongs to current user?}
    DeleteCourseExists -->|No| NotFound
    DeleteCourseExists -->|Yes| DeleteCourseDB[Attempt to delete course]
    DeleteCourseDB --> HasDependencies{Related lectures or exams prevent deletion?}
    HasDependencies -->|Yes| DeleteCourseError[Return HTTP 400]
    HasDependencies -->|No| CourseSuccess

    ViewCourses --> CourseSuccess

    Select -->|Lectures| LectureAction{Choose lecture action}
    LectureAction -->|Add| AddLecture[Submit subject, title and duration]
    LectureAction -->|Edit| EditLecture[Select lecture and submit changes]
    LectureAction -->|Complete| CompleteLecture[Mark lecture as completed]
    LectureAction -->|Delete| DeleteLecture[Request lecture deletion]
    LectureAction -->|View| ViewLectures[Retrieve user's lectures]

    AddLecture --> ValidateLecture{Valid subject, title and duration?}
    ValidateLecture -->|No| LectureInputError[Return HTTP 400]
    ValidateLecture -->|Yes| SubjectExists{Subject belongs to current user?}
    SubjectExists -->|No| NotFound
    SubjectExists -->|Yes| SaveLecture[Create lecture]
    SaveLecture --> LectureSuccess[Return success response]

    EditLecture --> LectureExists{Lecture belongs to current user?}
    CompleteLecture --> LectureExists
    DeleteLecture --> LectureExists
    LectureExists -->|No| NotFound
    LectureExists -->|Yes| LectureOperation{Selected operation}

    LectureOperation -->|Edit| ValidateEditLecture{Valid title and duration?}
    ValidateEditLecture -->|No| LectureInputError
    ValidateEditLecture -->|Yes| UpdateLecture[Update lecture]
    UpdateLecture --> LectureSuccess

    LectureOperation -->|Complete| MarkComplete[Mark lecture completed]
    MarkComplete --> LectureSuccess

    LectureOperation -->|Delete| DeleteLectureDB[Attempt to delete lecture]
    DeleteLectureDB --> LinkedSessions{Linked study sessions exist?}
    LinkedSessions -->|Yes| LinkedLectureError[Return HTTP 409]
    LinkedSessions -->|No| LectureSuccess

    ViewLectures --> LectureSuccess

    Select -->|Exams| ExamAction{Choose exam action}
    ExamAction -->|Add| AddExam[Submit subject, title and exam date]
    ExamAction -->|Edit| EditExam[Select exam and submit changes]
    ExamAction -->|Delete| DeleteExam[Request exam deletion]
    ExamAction -->|View| ViewExams[Retrieve user's exams]

    AddExam --> ValidateExam{Valid subject, title and ISO date?}
    ValidateExam -->|No| ExamInputError[Return HTTP 400]
    ValidateExam -->|Yes| ExamSubjectExists{Subject belongs to current user?}
    ExamSubjectExists -->|No| NotFound
    ExamSubjectExists -->|Yes| SaveExam[Create exam]
    SaveExam --> ExamSuccess[Return success response]

    EditExam --> ExamExists{Exam belongs to current user?}
    DeleteExam --> ExamExists
    ExamExists -->|No| NotFound
    ExamExists -->|Yes| ExamOperation{Selected operation}

    ExamOperation -->|Edit| ValidateEditExam{Valid title and date?}
    ValidateEditExam -->|No| ExamInputError
    ValidateEditExam -->|Yes| UpdateExam[Update exam]
    UpdateExam --> ExamSuccess

    ExamOperation -->|Delete| DeleteExamDB[Delete exam]
    DeleteExamDB --> ExamSuccess

    ViewExams --> ExamSuccess

    CourseSuccess --> End((End))
    LectureSuccess --> End
    ExamSuccess --> End
    CourseInputError --> End
    DuplicateCourse --> End
    DeleteCourseError --> End
    LectureInputError --> End
    LinkedLectureError --> End
    ExamInputError --> End
    NotFound --> End
```
