# Smart Study Planner — System Acceptance Testing

- **Issue:** [#77](https://github.com/Anosss181/smart-study-planner/issues/77)
- **Initial review date:** 2026-12-16
- **Initial application baseline:** [`4f5cddd`](https://github.com/Anosss181/smart-study-planner/commit/4f5cddd652befe5921894b7e69fca4e01221565e)
- **Reference:** [SRS](SRS.md) · [Phase 2 milestone](https://github.com/Anosss181/smart-study-planner/milestone/2)
- **Overall verdict:** PRELIMINARY — final acceptance not granted.

## 1. Scope and evidence rules

This is a living acceptance record for the integrated application and the Phase 2 delivery requirements. The final run must use the actual release revision and be repeated after the remaining features are integrated. An implemented feature, closed issue, green workflow or previous test report is not by itself evidence that a new acceptance test has passed.

Status definitions: PASS = executed with observed expected result; FAIL = executed with unexpected result; NOT RUN = not executed for this record; BLOCKED = prerequisite not yet available; PREVIOUS = historical evidence only. Record each execution's date, revision, environment, tester and result. Link separate defect issues for failures. Do not include credentials, session tokens, real student information or database connection strings.

## 2. Verified baseline evidence (not a new run)

| Evidence | Result | Source / limitation |
| --- | --- | --- |
| Local regression during Scrum follow-up, 16 Dec 2026 | 375 passed, 6 skipped, 50 subtests passed; 57.56 s | [PR #105](https://github.com/Anosss181/smart-study-planner/pull/105); reported local run on documentation branch based on the application baseline |
| PostgreSQL tests in that run | 6 skipped | `TEST_DATABASE_URL` not configured; no PostgreSQL pass claimed |
| Main baseline CI/CD | Test and deploy jobs successful | [Workflow run](https://github.com/Anosss181/smart-study-planner/actions/runs/49582883402); not proof of browser behavior or persistence |
| Settings feature | Merged | [PR #104](https://github.com/Anosss181/smart-study-planner/pull/104); custom sessions and breaks; rescheduling separate |
| Database and academic review | Accepted | [#46](https://github.com/Anosss181/smart-study-planner/issues/46), [#48](https://github.com/Anosss181/smart-study-planner/issues/48), [#49](https://github.com/Anosss181/smart-study-planner/issues/49); prior reported manual verification |

## 3. Execution log

| Run | Revision | Environment | Date / tester | Result / evidence |
| --- | --- | --- | --- | --- |
| Local regression after test fix | Local fix working tree, subsequently committed as `8a0bb8f` | Windows, Python 3.15.0; isolated SQLite fixtures and local PostgreSQL 17.12 | 16 Dec 2026 / Anas | PASS — 381 passed, 50 subtests passed, 0 skipped, 0 failures; 71.97 s |
| PostgreSQL integration before fix | Local pre-fix working tree; exact execution HEAD not recorded | Windows, Python 3.15.0; dedicated local PostgreSQL 17.12 | 16 Dec 2026 / Anas | FAIL — 4 passed, 2 failed; 1.67 s; [#107](https://github.com/Anosss181/smart-study-planner/issues/107) |
| PostgreSQL integration after fix | Local fix working tree, subsequently committed as `8a0bb8f` | Same dedicated local PostgreSQL test environment | 16 Dec 2026 / Anas | PASS — 6 passed, 0 skipped, 0 failures; 2.18 s |
| Local functional browser | Record HEAD | Separate development SQLite database | Pending | NOT RUN |
| Live smoke and functional acceptance | Confirm deployed revision | PythonAnywhere / test accounts | Pending | NOT RUN |
| Final regression and CI/CD | Final release revision | Local and CI | Pending | BLOCKED — remaining features |

### 3.1 PostgreSQL defect investigation and resolution — 16 December 2026

The initial PostgreSQL-specific run exposed two `TypeError` failures: `get_user_preferences` received a positional argument despite requiring keyword-only `user_id`, and `update_user_preferences` received multiple values for `session_duration`. Connectivity, schema, insert/read and foreign-key tests passed before the fix. The defect was recorded separately as [#107](https://github.com/Anosss181/smart-study-planner/issues/107).

The fix corrected three calls in `tests/test_postgresql.py` without changing application source or existing assertions. All six PostgreSQL tests then passed, followed by the full regression suite with no skipped or failed tests. The local change was transferred to `fix/postgresql-preference-tests` as [`6a97209`](https://github.com/Anosss181/smart-study-planner/commit/6a97209e25893124a2f1fb13948e0e0896593d42) and merged through [PR #108](https://github.com/Anosss181/smart-study-planner/pull/108) into `main` at [`749772d`](https://github.com/Anosss181/smart-study-planner/commit/749772deb51bb8fa85162a6d007c865921814a72). Issue #107 is closed.

| PostgreSQL case | Before fix | After fix |
| --- | --- | --- |
| Connection | PASS | PASS |
| Schema tables | PASS | PASS |
| Default user preferences | FAIL | PASS |
| Update user preferences | FAIL | PASS |
| Insert and read | PASS | PASS |
| Foreign-key constraint | PASS | PASS |

Evidence: local terminal results supplied by Anas; the PR records the fix and local regression results. The dedicated PostgreSQL database was local, not the production database. The tests ran before the fix was committed; the commit references identify the recorded change, not a separately executed post-merge run. Both PR test checks succeeded, but the CI workflow does not provision PostgreSQL, so those checks do not establish PostgreSQL coverage. No formal GitHub peer approval was recorded for PR #108 when checked after merge.

The local tests used Python 3.15.0; CI uses Python 3.13. Repeat the PostgreSQL and full regression suites on the final integrated revision using the supported Python 3.13 environment. These results do not verify the actual production backend, browser behavior or persistence after deployment.

## 4. Functional acceptance matrix

Run the following against test data, first on an isolated local database and then on the hosted application where appropriate. Use independent accounts A and B, future dates relative to the test day, unique disposable records and no real student data. Record observed results and evidence alongside each case.

| ID | SRS trace | Scenario and expected result | Status |
| --- | --- | --- | --- |
| AT-01 | FR-AUTH-01–03,07; UC-01 | Register A and B; reject duplicate email including case variants, invalid email, short password and mismatched confirmation; no unintended account. | NOT RUN |
| AT-02 | FR-AUTH-04–07; UC-02,08 | Correct login succeeds; wrong credentials fail; anonymous access to protected pages is denied; logout clears session and protected URL requires login again. | NOT RUN |
| AT-03 | FR-COURSE-01–02; UC-03 | Create, view, edit, reload and delete an eligible course; reject duplicate code within A, allow same code for B; preserve dependent records. | NOT RUN |
| AT-04 | FR-LECT-01–03; UC-03 | Create lecture, reject invalid duration/title, edit and reload; delete eligible lecture; reject deletion of lecture with linked sessions. | NOT RUN |
| AT-05 | FR-EXAM-01–03; UC-03 | Create and edit valid exam, reject invalid date, persist updates, delete eligible exam; new generation respects revised deadline. | NOT RUN |
| AT-06 | FR-AV-01–03; UC-04 | Save recurring weekly and dated intervals; reload, log out/in and generate with saved hours; reject reversed times/invalid dates. Restart verification in AT-17. | NOT RUN — #43 remains open |
| AT-07 | FR-AV-04,06 | Create two non-overlapping slots for one weekday; edit/delete independently; reject overlaps; isolate by owner. | BLOCKED — #50 |
| AT-08 | FR-AV-05–06 | Exclude a recurring date, override with specific hours, remove exception and restore recurrence; isolate by owner. | BLOCKED — #51 |
| AT-09 | FR-SCH-01–04,06; UC-05 | Generate with two courses and distinct future exams; verify earlier deadline priority, no past/overlapping/out-of-slot sessions, no sessions on/after exam, correct unscheduled minutes; repeat generation without duplicate allocation. | NOT RUN |
| AT-10 | FR-SET-01–02 | Save 30-minute study sessions and 10-minute breaks; verify persistence, valid ranges (15–180 / 0–60), independent preferences and gaps in newly generated sessions. Rescheduling portion deferred to AT-11. | NOT RUN |
| AT-11 | FR-RES-01–03; FR-SET-02; UC-07 | Complete one session, change availability/deadlines, reschedule; preserve completed sessions, replace affected incomplete sessions, obey preferences/exceptions, no duplicates on repeat, rollback on failure and no cross-account changes. | BLOCKED — #52, #50, #51 |
| AT-12 | FR-SCH-05; FR-DASH-01–03; UC-06 | Check empty dashboard, then known session durations/counts; complete a session and verify completion and analytics update correctly. | NOT RUN |
| AT-13 | FR-CAL-01–02 | Inspect weekly calendar, previous/next weeks, empty week, session times/status; verify owner and date filtering. | NOT RUN |
| AT-14 | FR-AV-06; FR-SCH-06; NFR-SEC-02 | Switch between A and B; courses, lectures, exams, availability, settings, sessions and analytics remain separate; use existing automated isolation tests for direct unauthorized requests. | NOT RUN — repeat for new features |

## 5. Non-functional and deployment acceptance

| ID | SRS trace | Check / expected result | Status |
| --- | --- | --- | --- |
| AT-15 | NFR-SEC-01–06; NFR-REL-01 | Verify password hashing, authorization, CSRF, cookie flags, session rotation, missing-secret rejection, debug disabled, HTTPS and request-size limit using appropriate isolated tests and browser inspection. | NOT RUN |
| AT-16 | NFR-DATA-01–02 | Run SQLite integrity/migration regression and PostgreSQL tests on a disposable database; verify constraints and migration rollback. | PREVIOUS — local regression and all six PostgreSQL tests passed after #107; repeat on final release |
| AT-17 | NFR-DATA-03 | Save test records; coordinate an authorized restart/redeploy with Aliaa; confirm records persist and backend configuration is documented. Verify backup/restore only in a separate test environment. | NOT RUN |
| AT-18 | NFR-USE-01 | Desktop and mobile (~1280 px / 375 px) authentication, forms, navigation, calendar, validation and deletion confirmation remain usable. | NOT RUN |
| AT-19 | NFR-PERF-01 | Agree representative workload and targets with team, measure dashboard and schedule generation; SRS proposed 2 s and 5 s respectively, not an agreed or measured result. | NOT RUN |
| AT-20 | NFR-MAINT-01; NFR-CI-01; NFR-CD-01 | Verify final regression and CI/CD on release revision; inspect workflow gating. Any deliberate failing-test demonstration must be on a disposable non-main branch, with no production impact. | NOT RUN — earlier workflow green |
| AT-21 | NFR-DEP-01 | Open https://smartstudyplanner.pythonanywhere.com over HTTPS; complete core flows with disposable accounts; confirm deployment revision with maintainer. | NOT RUN |
| AT-22 | NFR-DOC-01 | Validate SRS, UML diagrams, Scrum records, milestones, README links and production guide against final implementation. | BLOCKED — outstanding documentation |

## 6. Team delivery checklist

| Gate | Current evidence / required follow-up |
| --- | --- |
| Ten planned team features and at least two per member | Verify #44, #45, #47, #48, #49, #50, #51, #52, #53, #54, #55 as applicable to the agreed feature list; #46 is supporting database work. Confirm exact official counting with team/course criteria. Availability and rescheduling remain open. |
| Phase 1 defects | #43 remains open; record reproduction, fix and regression proof. |
| Individual contributions | Check author/commit/PR history, distinct feature branches, atomic commits and peer reviews; gaps must be disclosed, not retroactively fabricated. |
| GitHub Project backlog | Check board statuses against closed/open issues and outstanding dependencies. |
| Technical documentation | Reconcile older SRS/diagrams with preferences, PostgreSQL, new availability/rescheduling and real deployment. #11, #12, #59–61, #75 remain open. |
| Agile documentation | #65 ongoing; [PR #105](https://github.com/Anosss181/smart-study-planner/pull/105) was approved and merged; actual asynchronous acceptance discussion and repository progress are recorded, but team-wide records still needed. |
| Final README | #76 draft PR #106; update after final integration and verify links and live URL. |
| Student Developer Pack | Confirm required evidence with each member without publishing private account information. |
| Demo | Rehearse register/login, academic records, availability, custom settings, schedule, rescheduling, progress/calendar, isolation and logout; prepare backup demonstration plan. |

## 7. Defects, risks and release blockers

- #43, #50, #51 and #52 remain open at the baseline. #69, #70 and #72 remain open for testing and integration.
- Six PostgreSQL tests passed locally after the #107 fix (see Section 3.1). The current CI workflow does not provision a dedicated PostgreSQL test database. Repeat on the final revision with Python 3.13; local PostgreSQL coverage does not establish full backend parity or production persistence.
- Live application behavior, actual production database backend, persistence after restart/redeployment and backup/restore are not independently confirmed in this record.
- #75, #65, #76 and remaining UML/user-story work must be reconciled before final delivery.
- PR #87 needs synchronization with the integrated application before merging its remaining scheduler tests.

Add any newly discovered defect as a separate GitHub issue with steps, expected and actual behavior, environment, revision and sanitized evidence. Do not mark a blocked or unexecuted case as passed.

## 8. Final release decision

- Release revision: Pending.
- Final test totals and skipped reasons: Pending.
- Live deployment and persistence evidence: Pending.
- Outstanding defects and agreed disposition: Pending.
- Team acceptance / demonstration date: Pending.

**Verdict: NOT YET ACCEPTED.** Revisit after all mandatory requirements are verified; close #77 only after final results and team delivery evidence are recorded in a reviewed PR.
