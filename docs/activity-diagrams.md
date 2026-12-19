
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

## 3. Availability Management

This activity diagram describes how an authenticated student manages direct-date availability, recurring weekly availability, and date-specific exceptions.

```mermaid
flowchart TD
    Start((Start)) --> View[Open availability management]
    View --> Choice{Choose availability operation}

    Choice -->|Direct-date availability| DirectForm[Submit date, start time and end time]
    DirectForm --> ValidateDirect{Valid ISO date and HH:MM times?}
    ValidateDirect -->|No| DirectError[Return HTTP 400]
    ValidateDirect -->|Yes| DirectRange{End time after start time?}
    DirectRange -->|No| DirectError
    DirectRange -->|Yes| SaveDirect[Save direct-date availability]
    SaveDirect --> DirectSuccess[Return success and refresh availability]

    Choice -->|Weekly availability| WeeklyForm[Submit weekly days and time slots]
    WeeklyForm --> WeeklyFields{Days provided and list lengths match?}
    WeeklyFields -->|No| WeeklyError[Return HTTP 400]
    WeeklyFields -->|Yes| ValidateDays{Valid unique days from Sunday to Saturday?}
    ValidateDays -->|No| WeeklyError
    ValidateDays -->|Yes| ValidateWeeklyTimes{Valid HH:MM times and end after start?}
    ValidateWeeklyTimes -->|No| WeeklyError
    ValidateWeeklyTimes -->|Yes| ReplaceWeekly[Replace user's existing weekly availability]
    ReplaceWeekly --> WeeklySuccess[Return success and refresh availability]

    Choice -->|Date-specific exception| ExceptionAction{Choose exception action}
    ExceptionAction -->|Add| AddException[Submit exception date and type]
    ExceptionAction -->|Update| UpdateException[Select existing exception and submit changes]
    ExceptionAction -->|Delete| DeleteException[Select existing exception]

    AddException --> ValidateExceptionDate{Valid ISO date?}
    ValidateExceptionDate -->|No| ExceptionError[Return HTTP 400]
    ValidateExceptionDate -->|Yes| ExceptionType{Exception type?}

    ExceptionType -->|Unavailable| ClearTimes[Set start and end times to null]
    ExceptionType -->|Override| ValidateOverride[Validate start and end times]
    ValidateOverride --> OverrideValid{Valid times and end after start?}
    OverrideValid -->|No| ExceptionError
    OverrideValid -->|Yes| CheckDuplicate[Check for existing exception on date]
    ClearTimes --> CheckDuplicate
    CheckDuplicate --> Duplicate{Exception already exists for date?}
    Duplicate -->|Yes| DuplicateError[Return HTTP 409]
    Duplicate -->|No| SaveException[Create date-specific exception]
    SaveException --> ExceptionSuccess[Return success and refresh availability]

    UpdateException --> ExistingException{Exception belongs to current user?}
    ExistingException -->|No| NotFound[Return HTTP 404]
    ExistingException -->|Yes| UpdateType{New exception type?}
    UpdateType -->|Unavailable| UpdateClearTimes[Clear start and end times]
    UpdateType -->|Override| UpdateValidateTimes[Validate override times]
    UpdateValidateTimes --> UpdateTimesValid{Valid times and end after start?}
    UpdateTimesValid -->|No| ExceptionError
    UpdateTimesValid -->|Yes| SaveUpdatedException[Update exception]
    UpdateClearTimes --> SaveUpdatedException
    SaveUpdatedException --> ExceptionSuccess

    DeleteException --> DeleteExisting{Exception belongs to current user?}
    DeleteExisting -->|No| NotFound
    DeleteExisting -->|Yes| RemoveException[Delete exception]
    RemoveException --> ExceptionSuccess

    DirectSuccess --> End((End))
    WeeklySuccess --> End
    ExceptionSuccess --> End
    DirectError --> End
    WeeklyError --> End
    ExceptionError --> End
    DuplicateError --> End
    NotFound --> End
```

## 4. Study Planning

This activity diagram describes how a student prepares study planning preferences before generating a schedule. It covers reviewing academic data and configuring study session and break durations.

```mermaid
flowchart TD
    Start((Start)) --> OpenPlanning[Open study planning]
    OpenPlanning --> ReviewData[Review subjects, lectures and exams]

    ReviewData --> DataReady{Required study data available?}
    DataReady -->|No| AddData[Add or update academic data]
    AddData --> ReviewData

    DataReady -->|Yes| OpenSettings[Open study preferences]
    OpenSettings --> LoadPreferences[Load saved session and break durations]
    LoadPreferences --> EditPreferences{Change preferences?}

    EditPreferences -->|No| Ready[Preferences ready]
    EditPreferences -->|Yes| SubmitPreferences[Submit session and break durations]

    SubmitPreferences --> ParseValues[Convert submitted values to integers]
    ParseValues --> ValidValues{Values within allowed ranges?}

    ValidValues -->|No| DisplayError[Display validation error and keep existing preferences]
    DisplayError --> SubmitPreferences

    ValidValues -->|Yes| SavePreferences[Save preferences for current user]
    SavePreferences --> SaveSuccess{Save successful?}

    SaveSuccess -->|No| DisplayError
    SaveSuccess -->|Yes| Ready

    Ready --> Continue[Continue to schedule generation]
    Continue --> End((End))
```

## 5. Schedule Generation and Smart Rescheduling

This activity diagram describes how the system generates or regenerates a student's study schedule. It includes availability preparation, exam deadlines, completed-session preservation, incomplete-session replacement, and unscheduled study time.

```mermaid
flowchart TD
    Start((Start)) --> Request[Submit schedule generation request]
    Request --> LoadData[Load user's lectures, exams, availability, sessions and preferences]

    LoadData --> PrepareAvailability[Prepare available time slots]
    PrepareAvailability --> ExceptionCheck{Date-specific exception exists?}

    ExceptionCheck -->|Unavailable| NoSlots[Exclude all availability for that date]
    ExceptionCheck -->|Override| OverrideSlots[Use exception time slots only]
    ExceptionCheck -->|No exception| RegularSlots[Use direct-date and weekly availability]

    NoSlots --> FilterSlots[Remove past and invalid time slots]
    OverrideSlots --> FilterSlots
    RegularSlots --> FilterSlots

    FilterSlots --> TodayCheck{Availability date is today?}
    TodayCheck -->|Yes| ClipTime[Clip start time to current time and remove elapsed slots]
    TodayCheck -->|No| KeepTime[Keep valid future time slots]
    ClipTime --> ValidatePreferences[Validate session and break durations]
    KeepTime --> ValidatePreferences

    ValidatePreferences --> PreferencesValid{Preferences valid?}
    PreferencesValid -->|No| PreferenceError[Return validation error]
    PreferencesValid -->|Yes| SeparateSessions[Separate completed and incomplete study sessions]

    SeparateSessions --> PreserveCompleted[Preserve completed sessions]
    PreserveCompleted --> Generate[Generate schedule using completed sessions]

    Generate --> SchedulerSteps[Calculate remaining lecture time and exam deadlines]
    SchedulerSteps --> FreeSlots[Remove occupied time from available slots]
    FreeSlots --> Allocate[Allocate sessions within free slots before exam deadlines]

    Allocate --> BreakCheck[Respect configured breaks between sessions]
    BreakCheck --> RemainingCheck{Unscheduled lecture time remains?}

    RemainingCheck -->|Yes| ReportUnscheduled[Record lecture ID and remaining minutes]
    RemainingCheck -->|No| PrepareResult[Prepare generated sessions]

    ReportUnscheduled --> PrepareResult
    PrepareResult --> ReplaceIncomplete[Replace user's incomplete study sessions]
    ReplaceIncomplete --> SaveSuccess{Database replacement successful?}

    SaveSuccess -->|No| SaveError[Return database or replacement error]
    SaveSuccess -->|Yes| KeepCompleted[Keep completed sessions unchanged]
    KeepCompleted --> DisplaySchedule[Display updated schedule and unscheduled time]

    DisplaySchedule --> End((End))
    PreferenceError --> End
    SaveError --> End
```
