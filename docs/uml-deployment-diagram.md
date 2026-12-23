# Smart Study Planner - UML Deployment Diagram

## 1. Deployment Overview

The Smart Study Planner uses a cloud-based deployment architecture hosted on PythonAnywhere.

Users access the application through a web browser using the public application URL. PythonAnywhere hosts the Flask application and runs it through its WSGI configuration using Python 3.13.

The application stores its production data in an SQLite database located in the project's database directory.

GitHub stores the source code, while GitHub Actions automates testing and deployment.

## 2. UML Deployment Diagram

```mermaid
flowchart TB
    USER["User"]

    subgraph CLIENT["Client Device"]
        BROWSER["Web Browser"]
        UI["Smart Study Planner UI<br/>HTML, CSS, Bootstrap, JavaScript"]
        BROWSER --> UI
    end

    subgraph HOSTING["PythonAnywhere Hosting Environment"]
        subgraph PYTHON["Python 3.13 Runtime"]
            WSGI["WSGI Configuration"]
            FLASK["Flask Application<br/>app.py"]
            ROUTES["Flask Blueprints<br/>Courses, Lectures, Exams,<br/>Study Data, Schedule"]
            SERVICES["Scheduler Service"]
            OPS["Database Operations"]
            
            WSGI --> FLASK
            FLASK --> ROUTES
            ROUTES --> SERVICES
            ROUTES --> OPS
            SERVICES --> OPS
        end

        subgraph STORAGE["Persistent Storage"]
            DB[("SQLite Database<br/>database/study_planner.db")]
        end

        OPS <-->|"SQL Queries"| DB
    end

    subgraph CICD["External Development Environment"]
        GITHUB["GitHub Repository"]
        ACTIONS["GitHub Actions<br/>Automated Tests and Deployment"]
        GITHUB --> ACTIONS
    end

    USER --> BROWSER
    UI <-->|"HTTPS Requests"| WSGI
    ACTIONS -.->|"Deploy Application Files"| HOSTING
```

## 3. Deployment Nodes

### Client Device
The user's device runs a web browser used to access the Smart Study Planner.

### Web Browser
Displays the application interface and sends HTTPS requests to the hosted application.

### PythonAnywhere Hosting Environment
Hosts the production application and provides the Python runtime environment.

### WSGI Configuration
Connects the PythonAnywhere web application server to the Flask application through its WSGI configuration file.

### Flask Application
Runs the application using Python 3.13 and handles incoming requests through Flask.

### Flask Blueprints
Organize application routes and functionality, including Courses, Lectures, Exams, Study Data, and Schedule.

### Database Operations
Handles database queries and communicates with the SQLite database.

### SQLite Database
Stores application data, including users, courses, lectures, exams, availability, and study sessions.

The production database is located at:

`/home/smartstudyplanner/smart-study-planner/database/study_planner.db`

### GitHub and GitHub Actions
GitHub stores the project source code. GitHub Actions automates testing and deployment to PythonAnywhere.

## 4. Deployment Characteristics

- Deployment type: Cloud-based deployment.
- Hosting provider: PythonAnywhere.
- Application server interface: WSGI.
- Runtime: Python 3.13.
- Framework: Flask.
- Database: SQLite.
- Database storage: Persistent project directory on PythonAnywhere.
- Public application URL: https://smartstudyplanner.pythonanywhere.com
- CI/CD: GitHub Actions.
- Deployment target: PythonAnywhere.

## 5. Deployment Workflow

1. Developers push code changes to the GitHub repository.
2. GitHub Actions automatically runs the testing workflow.
3. If the required checks pass on the main branch, the deployment workflow deploys the application files to PythonAnywhere.
4. PythonAnywhere serves the application through its WSGI configuration.
5. Users access the application through the public URL.
6. Flask processes incoming requests and communicates with the SQLite database.
7. The application returns responses to the user's browser.
