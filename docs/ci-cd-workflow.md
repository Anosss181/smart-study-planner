# CI/CD Workflow

## Overview

The Smart Study Planner project uses GitHub Actions
for Continuous Integration (CI).

The deployment stage will be configured after the team
selects a production hosting platform.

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
4. Checks Python files for syntax errors.
5. Runs the automated test suite using Pytest.

If any step fails, the workflow is marked as failed.

## Continuous Deployment

Automated deployment is not active yet because
the production hosting platform has not been selected.

After selecting a hosting provider, the team should:

1. Configure deployment to run only after successful tests.
2. Restrict deployment to changes pushed to `main`.
3. Store deployment credentials in GitHub Actions Secrets.
4. Configure production environment variables securely.
5. Verify the deployment workflow execution.

## GitHub Secrets

Deployment credentials must be stored under:

Repository Settings > Secrets and variables > Actions.

Sensitive credentials must never be committed to the repository.

## Workflow Verification

To view workflow execution results, visit:

https://github.com/Anosss181/smart-study-planner/actions

Successful CI runs indicate that the automated checks
and tests have passed.

## Current Status

- Continuous Integration: Implemented.
- Automated Testing: Implemented.
- Continuous Deployment: Pending hosting selection.
- Production Environment Configuration: Pending hosting selection.
