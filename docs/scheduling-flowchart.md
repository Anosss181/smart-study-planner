

\# Scheduling Algorithm Flowchart



This flowchart illustrates how the Smart Study Planner generates study sessions based on lecture duration, exam deadlines, available study time, and existing sessions.



```mermaid

flowchart TD

&#x20;   A(\[Start]) --> B{Is session duration positive?}



&#x20;   B -- No --> C\[Raise ValueError]

&#x20;   C --> Z(\[End])



&#x20;   B -- Yes --> D\[Find nearest exam date for each subject]

&#x20;   D --> E\[Calculate already scheduled minutes for each lecture]

&#x20;   E --> F\[Prepare available time slots]

&#x20;   F --> G\[Remove invalid time slots]

&#x20;   G --> H\[Sort and merge overlapping availability slots]

&#x20;   H --> I\[Remove time occupied by existing sessions]

&#x20;   I --> J\[Filter out completed lectures]

&#x20;   J --> K\[Sort pending lectures by nearest exam date]



&#x20;   K --> L{More pending lectures?}

&#x20;   L -- No --> Y\[Return generated sessions and unscheduled time]

&#x20;   Y --> Z



&#x20;   L -- Yes --> M\[Calculate remaining duration for lecture]

&#x20;   M --> N{Is remaining duration greater than zero?}



&#x20;   N -- No --> L

&#x20;   N -- Yes --> O\[Get lecture exam deadline]



&#x20;   O --> P{More free time slots?}

&#x20;   P -- No --> X{Is remaining time greater than zero?}

&#x20;   P -- Yes --> Q\[Check slot date against exam deadline]



&#x20;   Q -- Slot date on or after deadline --> P

&#x20;   Q -- Slot date before deadline --> R\[Calculate available minutes in slot]



&#x20;   R --> S{Is available time greater than zero?}

&#x20;   S -- No --> P

&#x20;   S -- Yes --> T\[Calculate session duration using the minimum of session limit, remaining lecture time, and available time]



&#x20;   T --> U\[Create study session]

&#x20;   U --> V\[Update slot start time and remaining lecture duration]

&#x20;   V --> W{Is remaining duration greater than zero?}



&#x20;   W -- Yes --> R

&#x20;   W -- No --> P



&#x20;   X -- Yes --> AA\[Add remaining minutes to unscheduled list]

&#x20;   X -- No --> L

&#x20;   AA --> L

```



