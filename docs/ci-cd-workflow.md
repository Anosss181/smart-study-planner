# CI/CD Workflow

## Overview

The Smart Study Planner project uses GitHub Actions to automate Continuous Integration (CI) and Continuous Deployment (CD).

The application is deployed on PythonAnywhere, and successful changes pushed to the `main` branch are automatically deployed after passing the test job.

## Continuous Integration

The workflow is defined in:

`.github/workflows/python-tests.yml`

It runs automatically on:

- Push events.
- Pull request events.

The CI pipeline performs the following steps:

1. Checks out the repository.
2. Sets up Python 3.13.
3. Installs project dependencies.
4. Checks Python files for syntax errors using `compileall`.
5. Runs the automated test suite using Pytest.

If any step fails, the workflow is marked as failed.

## Continuous Deployment

Automated deployment is configured to deploy the application to PythonAnywhere.

The deployment job:

- Runs only on pushes to the `main` branch.
- Starts only after the test job succeeds.
- Checks out the repository.
- Sets up Python.
- Installs the `requests` dependency.
- Executes `.github/scripts/deploy.py`.

The deployment script:

1. Retrieves tracked files from Git.
2. Excludes GitHub workflow files, local database files, environment files, virtual environments, and generated cache files.
3. Uploads application files to the PythonAnywhere project directory using its API.
4. Reloads the PythonAnywhere website after successful uploads.

## GitHub Secrets

Deployment credentials are stored securely under:

Repository Settings > Secrets and variables > Actions.

The workflow uses the following repository secrets:

- `PA_USERNAME`
- `PA_API_TOKEN`

These credentials authenticate the deployment script with the PythonAnywhere API.

Sensitive credentials must never be committed to the repository.

## Deployment Verification

To view workflow execution results, visit:

[GitHub Actions](https://github.com/Anosss181/smart-study-planner/actions)

A successful test job confirms that the automated checks and tests have passed.

A successful deployment job confirms that the deployment script completed its upload and website reload operations.

The production application is available at:

https://smartstudyplanner.pythonanywhere.com/

## Current Status

- Continuous Integration: Implemented.
- Automated Testing: Implemented.
- Continuous Deployment: Implemented.
- Production Hosting: PythonAnywhere.
- Deployment Authentication: Configured using GitHub Actions Secrets.
- Automatic Website Reload: Implemented.
