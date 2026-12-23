# Smart Study Planner — User Stories

Issues [#11](https://github.com/Anosss181/smart-study-planner/issues/11) and
[#12](https://github.com/Anosss181/smart-study-planner/issues/12).
The [SRS](SRS.md) remains the requirements baseline. Priorities below are
proposed for team review. P1 means essential for the phase, P2 means important
enhancement. Phase 1 covers the initial planner; Phase 2 extends it.

## Phase 1

| ID | User story | Acceptance criteria | Priority | SRS |
|---|---|---|---|---|
| US1-01 | As a student, I want to manage courses so I can organize my subjects. | Create a named course with an optional code, reload it, edit it, and delete it when it has no dependent records. Reject a duplicate code. | P1 | FR-COURSE-01/02 |
| US1-02 | As a student, I want to record lectures so I can estimate my workload. | Save a title and positive duration under a course, then view the saved lecture. Reject invalid duration. | P1 | FR-LECT-01 |
| US1-03 | As a student, I want to record exam dates so I can plan before deadlines. | Save a course exam with a valid date and display it after reload. Reject an invalid date. | P1 | FR-EXAM-01 |
| US1-04 | As a student, I want to enter available study times so the planner can use them. | Save a valid weekly or dated interval, reload the page, and see the same values. Reject an end time at or before the start. | P1 | FR-AV-01/02 |
| US1-05 | As a student, I want a generated plan so I can allocate study time. | Generate sessions within available time before the relevant exam, prioritize earlier deadlines and report remaining minutes. | P1 | FR-SCH-01–04 |
| US1-06 | As a student, I want to mark a session complete so I can track progress. | Complete a scheduled session and reload the calendar and dashboard to see the updated status and totals. | P1 | FR-SCH-05, FR-DASH-01/02 |
| US1-07 | As a student, I want a dashboard and weekly calendar so I can review my plan. | Show course and exam counts, progress and sessions for the selected week. An empty account or week displays usable empty states. | P1 | FR-DASH-01–03, FR-CAL-01/02 |

## Phase 2

| ID | User story | Acceptance criteria | Priority | SRS |
|---|---|---|---|---|
| US2-01 | As a student, I want an account so I can return to my planner. | Register with valid details, reject invalid or duplicate details, log in, and log out. Display understandable errors. | P1 | FR-AUTH-01–07 |
| US2-02 | As a student, I want my own planner data so my records remain independent. | Each account displays its own academic data, availability and schedule. Changes in one account leave the other unchanged. | P1 | FR-AV-06, FR-SCH-06 |
| US2-03 | As a student, I want to maintain lectures and exams as plans change. | Edit and reload a lecture or exam, reject invalid values and confirm deletion of eligible records. Preserve linked records. | P1 | FR-LECT-02/03, FR-EXAM-02/03 |
| US2-04 | As a student, I want multiple weekly slots so I can study around other commitments. | Add, edit and remove individual slots on one day. Allow adjacent slots, reject overlaps, and retain changes after reload and restart. | P1 | FR-AV-03/04 |
| US2-05 | As a student, I want date exceptions so holidays and special days fit my plan. | Create, edit and delete an unavailable or override date. Generate no sessions on excluded dates and use only override hours when specified. | P1 | FR-AV-05 |
| US2-06 | As a student, I want configurable session and break lengths so the plan suits me. | Save valid preferences, reload them, reject out-of-range values and generate sessions that respect the selected limits. | P1 | FR-SET-01/02 |
| US2-07 | As a student, I want to regenerate incomplete work after changes. | Preserve completed sessions, replace incomplete sessions using current inputs, report unscheduled work and avoid duplicates on repeat. | P1 | FR-RES-01–03 |
| US2-08 | As a student, I want detailed progress so I can see how much work remains. | Show scheduled, completed and remaining hours and course progress; completing a session updates the totals. | P2 | FR-DASH-01–03 |
| US2-09 | As a student, I want to navigate weeks so I can inspect future and past sessions. | Previous and next navigation selects the correct seven days and displays session status or an empty state. | P2 | FR-CAL-01/02 |

## Scope and evidence

Stories describe user outcomes. Operational requirements and release evidence
remain in the SRS and [milestones](milestones.md). Implementation status must
be checked against the SRS and test results during acceptance.
