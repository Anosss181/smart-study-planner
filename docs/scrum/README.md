# Smart Study Planner — Scrum and Sprint Records

| Field | Value |
|---|---|
| Phase | Phase 2 — Comprehensive Engineering, Agile & DevOps |
| Maintainer | Anas, team leader |
| Related issue | [#65](https://github.com/Anosss181/smart-study-planner/issues/65) |
| Progress baseline | 2026-12-14, main at [`b305cf9`](https://github.com/Anosss181/smart-study-planner/commit/b305cf94d267c1c2851374f5ffd94edc4bdbf689) |
| Planning references | [Milestones and sprint goals](../milestones.md), [SRS](../SRS.md) |

## Purpose and evidence policy

This directory records sprint progress, blockers, decisions and actual team meetings. GitHub activity logs are asynchronous progress evidence, not minutes of a meeting. A commit, issue assignment, or PR review alone does not establish meeting attendance, a verbal agreement, a sprint ceremony or its duration. Meeting records must be based on discussions that actually occurred. Mark unconfirmed statements as such; do not backdate or invent attendance or decisions.

## Record index

| Record | Type | Evidence status |
|---|---|---|
| [2026-12-07 to 2026-12-12](2026-12-07-to-12-progress.md) | Repository progress log | Verified GitHub history; not meeting minutes |
| [2026-12-13 to 2026-12-14](2026-12-13-to-14-progress.md) | Repository progress log | Verified GitHub history and reported local tests; not meeting minutes |
| [Meeting record template](meeting-template.md) | Reusable planning, check-in, review and retrospective template | Unfilled; not evidence of a meeting |
| [14 December academic acceptance review](2026-12-14-academic-acceptance-review.md) | Asynchronous technical review | Verified issue discussions and acceptance decisions |
| [15–16 December progress](2026-12-15-to-16-progress.md) | Repository progress log | Verified repository history; not meeting minutes |

The asynchronous technical acceptance review and the team-confirmed final sprint review and retrospective of 22 December are documented. Separate sprint planning records remain unconfirmed. Add each verified meeting as a separate dated file, e.g. `2026-12-14-sprint-planning.md` if that meeting really occurred on that date. If discussion takes place asynchronously, label it as such and record only confirmed contributors and their responses. Record the actual time/date or date range, participants, decisions, action owners and evidence. Do not infer attendance from GitHub usernames.

## Team and backlog ownership

| Member | GitHub | Primary work |
|---|---|---|
| Anas | Anosss181 | Accounts, access control, documentation, coordination, shared deployment, final acceptance |
| Hamza | Hamzahmad6 | Database, lectures, exams, migration and academic tests |
| Nour | nournasr20 | Availability defect, multiple slots, exceptions, availability tests, user stories and use case |
| Merna | MerIAmrR13 | Custom sessions, rescheduling, scheduling tests, integration and behavioral diagrams |
| Aliaa | aliaa619 | Analytics, calendar, UI, architecture, CI/CD and deployment |

The authoritative issue assignments are in the [Phase 2 milestone](https://github.com/Anosss181/smart-study-planner/milestone/2). Backlog assignments are not evidence of meeting participation or individual agreement to a particular date.

## Working agreement to confirm with the team

The existing Phase 2 requirements specify dedicated feature branches, focused atomic commits, peer review before merging, passing tests, and an updated backlog. Proposed coordination cadence: a short regular check-in, a sprint planning discussion when priorities change, a review of completed work and a retrospective before the next sprint. The team should confirm its actual cadence rather than treat this proposal as an agreed meeting schedule.

At each actual meeting, record:

- Progress since the previous check-in, current work and blockers for each responding member.
- Decisions actually made, unresolved questions, owners and agreed deadlines (if any).
- Links to supporting issues, PRs, CI runs and the current sprint goal.
- At a sprint review, what was demonstrated, accepted or deferred; at a retrospective, what went well, what needs improvement and actionable follow-up.

Maintain separate commits for each meeting summary. Update this index and backlog as records are added. Use a documentation branch and a reviewed PR; do not close #65 merely for creating empty templates. Maintain the records throughout Phase 2.

## References

- [Project board](https://github.com/users/Anosss181/projects/2)
- [Issues](https://github.com/Anosss181/smart-study-planner/issues)
- [Pull requests](https://github.com/Anosss181/smart-study-planner/pulls)
- [GitHub Actions](https://github.com/Anosss181/smart-study-planner/actions)

## Final Sprint Review and Retrospective (merged through PR #125)

- [22 December 2026](2026-12-22-final-sprint-review.md) - Team-confirmed final sprint review and retrospective, with subsequent acceptance testing evidence.
