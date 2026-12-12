
# Smart Study Planner - UML Deployment Diagram

## 1. Deployment Overview

The Smart Study Planner uses a local deployment architecture during Phase 1.

All application components run on the user's computer. The user accesses the application through a web browser, while the Flask server processes requests and communicates with a local SQLite database.

Public deployment is outside the current Phase 1 scope.

## 2. UML Deployment Diagram

```mermaid
flowchart TB
    subgraph DEVICE["User's Computer"]
        subgraph BROWSER["Web Browser"]
            UI["Smart Study Planner UI<br/>HTML, CSS, Bootstrap, JavaScript"]
        end

        subgraph PYTHON["Python 3.13 Runtime Environment"]
            FLASK["Flask Application<br/>app.py"]
            ROUTES["Flask Blueprints<br/>Courses, Lectures, Exams,<br/>Study Data, Schedule"]
            SERVICES["Scheduler Service<br/>scheduler.py"]
            OPS["Database Operations<br/>operations.py"]
        end

        subgraph STORAGE["Local Storage"]
            DB[("SQLite Database<br/>study_planner.db")]
        end

        UI <-->|"HTTP - localhost:5000"| FLASK
        FLASK --> ROUTES
        ROUTES --> SERVICES
        ROUTES --> OPS
        SERVICES --> OPS
        OPS <-->|"SQL Queries"| DB
    end

    subgraph EXTERNAL["External Development Environment"]
        GITHUB["GitHub Repository"]
        ACTIONS["GitHub Actions<br/>CI Workflow"]
        GITHUB --> ACTIONS
    end

    GITHUB -.->|"Source Code Updates"| DEVICE
```

## 3. Deployment Nodes

### User's Computer
The user's local machine hosts all application components during Phase 1.

### Web Browser
Displays the application interface and sends HTTP requests to the Flask server.

### Python Runtime Environment
Runs Python 3.13 and hosts the Flask application, routes, and scheduling service.

### Flask Application
The Flask server runs locally at `http://127.0.0.1:5000/` and handles application requests.

### SQLite Database
Stores courses, lectures, exams, availability, and study sessions in a local database file.

### External Development Environment
GitHub stores the project source code, while GitHub Actions runs automated CI checks on pushes and pull requests. Neither is part of the application's runtime deployment.

## 4. Deployment Characteristics

- Deployment type: Local deployment.
- Application server: Flask development server.
- Runtime: Python 3.13.
- Database: Local SQLite database.
- Access: Localhost (`127.0.0.1:5000`).
- Public hosting: Not included in Phase 1.
- Authentication: Not implemented.

## 5. Deployment Workflow

1. The user starts the application using `python app.py`.
2. Flask initializes the application and database.
3. The user opens the application in a web browser.
4. The browser sends requests to the local Flask server.
5. Flask routes process requests and call the required services or database operations.
6. SQLite stores and retrieves application data.
7. Flask returns responses to the browser.

