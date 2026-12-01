

# Scheduling Workflow Sequence Diagram



This sequence diagram illustrates the interaction between the user, Flask application, scheduler service, and database when generating and displaying a study schedule.



```mermaid

sequenceDiagram

    actor User

    participant Flask as Flask Application

    participant DB as Database

    participant Scheduler as Scheduler Service



    User->>Flask: Open /schedule (GET)

    Flask->>DB: Get study sessions

    DB-->>Flask: Return existing sessions

    Flask-->>User: Display schedule page



    User->>Flask: Click Generate Study Schedule (POST)



    Flask->>DB: Get lectures

    DB-->>Flask: Return lectures



    Flask->>DB: Get upcoming exams

    DB-->>Flask: Return exams



    Flask->>DB: Get availability

    DB-->>Flask: Return available time slots



    Flask->>DB: Get existing study sessions

    DB-->>Flask: Return existing sessions



    Flask->>Scheduler: generate_schedule(lectures, exams, availability, existing_sessions)

    Scheduler->>Scheduler: Prioritize lectures by exam deadlines

    Scheduler->>Scheduler: Allocate available time into study sessions

    Scheduler-->>Flask: Return generated sessions and unscheduled time



    loop For each generated session

        Flask->>DB: Save study session

        DB-->>Flask: Confirm saved session

    end



    Flask->>DB: Get all study sessions

    DB-->>Flask: Return updated study sessions



    Flask-->>User: Display schedule and generated count



    opt Some lectures could not be fully scheduled

        Flask-->>User: Display insufficient study time warning

    end

```



