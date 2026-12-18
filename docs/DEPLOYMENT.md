# Production Deployment Guide

## 1. Deployment Overview

The Smart Study Planner application is deployed on **PythonAnywhere**.

- **Live URL:** https://smartstudyplanner.pythonanywhere.com/
- **Hosting Provider:** PythonAnywhere
- **Application Framework:** Flask
- **Production Database:** SQLite
- **Application Server:** PythonAnywhere WSGI
- **Deployment Method:** GitHub Actions with the PythonAnywhere API
- **Continuous Integration:** GitHub Actions

The application supports user registration, authentication, user-specific data, course and lecture management, exam tracking, study availability, schedule generation, and study session tracking.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.13 |
| Web Framework | Flask 3.1.3 |
| Database | SQLite |
| Database Support | SQLite and PostgreSQL |
| Production Hosting | PythonAnywhere |
| Application Server | PythonAnywhere WSGI |
| Testing | Pytest |
| CI/CD | GitHub Actions |
| Deployment API | PythonAnywhere API |

## 3. Local Environment Setup

### Prerequisites

- Python 3.13
- Git
- VS Code (recommended)

### Clone the Repository

```bash
git clone https://github.com/Anosss181/smart-study-planner.git
cd smart-study-planner
```

### Create a Virtual Environment

```bash
python -m venv .venv
```

### Activate the Virtual Environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source .venv/bin/activate
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Initialize the Database

```bash
python -m database.db
```

### Run the Application

```bash
python app.py
```

Open:

`http://127.0.0.1:5000/`

## 4. Production Hosting and Configuration

### Hosting Provider

The application is hosted on PythonAnywhere using the following configuration:

- Website: `smartstudyplanner.pythonanywhere.com`
- Project directory: `/home/smartstudyplanner/smart-study-planner`
- Virtual environment: `/home/smartstudyplanner/.virtualenvs/smartstudyplanner-venv`

### WSGI Configuration

PythonAnywhere uses its WSGI configuration to load the Flask application.

The production configuration:

- Loads the application's secret key from a separate file.
- Sets `APP_ENV=production`.
- Creates the Flask application using `create_app()`.
- Runs the application with Flask debug mode disabled.

### Environment Variables and Secrets

The application requires the following environment configuration:

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Protects Flask sessions |
| `APP_ENV` | Identifies the production environment |
| `DATABASE_URL` | Optional database connection configuration |

The production secret key is stored outside the repository at:

`/home/smartstudyplanner/.smartstudyplanner_secret`

Sensitive credentials must never be committed to GitHub.

GitHub Actions uses repository secrets for deployment credentials:

- `PA_USERNAME`
- `PA_API_TOKEN`

These secrets are configured through the repository's GitHub Actions secrets settings.

## 5. Database Setup and Persistent Storage

The application supports SQLite and PostgreSQL.

The current production deployment uses SQLite.

The database is stored on the PythonAnywhere filesystem, separately from the deployment process. The deployment script excludes local database files, preventing application uploads from overwriting production database data.

Database initialization and schema management are handled by the application's database module.

The project also includes PostgreSQL support for environments configured with `DATABASE_URL`.

For production maintenance:

- Keep the database file in persistent storage.
- Do not include production database files in Git commits.
- Back up the database before making significant changes.
- Verify database persistence after deployments and application reloads.

## 6. HTTPS and Security

The production website is accessible over HTTPS.

The application uses production security settings, including:

- Flask debug mode disabled.
- Secure session cookies in production.
- HTTP-only session cookies.
- `SameSite=Lax` cookie configuration.
- Session lifetime limited to eight hours.
- Required secret key configuration.
- User-specific data access and ownership validation.

Production secrets are stored separately from the source code.

## 7. Continuous Integration and Deployment

The project uses GitHub Actions to automate testing and deployment.

Workflow file:

`.github/workflows/python-tests.yml`

The workflow contains two jobs.

### Continuous Integration (Test Job)

The test job runs on pushes and pull requests.

It performs:

1. Repository checkout.
2. Python 3.13 setup.
3. Dependency installation.
4. Python syntax validation using `compileall`.
5. Automated testing using Pytest.

### Continuous Deployment (Deploy Job)

The deployment job runs only when code is pushed to the `main` branch and the test job succeeds.

The deployment process:

1. Checks out the repository.
2. Sets up Python.
3. Installs the deployment dependency.
4. Executes `.github/scripts/deploy.py`.
5. Uploads tracked application files to PythonAnywhere.
6. Excludes local databases, environment files, virtual environments, and GitHub workflow files.
7. Reloads the PythonAnywhere website.

The deployment script uses GitHub Actions secrets to authenticate with the PythonAnywhere API.

Deployment is therefore automated after successful tests and a push to `main`.

For more information, see [CI/CD Workflow Documentation](ci-cd-workflow.md).

## 8. Deployment Verification

The production deployment was verified by accessing:

https://smartstudyplanner.pythonanywhere.com/

The following functionality was checked:

- Website accessibility.
- User registration and login.
- Subject and course management.
- Lecture and exam management.
- Study availability.
- Schedule generation.
- Study session creation and completion.
- Dashboard functionality.
- Data persistence after logout and login.
- User data isolation between accounts.

GitHub Actions also provides automated test results before deployment.

## 9. Backup and Recovery

The production database uses SQLite and is stored on PythonAnywhere.

Regular database backups are recommended to protect user data.

Recommended backup procedure:

1. Access the PythonAnywhere Bash console.
2. Create a backup of the production SQLite database.
3. Store the backup separately from the application directory.
4. Restrict access to backup files.
5. Verify that backups can be restored.

Before restoring a backup, stop or avoid concurrent application writes to the database.

A backup should be restored only after verifying the correct database file and preserving a copy of the current database.

## 10. Troubleshooting

| Problem | Possible Solution |
|---|---|
| Application does not start | Check PythonAnywhere error logs and WSGI configuration. |
| Missing Python packages | Install dependencies in the configured virtual environment. |
| Database tables are missing | Check database initialization and application logs. |
| Login or session problems | Verify the production secret key and cookie settings. |
| Deployment fails | Review the GitHub Actions deployment job logs. |
| HTTP 429 during deployment | Check API rate limits and retry messages. |
| Website is unavailable | Check the PythonAnywhere Web tab and reload the application. |
| Changes are not visible | Confirm that deployment completed successfully and reload the website if needed. |

## 11. Maintenance

Recommended maintenance activities include:

- Keep dependencies updated.
- Run automated tests before merging changes.
- Review GitHub Actions workflow results.
- Monitor PythonAnywhere application and error logs.
- Back up production database data regularly.
- Review security settings before production releases.
- Check PythonAnywhere account hosting limits and website renewal requirements.

For PythonAnywhere free accounts, the website must be manually extended according to the provider's renewal requirements.

## 12. Production Deployment Status

The production deployment is operational.

| Requirement | Status |
|---|---|
| Hosting provider selected | Completed |
| Public application deployment | Completed |
| Production WSGI configuration | Completed |
| Environment secrets configured | Completed |
| Persistent database storage | Configured |
| HTTPS | Enabled |
| Automated testing | Implemented |
| Automated deployment | Implemented |
| Production functionality verification | Completed |
| Backup and recovery | Manual backup procedure recommended |

**Current status:** The Smart Study Planner application is deployed and accessible online. GitHub Actions automates testing and deployment to PythonAnywhere.