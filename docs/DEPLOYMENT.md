# Production Deployment Guide

## 1. Deployment Status

The Smart Study Planner application is currently designed for local development and testing.

A production hosting provider has not yet been selected, and the application has not been deployed to a public production environment.

The following production configurations are still pending:

- Hosting provider and production server.
- Production application server.
- Environment variables and secret management.
- Persistent database storage.
- HTTPS configuration.
- Automated production deployment.
- Backup and recovery procedures.

## 2. Current Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.13 |
| Web Framework | Flask |
| Database | SQLite |
| Application Entry Point | `app.py` |
| Database Initialization | `database/db.py` |
| Dependencies | `requirements.txt` |
| Automated Testing | Pytest |
| Continuous Integration | GitHub Actions |

## 3. Local Environment Setup

### Prerequisites

- Python 3.13 recommended.
- Git.
- VS Code recommended.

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

Open the application in your browser:

`http://127.0.0.1:5000/`

## 4. Production Configuration

Production configuration has not yet been implemented.

Before deployment, the team must:

- Select a hosting provider.
- Configure a production WSGI application server.
- Disable Flask debug mode.
- Configure required environment variables.
- Store sensitive credentials securely using the hosting provider's environment settings or GitHub Secrets where appropriate.
- Configure persistent storage for the SQLite database.

No production secrets or credentials should be committed to the repository.

## 5. Database Setup and Storage

The application currently uses SQLite.

The database initialization script is:

`database/db.py`

The database schema is defined in:

`database/schema.sql`

The current database file is stored at:

`database/study_planner.db`

The application initializes the database using `init_db()`.

The current implementation uses `CREATE TABLE IF NOT EXISTS` statements. A separate database migration framework has not been configured.

For production deployment, persistent storage must be configured to prevent database loss when the hosting environment restarts or redeploys.

A database migration strategy should also be established before introducing production schema changes.

## 6. HTTPS and Security

HTTPS has not yet been configured because the application does not currently have a production hosting environment.

Before public deployment:

- Enable HTTPS using the hosting provider's supported configuration.
- Disable Flask debug mode.
- Protect sensitive configuration values.
- Restrict access to production infrastructure.
- Review database access and backup permissions.

## 7. Continuous Integration and Deployment

The project currently uses GitHub Actions for Continuous Integration.

Workflow file:

`.github/workflows/python-tests.yml`

The workflow runs on pushes and pull requests.

It performs:

1. Repository checkout.
2. Python environment setup.
3. Dependency installation.
4. Python syntax validation.
5. Automated test execution using Pytest.

The current workflow does not perform production deployment.

Automated deployment must be configured after selecting a hosting provider and completing the live deployment setup.

For more information, see [CI/CD Workflow Documentation](ci-cd-workflow.md).

## 8. Deployment Verification

Production deployment verification is pending until a hosting provider is selected and the application is deployed.

After deployment, verification should include:

- Confirming that the application URL is accessible.
- Checking that the dashboard loads correctly.
- Testing course, lecture, and exam management.
- Testing study availability and schedule generation.
- Verifying database persistence after an application restart.
- Running the automated test suite.
- Checking application logs for errors.

## 9. Backup and Recovery

Production backup and recovery procedures have not yet been configured.

Before production use, the team should:

- Schedule regular backups of the SQLite database.
- Store backups separately from the application instance.
- Restrict access to backup files.
- Test database restoration periodically.
- Document the recovery procedure.

For the current local setup, the database file is:

`database/study_planner.db`

## 10. Troubleshooting

| Problem | Possible Solution |
|---|---|
| Application does not start | Verify Python installation and installed dependencies. |
| Missing Python packages | Run `python -m pip install -r requirements.txt`. |
| Database tables are missing | Run `python -m database.db`. |
| Database changes are not saved | Check database file location and file permissions. |
| Tests fail | Run `python -m pytest -v` and review the error output. |
| Application is unavailable | Verify that the Flask application is running. |

## 11. Maintenance

Recommended maintenance activities include:

- Keep Python dependencies updated.
- Run automated tests before merging changes.
- Review GitHub Actions results.
- Back up production data regularly after deployment.
- Monitor application logs.
- Review security configuration before each production release.

## 12. Pending Production Requirements

The following tasks must be completed before this guide can describe a fully operational production environment:

- [ ] Select a hosting provider.
- [ ] Deploy the application to a production environment.
- [ ] Configure a production WSGI server.
- [ ] Configure environment variables and secrets.
- [ ] Set up persistent database storage.
- [ ] Configure HTTPS.
- [ ] Implement automated deployment.
- [ ] Verify production functionality.
- [ ] Establish backup and recovery procedures.

**Current status:** Production deployment is pending. The application currently supports local execution, and GitHub Actions provides automated testing through Continuous Integration.