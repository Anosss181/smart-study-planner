

\# Scheduling Algorithm Flowchart



This flowchart illustrates how the Smart Study Planner generates study sessions based on lecture duration, exam deadlines, available study time, and existing sessions.



```mermaid

flowchart TD

    A([Start]) --> B{Is session duration positive?}



    B -- No --> C[Raise ValueError]

    C --> Z([End])



    B -- Yes --> D[Find nearest exam date for each subject]

    D --> E[Calculate already scheduled minutes for each lecture]

    E --> F[Prepare available time slots]

    F --> G[Remove invalid time slots]

    G --> H[Sort and merge overlapping availability slots]

    H --> I[Remove time occupied by existing sessions]

    I --> J[Filter out completed lectures]

    J --> K[Sort pending lectures by nearest exam date]



    K --> L{More pending lectures?}

    L -- No --> Y[Return generated sessions and unscheduled time]

    Y --> Z



    L -- Yes --> M[Calculate remaining duration for lecture]

    M --> N{Is remaining duration greater than zero?}



    N -- No --> L

    N -- Yes --> O[Get lecture exam deadline]



    O --> P{More free time slots?}

    P -- No --> X{Is remaining time greater than zero?}

    P -- Yes --> Q[Check slot date against exam deadline]



    Q -- Slot date on or after deadline --> P

    Q -- Slot date before deadline --> R[Calculate available minutes in slot]



    R --> S{Is available time greater than zero?}

    S -- No --> P

    S -- Yes --> T[Calculate session duration using the minimum of session limit, remaining lecture time, and available time]



    T --> U[Create study session]

    U --> V[Update slot start time and remaining lecture duration]

    V --> W{Is remaining duration greater than zero?}



    W -- Yes --> R

    W -- No --> P



    X -- Yes --> AA[Add remaining minutes to unscheduled list]

    X -- No --> L

    AA --> L

```



