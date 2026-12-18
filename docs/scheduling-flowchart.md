
# Scheduling Algorithm Flowchart

This flowchart illustrates the Phase 2 scheduling workflow, including user-specific availability, scheduling preferences, exam prioritization, and smart rescheduling.

```mermaid
flowchart TD
    A([Start]) --> B[Get authenticated user ID]
    B --> C[Load user's lectures, exams, preferences, and existing sessions]
    C --> D[Load weekly availability and date-specific exceptions]
    D --> E[Prepare availability within the scheduling date range]

    E --> F{Is there an exception for this date?}
    F -- Unavailable --> G[Skip availability for this date]
    F -- Override --> H[Use override time slots]
    F -- No exception --> I[Use matching weekly availability]

    G --> J[Continue preparing dates]
    H --> J
    I --> J
    J --> K[Include valid direct-date availability]
    K --> L[Remove past dates and invalid or expired slots]
    L --> M[Pass prepared availability to scheduler]

    M --> N{Are session and break durations valid?}
    N -- No --> O[Raise ValueError]
    O --> Z([End])
    N -- Yes --> P[Calculate completed-session minutes per lecture]

    P --> Q[Prepare and sort availability slots]
    Q --> R[Merge overlapping or adjacent slots on the same date]
    R --> S[Remove occupied time and required breaks]
    S --> T[Filter out completed lectures]
    T --> U[Sort pending lectures by nearest exam deadline, then lecture ID]

    U --> V{More pending lectures?}
    V -- No --> W[Return generated sessions and unscheduled time]
    V -- Yes --> X[Calculate remaining lecture duration]

    X --> Y{Is remaining duration greater than zero?}
    Y -- No --> V
    Y -- Yes --> AA[Get nearest exam deadline]

    AA --> AB{More available slots before deadline?}
    AB -- No --> AC{Is study time still remaining?}
    AB -- Yes --> AD[Check slot date is before exam deadline]
    AD -- No --> AB
    AD -- Yes --> AE[Calculate free minutes in current slot]

    AE --> AF[Apply required break after previous generated session]
    AF --> AG{Is usable time available?}
    AG -- No --> AB
    AG -- Yes --> AH[Choose minimum of session limit, remaining lecture time, and usable slot time]

    AH --> AI[Create study session]
    AI --> AJ[Advance slot start by session and break duration]
    AJ --> AK[Update remaining lecture duration]
    AK --> AL{Is lecture duration remaining?}
    AL -- Yes --> AB
    AL -- No --> AB

    AC -- Yes --> AM[Record remaining minutes as unscheduled]
    AC -- No --> V
    AM --> V

    W --> AN[Delete only this user's incomplete sessions]
    AN --> AO[Preserve completed sessions]
    AO --> AP[Insert newly generated sessions for this user]
    AP --> AQ{Did replacement succeed?}
    AQ -- No --> AR[Rollback database transaction]
    AR --> Z
    AQ -- Yes --> AS[Commit database transaction]
    AS --> Z
```

## Key Notes

- Availability is prepared using the authenticated user's weekly availability, direct-date availability, and date-specific exceptions.
- An unavailable exception suppresses availability for that date. An override exception replaces weekly availability for that date.
- Past dates and invalid or expired time slots are excluded.
- Completed sessions are preserved and their scheduled minutes are accounted for.
- Pending lectures are prioritized by their nearest exam deadline.
- The scheduler respects the configured study session duration and break duration.
- Rescheduling replaces only incomplete sessions belonging to the current user.
- Database replacement is transactional. If an error occurs, the operation is rolled back.
- Remaining study time that cannot be scheduled is returned in the `unscheduled` result.
