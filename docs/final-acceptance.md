# Smart Study Planner — System Acceptance Testing

- **Issue:** [#77](https://github.com/Anosss181/smart-study-planner/issues/77)
- **Initial review date:** 2026-12-16
- **Initial application baseline:** [`4f5cddd`](https://github.com/Anosss181/smart-study-planner/commit/4f5cddd652befe5921894b7e69fca4e01221565e)
- **Reference:** [SRS](SRS.md) · [Phase 2 milestone](https://github.com/Anosss181/smart-study-planner/milestone/2)
- **Overall verdict:** Release-candidate functional checks passed; final acceptance pending documented residual checks and team sign-off.

## 1. Scope and evidence rules

This is a living acceptance record for the integrated application and the Phase 2 delivery requirements. The final integrated application revision tested on 23 December 2026 is `b33fba8`. Repeat affected tests after any subsequent application-code changes. An implemented feature, closed issue, green workflow or previous test report is not by itself evidence that a new acceptance test has passed.

Status definitions: PASS = executed with observed expected result; REPORTED PASS = successful result confirmed by the named tester; PARTIAL = a core check passed but some listed criteria lack specific evidence; FAIL = unexpected result; NOT RUN = not executed for this record; PREVIOUS = historical evidence only. Automated and manual results are recorded separately. Record each execution's date, revision, environment, tester and result. Link separate defect issues for failures. Do not include credentials, session tokens, real student information or database connection strings.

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
| Final local regression | [`b33fba8`](https://github.com/Anosss181/smart-study-planner/commit/b33fba86cc0e8c3c12b0a91460c286404cd27cbc) | Windows, Python 3.15.0; SQLite fixtures and dedicated local PostgreSQL 17 test DB | 23 Dec 2026 / Anas | PASS — 423 passed, 51 subtests passed, 0 skipped, 0 failures; 43.34 s; local terminal output |
| Local functional browser | `b33fba8` | Separate development SQLite DB | 23 Dec 2026 / Anas | REPORTED PASS — all 15 manual categories (Section 3.2) |
| Live smoke test | Deployment workflow for `b33fba8` succeeded; deployed file SHA not inspected independently | PythonAnywhere / test account | 23 Dec 2026 / Anas | REPORTED PASS — account access and course record retained between logins |
| Production persistence after reload | Same hosted application | PythonAnywhere; production SQLite documented in deployment guide | 23 Dec 2026 / Aliaa (reload), Anas (verification) | REPORTED PASS — existing test course remained available after application reload |
| Integrated CI/CD | `b33fba8` | GitHub Actions, Python 3.13 | 23 Dec 2026 / workflow | PASS — [run #209](https://github.com/Anosss181/smart-study-planner/actions/runs/51208281523), test and deploy jobs both successful |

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

The local tests used Python 3.15.0; CI uses Python 3.13. The final integrated regression was repeated on the local Python 3.15.0 environment with PostgreSQL enabled; GitHub Actions used Python 3.13. A separate local Python 3.13 run with PostgreSQL remains unperformed. The historical results alone do not verify production behavior; see the later reported live checks.

### 3.2 Manual and production evidence — 23 December 2026

Anas confirmed all 15 local manual categories below on the integrated application. The originally unverified overlap and date-exception categories were subsequently tested and reported successful, including both Unavailable and Override. These are category-level reports, not detailed per-step logs or independently reproduced observations.

| Manual category | Reported result |
| --- | --- |
| Registration, login and logout | PASS |
| Course add/edit/delete | PASS |
| Lecture add/edit/delete | PASS |
| Exam add/edit/delete | PASS |
| Multiple availability slots | PASS |
| Overlapping-slot validation | PASS |
| Unavailable and override date exceptions | PASS |
| Custom session durations and breaks | PASS |
| Schedule generation | PASS |
| Smart rescheduling | PASS |
| Mark session completed | PASS |
| Dashboard and progress analytics | PASS |
| Weekly calendar | PASS |
| User data isolation | PASS |
| Local data persistence after restarting the app | PASS |

The full regression command was `python -m pytest -q -rs --tb=short`, with `TEST_DATABASE_URL` configured to a dedicated PostgreSQL test database. The terminal reported:

```text
423 passed, 51 subtests passed in 43.34s
```

No failure or skip was reported. Local testing did not use the production database.

The live smoke test included registration/login and a test course retained between logins. Aliaa subsequently performed a PythonAnywhere application reload, and Anas confirmed that the existing test course remained available afterward. This verifies that record's persistence across a reload as reported by the participants; it does not establish backup restoration, comprehensive production flow coverage or survival of a separate redeployment.

## 4. Functional acceptance matrix

The matrix connects the original detailed SRS procedures to current reported manual checks and regression evidence. Use disposable data and independent accounts for additional checks. A reported core-category pass does not establish each listed subcriterion.

| ID | SRS trace | Scenario and expected result | Status |
| --- | --- | --- | --- |
| AT-01 | FR-AUTH-01–03,07; UC-01 | Register A and B; reject duplicate email including case variants, invalid email, short password and mismatched confirmation; no unintended account. | PARTIAL — registration reported PASS; detailed negative checks covered by regression, not individually logged. |
| AT-02 | FR-AUTH-04–07; UC-02,08 | Correct login succeeds; wrong credentials fail; anonymous access to protected pages is denied; logout clears session and protected URL requires login again. | PARTIAL — login/logout reported PASS; detailed negative/protected-route cases not individually logged. |
| AT-03 | FR-COURSE-01–02; UC-03 | Create, view, edit, reload and delete an eligible course; reject duplicate code within A, allow same code for B; preserve dependent records. | PARTIAL — CRUD reported PASS; detailed uniqueness/dependency checks covered by regression, not individually logged. |
| AT-04 | FR-LECT-01–03; UC-03 | Create lecture, reject invalid duration/title, edit and reload; delete eligible lecture; reject deletion of lecture with linked sessions. | PARTIAL — CRUD reported PASS; detailed negative and linked-record checks not individually logged. |
| AT-05 | FR-EXAM-01–03; UC-03 | Create and edit valid exam, reject invalid date, persist updates, delete eligible exam; new generation respects revised deadline. | PARTIAL — CRUD reported PASS; revised deadline behavior supported by scheduler regression. |
| AT-06 | FR-AV-01–03; UC-04 | Save recurring weekly and dated intervals; reload, log out/in and generate with saved hours; reject reversed times/invalid dates. Restart verification in AT-17. | PARTIAL — multiple slots and local restart passed; original Phase 1 failure not reproduced; individual dated-interval/invalid cases not separately logged. |
| AT-07 | FR-AV-04,06 | Create two non-overlapping slots for one weekday; edit/delete independently; reject overlaps; isolate by owner. | REPORTED PASS — multiple slots and overlap rejection; regression coverage in #69; individual edit/delete evidence not separately logged. |
| AT-08 | FR-AV-05–06 | Exclude a recurring date, override with specific hours, remove exception and restore recurrence; isolate by owner. | REPORTED PASS — both Unavailable and Override; removal/owner-specific steps not logged individually. |
| AT-09 | FR-SCH-01–04,06; UC-05 | Generate with two courses and distinct future exams; verify earlier deadline priority, no past/overlapping/out-of-slot sessions, no sessions on/after exam, correct unscheduled minutes; repeat generation without duplicate allocation. | REPORTED PASS — core schedule generation; detailed constraints covered by scheduler tests. |
| AT-10 | FR-SET-01–02 | Save 30-minute study sessions and 10-minute breaks; verify persistence, valid ranges (15–180 / 0–60), independent preferences and gaps in newly generated sessions. Rescheduling portion deferred to AT-11. | REPORTED PASS — custom session duration and breaks; range & ownership cases covered by tests. |
| AT-11 | FR-RES-01–03; FR-SET-02; UC-07 | Complete one session, change availability/deadlines, reschedule; preserve completed sessions, replace affected incomplete sessions, obey preferences/exceptions, no duplicates on repeat, rollback on failure and no cross-account changes. | REPORTED PASS — core rescheduling; preserved sessions, rollback and duplicate prevention covered by PRs #111/#112/#114 and final regression. |
| AT-12 | FR-SCH-05; FR-DASH-01–03; UC-06 | Check empty dashboard, then known session durations/counts; complete a session and verify completion and analytics update correctly. | REPORTED PASS — mark completed, dashboard and analytics; detailed numeric checks not individually logged. |
| AT-13 | FR-CAL-01–02 | Inspect weekly calendar, previous/next weeks, empty week, session times/status; verify owner and date filtering. | REPORTED PASS — weekly calendar; individual navigation and empty-state cases not logged. |
| AT-14 | FR-AV-06; FR-SCH-06; NFR-SEC-02 | Switch between A and B; courses, lectures, exams, availability, settings, sessions and analytics remain separate; use existing automated isolation tests for direct unauthorized requests. | REPORTED PASS — user data isolation; direct-request cases covered by regression. |

## 5. Non-functional and deployment acceptance

| ID | SRS trace | Check / expected result | Status |
| --- | --- | --- | --- |
| AT-15 | NFR-SEC-01–06; NFR-REL-01 | Verify password hashing, authorization, CSRF, cookie flags, session rotation, missing-secret rejection, debug disabled, HTTPS and request-size limit using appropriate isolated tests and browser inspection. | PARTIAL — security regression passed and production settings documented; comprehensive live cookie/header/request-limit inspection not independently recorded. |
| AT-16 | NFR-DATA-01–02 | Run SQLite integrity/migration regression and PostgreSQL tests on a disposable database; verify constraints and migration rollback. | PASS — full local regression with SQLite fixtures and all six PostgreSQL integration tests enabled, no skipped or failed tests. |
| AT-17 | NFR-DATA-03 | Save test records; coordinate an authorized restart/redeploy with Aliaa; confirm records persist and backend configuration is documented. Verify backup/restore only in a separate test environment. | PARTIAL — local restart and production reload persistence reported PASS; local backup and restore reported PASS; separate production redeployment retention not verified. |
| AT-18 | NFR-USE-01 | Desktop and mobile (~1280 px / 375 px) authentication, forms, navigation, calendar, validation and deletion confirmation remain usable. | PARTIAL — browser core workflows reported PASS; mobile viewport testing reported PASS; detailed per-page review not recorded. |
| AT-19 | NFR-PERF-01 | Agree representative workload and targets with team, measure dashboard and schedule generation; SRS proposed 2 s and 5 s respectively, not an agreed or measured result. | PARTIAL — dashboard 245 ms and schedule 309 ms for the observed workload; representative workload not benchmarked. |
| AT-20 | NFR-MAINT-01; NFR-CI-01; NFR-CD-01 | Verify final regression and CI/CD on release revision; inspect workflow gating. Any deliberate failing-test demonstration must be on a disposable non-main branch, with no production impact. | PASS — final regression and main workflow succeeded; workflow gating configured; deliberate failure demonstration not performed. |
| AT-21 | NFR-DEP-01 | Open https://smartstudyplanner.pythonanywhere.com over HTTPS; complete core flows with disposable accounts; confirm deployment revision with maintainer. | REPORTED PASS — HTTPS live smoke/login/course check and post-reload persistence; all core flows not repeated individually on production. |
| AT-22 | NFR-DOC-01 | Validate SRS, UML diagrams, Scrum records, milestones, README links and production guide against final implementation. | PARTIAL — user stories, diagrams and deployment guide merged; README and Scrum merged; final acceptance review and dated baseline consistency checks remain. |

## 6. Team delivery checklist

| Gate | Current evidence / required follow-up |
| --- | --- |
| At least two features per member | All ten candidate feature issues #44, #45, #48–#55 are closed, plus supporting #46/#47. Team assignments: Anas #44/#45/#47, Hamza #48/#49, Nour #50/#51, Merna #52/#53, Aliaa #54/#55. Verify against the instructor's exact counting rule. |
| Phase 1 availability defect | #43 closed; local restart and persistence confirmed by [PR #122](https://github.com/Anosss181/smart-study-planner/pull/122) and [availability report](availability-persistence.md). Original evaluation failure was not reproduced and root cause remains unconfirmed. |
| Individual contributions | Repository shows merged feature, documentation and test PRs by all five members. Detailed commit authorship, atomicity and peer-review audit remains a separate checklist. |
| GitHub Project backlog | 53 of 56 repository issues closed at the tested baseline; #65, #76 and #77 remained open. Confirm the Project board matches issue status before milestone closure. |
| Technical documentation | #11/#12, #59–61 and #75 closed and documents integrated. Review older SRS/milestones snapshots and structural diagrams against the final schema and features. |
| Agile documentation | [PR #125](https://github.com/Anosss181/smart-study-planner/pull/125) records the team-confirmed 22 December final sprint review/retrospective and subsequent testing evidence. Merged through PR #125. |
| Final README | [PR #106](https://github.com/Anosss181/smart-study-planner/pull/106) updated for integrated features, test evidence and verified URL; merged through PR #106. |
| Student Developer Pack | Confirm any course-required account evidence separately without publishing private account information. |
| Demo | Final team meeting confirmed transition to acceptance and discussion preparation; rehearsal and exact discussion date not recorded. |

## 7. Defects, risks and residual checks

- Implementation and integration issues #43, #50–#52, #69, #70 and #72 are closed. Availability/exceptions, rescheduling and persistence were exercised in the final local regression and reported manual checks.
- The original Phase 1 availability failure's root cause remains unconfirmed; no recurrence was reported in current tests.
- All six PostgreSQL integration tests were included in the final successful local run. CI uses Python 3.13 without a PostgreSQL service; local PostgreSQL testing used Python 3.15.0.
- The production reload check passed for the existing test course as reported by Aliaa and Anas. Separate production redeployment retention, detailed production security review and full multi-account live acceptance are not independently verified here.
- Mobile viewport testing, local backup and restore, and observed response times are recorded in Section 9. Representative performance benchmarking remains unperformed. The proposed performance thresholds must be confirmed before they are treated as mandatory.
- SRS, milestones, structural diagrams, README and Scrum records require final consistency/review; verify the project board, contributions and any instructor-specific requirements.
- No new failed case was reported during the final run. Record any discovered defect separately, with steps to reproduce, expected and observed behavior and a sanitized environment/revision reference.

## 8. Release-candidate decision

- Tested application revision: [`b33fba8`](https://github.com/Anosss181/smart-study-planner/commit/b33fba86cc0e8c3c12b0a91460c286404cd27cbc).
- Final local regression: **423 passed, 51 subtests passed, 0 skipped, 0 failures; 43.34 seconds.**
- Local manual checklist: **15/15 categories reported PASS** on 23 December 2026.
- Live smoke and production reload persistence: **reported PASS**.
- GitHub Actions: both test and deployment jobs succeeded for the tested revision.
- Team handoff: final review/retrospective on 22 December 2026, confirmed by Anas.
- Residual checks: see Sections 4–7; document further results or team/instructor-approved disposition before closing #77.

**Verdict: FUNCTIONAL RELEASE CANDIDATE PASSED; FINAL acceptance sign-off pending.** The successful tests and reported live checks are release evidence, not a blanket assertion that all 22 detailed procedures or all mandatory course requirements have been independently verified. Close #77 after reviewed documentation and any required outstanding verification or agreed disposition.

## 9. Supplemental Non-Functional Verification - 23 December 2026

| Verification | Result | Evidence |
| --- | --- | --- |
| Mobile responsiveness | PASS (reported) | Browser responsive viewport 261 x 608; dashboard and schedule screenshots supplied |
| Dashboard response | PASS for observed workload | HTTP 200, 245 ms |
| Schedule response | PASS for observed workload | HTTP 200, 309 ms; seven sessions generated |
| SQLite backup and restore | PASS (reported) | Isolated project-schema database with nine tables; record comparison, integrity and foreign-key checks |
| Final Scrum documentation | Merged | PR #125 |
| Final README | Merged | PR #106 |

Performance measurements represent the observed live test
account workload, not a representative large-workload or
concurrent-user benchmark.

Backup and restoration were tested locally against an isolated
database, not against production data.

The application passed the functional and operational smoke
checks performed. Final team review and disposition of any
remaining detailed acceptance criteria are required before
closing Issue #77.

## 10. Final CI/CD Verification

GitHub Actions workflow [#217](https://github.com/Anosss181/smart-study-planner/actions/runs/51218172830) initially encountered a PythonAnywhere reload timeout. The subsequent attempt completed successfully, including automated tests, file uploads and website reload. No application code change was required.
