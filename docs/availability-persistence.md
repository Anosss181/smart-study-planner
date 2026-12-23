# Availability persistence — Phase 1 follow-up

Issue [#43](https://github.com/Anosss181/smart-study-planner/issues/43)
records the Phase 1 report that saved availability was not displayed as
expected. The original evaluation failure has not been reproduced and its
root cause remains unconfirmed.

## Current behavior

The application initializes the database on startup. With no `DATABASE_URL`,
SQLite uses `database/study_planner.db` by default. `DB_PATH` can override
that path. When `DATABASE_URL` is set, the application uses PostgreSQL.
SQLite initialization creates tables for a new database and checks or migrates
an existing database according to its schema version.

Weekly availability is saved by replacing the student's weekly slots in a
transaction. The availability page reads the saved slots on each request.
Multiple slots on the same day are supported, and overlapping slots are
rejected before replacement. Removing all weekly slots can also be saved.
The scheduler expands the weekly slots into dated intervals and applies date
exceptions before generating study sessions.

## Verification

1. Save Monday 09:00–11:00 and 13:00–15:00.
2. Reload the availability page and compare the saved values.
3. Stop the application and start a new process using the same database.
4. Open the availability page and confirm both intervals remain.
5. Generate a schedule using multiple weekly intervals and check session times.

Local SQLite verification passed using a temporary database. Automated
regressions are in `tests/test_availability_restart.py`,
`tests/test_availability_regression.py`, `tests/test_study_data.py` and
`tests/test_schedule_integration.py`. The restart test launches two separate
Python processes using the same temporary database.

This evidence covers local persistence. Hosting storage and redeployment
still require verification in the deployed environment. The historical
failure and its root cause remain open for team confirmation.
