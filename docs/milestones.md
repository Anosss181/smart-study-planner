# Smart Study Planner — Project Milestones and Sprint Goals

| Document information | Value |
|---|---|
| Project | Smart Study Planner |
| Document owner | Anas — Team Leader |
| Version | 1.1 (final progress update) |
| Progress snapshot | 2026-12-23; historical snapshots retained |
| Related issue | [#64](https://github.com/Anosss181/smart-study-planner/issues/64) |
| Requirements baseline | [Software Requirements Specification](SRS.md) |
| Project backlog | [GitHub Project Board](https://github.com/users/Anosss181/projects/2) |

## 1. Purpose and planning rules

This document records the project phases, verified milestones, completed deliverables, remaining work, dependencies, proposed sprint goals and release criteria. It is a living planning document, not a record of Scrum meetings. Actual meeting decisions and attendance belong in the Scrum records tracked by issue #65.

GitHub issue states and merged pull requests are the source of truth for repository progress. A merged implementation is distinguished from a closed issue and from final acceptance. Dates identified as proposed are planning targets, not confirmed team commitments or academic deadlines.

## 2. Official GitHub milestones

| Milestone | Created | GitHub due date | State at snapshot | Closure date |
|---|---|---|---|---|
| [Phase 1](https://github.com/Anosss181/smart-study-planner/milestone/1) | 2026-11-28 | 2026-12-02 | Closed | 2026-12-07 |
| [Phase 2 — Comprehensive Engineering, Agile & DevOps](https://github.com/Anosss181/smart-study-planner/milestone/2) | 2026-12-07 | Not set | Open | Pending |

The Phase 1 due date is the recorded GitHub target, not the milestone closure date. The reported academic discussion window is 19–31 December 2026; the team's specific discussion appointment has not been confirmed in this document. The proposed internal release target is 18 December 2026, ahead of the earliest day in that window. It must be reviewed with the team and adjusted if necessary. Do not represent it as an official deadline unless confirmed.

## 3. Phase 1 — Initial working application

### 3.1 Objectives

- Establish the repository, backlog, development workflow and initial README.
- Design the SQLite database and basic academic data management.
- Implement course, lecture, exam and study availability management.
- Generate study schedules from academic workload and available time.
- Provide a dashboard, progress tracking and an initial automated test workflow.

### 3.2 Completed deliverables

| Area | Owner | Issue evidence |
|---|---|---|
| Repository, project board, courses and README | Anas | #1–#4 |
| Database, lecture management, exam management and ERD | Hamza | #5–#8 |
| Study availability and time validation | Nour | #9, #10 |
| Scheduler, schedule page, tests and flowchart | Merna | #13–#16 |
| Dashboard, progress tracking, GitHub Actions and templates | Aliaa | #17–#20 |

All 18 numbered issues in the table are closed. Issues #11 and #12 (user stories and use case diagram) are assigned to Phase 2 and remain open at the snapshot. GitHub's milestone aggregate may include pull requests; the issue-only counts in this document deliberately exclude pull requests.

### 3.3 Evaluation feedback and carryover

During the Phase 1 evaluation, saving or displaying study availability did not work as expected. The observed failure is recorded in [#43](https://github.com/Anosss181/smart-study-planner/issues/43). Its original root cause has not been confirmed. PR #86 improved study-data validation, and PR #97 added user-scoped availability and regression coverage, but neither proves that the original evaluation failure is fully resolved. Nour must reproduce or investigate the failure, verify persistence after refresh and restart, verify scheduler integration and add targeted tests before closing #43.

Phase 2 also addresses the requested individual accounts and login/password functionality through #44–#47. User stories and use case documentation (#11, #12) are carried into Phase 2.

### 3.4 Availability follow-up

Local SQLite verification confirmed that multiple weekly slots survive reload
and a new application process. See [the Phase 1 follow-up](availability-persistence.md)
for the test procedure and remaining deployment checks. The original Phase 1
failure's root cause remains unconfirmed. Review the evidence before closing
[#43](https://github.com/Anosss181/smart-study-planner/issues/43).

User stories and use cases are recorded in [User Stories](user-stories.md) and
the [Use Case Diagram](use-case-diagram.md) for issues #11 and #12.

## 4. Phase 2 — Comprehensive engineering, agile and DevOps

### 4.1 Objectives and expected deliverables

1. Resolve remaining Phase 1 defects and complete at least two new features per member.
2. Introduce registration, login, logout, account-specific data and safe database migration.
3. Extend academic management, availability, scheduling, analytics and calendar functionality.
4. Maintain dedicated feature branches, focused atomic commits, peer-reviewed pull requests and an updated backlog.
5. Complete the SRS, UML and architecture diagrams, milestones and actual Scrum records.
6. Expand automated and integration tests; configure automated CI/CD with secure deployment credentials.
7. Deploy a working public HTTPS application, verify persistence and publish the final README with the live URL.
8. Perform final acceptance against the SRS and academic requirements; prepare a working demonstration and individual contribution evidence.

### 4.2 Feature and work ownership

| Owner | Planned feature delivery | Supporting deliverables |
|---|---|---|
| Anas | #44 Registration; #45 Authentication; #47 User data isolation | #56 SRS; #64 milestones; #65 Scrum records; #67 security tests; #74 deployment (shared); #76 README; #77 final acceptance |
| Hamza | #48 Lecture edit/delete; #49 Exam edit/delete; #46 multi-user database foundation | #57 ERD; #58 class diagram; #68 database and academic tests |
| Nour | #50 Multiple availability slots; #51 Date-specific exceptions | #43 availability bug; #69 availability tests; #11 user stories; #12 use case diagram |
| Merna | #52 Smart rescheduling; #53 Custom session duration and breaks | #59 sequence diagrams; #60 activity diagrams; #61 flowchart; #70 scheduler tests; #72 integration tests |
| Aliaa | #54 Advanced progress analytics; #55 Weekly calendar | #62 architecture; #63 deployment diagram; #66 responsive authentication UI; #71 dashboard tests; #73 CI/CD; #74 deployment (shared); #75 deployment documentation |

All issue identifiers refer to the [repository issue tracker](https://github.com/Anosss181/smart-study-planner/issues). Planned features are not counted as completed merely because they have been assigned.

### 4.3 Verified delivery checkpoints

| Date | Checkpoint | Evidence | Status |
|---|---|---|---|
| 2026-11-28 | Phase 1 milestone and repository work initiated | Milestone 1; #1–#20 | Historical |
| 2026-12-02 | Recorded Phase 1 target date | Milestone 1 | Historical |
| 2026-12-07 | Phase 1 milestone closed; Phase 2 milestone opened | Milestones 1 and 2 | Verified |
| 2026-12-07–08 | Phase 2 backlog created and assigned | #43–#77; #11–#12 carried over | Verified |
| 2026-12-10 | Analytics, calendar and architecture/deployment diagrams merged | PRs #79–#82 | Verified |
| 2026-12-11 | Responsive layout, validation, dashboard tests and deployment/CI documentation integrated (responsive work spans 10–11 Dec UTC) | PRs #83, #84, #86, #88–#90 | Verified |
| 2026-12-12 | ERD and logical class diagram merged | PRs #85, #91 | Verified |
| 2026-12-13 | Multi-user application integration merged into main | PRs #97 and #78; commit `d0f8daa` | Verified |
| 2026-12-13 | SRS reviewed, merged and #56 closed | PR #98; commit `5a9ff96` | Verified |

Dates in the checkpoint table use repository UTC dates. PR #97 preserved the registration, authentication, database, lecture and exam feature commits. PRs #92–#95 were closed after their implementation was integrated via #97, rather than merged separately. The reviewed integrated baseline reported 347 passed tests and 24 passed subtests; GitHub Actions also passed. This is baseline evidence, not a claim that final Phase 2 acceptance has been completed.

Evidence: [PR #97](https://github.com/Anosss181/smart-study-planner/pull/97), [PR #98](https://github.com/Anosss181/smart-study-planner/pull/98), [main CI run](https://github.com/Anosss181/smart-study-planner/actions/runs/49065567544), [merged SRS baseline](https://github.com/Anosss181/smart-study-planner/commit/5a9ff9628c775df9c023c2fec3bc4d9ec06441f3).

### 4.4 Progress snapshot — 13 December 2026

| Measure | Closed | Open | Total |
|---|---:|---:|---:|
| Phase 2 issues (excluding pull requests) | 11 | 26 | 37 |
| Anas's Phase 2 issues (including shared #74) | 5 | 5 | 10 |

Closed Phase 2 issues: #44, #45, #47, #54, #55, #56, #57, #58, #62, #63, #67.

The issue closure rate is 11/37 (29.7%); it is not a measure of engineering effort or release readiness. The remaining 26 include implemented work awaiting issue verification and closure, unfinished features, tests, documentation and release tasks. GitHub milestone aggregate counts may differ because the repository milestone also tracks pull requests.

| Remaining area | Status at snapshot | Next action |
|---|---|---|
| Database and academic management (#46, #48, #49) | Implementation merged via #97; issues remain open | Hamza verifies acceptance criteria and closes completed issues with references |
| Database tests (#68) | PR #96 open on an older base | Integrate current main, preserve new tests, resolve failures, obtain review |
| Availability (#43, #50, #51, #69) | Open; original defect not confirmed resolved | Investigate #43, implement multiple slots and exceptions, test ownership/persistence |
| Scheduler (#53, #52, #70, #72) | New features pending; PR #87 needs conflict resolution | Implement settings, integrate availability changes and rescheduling, run integration tests |
| UI and analytics verification (#66, #71) | Earlier UI and test changes merged; remaining acceptance open | Check authenticated responsive pages and user-scoped dashboard/calendar |
| Documentation (#11, #12, #59–#61, #64, #65) | Open | Complete required diagrams and actual records; reconcile diagrams with SRS and integrated code |
| DevOps (#73–#75) | CI and preliminary documents exist; CD and live deployment not verified | Select hosting, configure secure persistent storage, deploy and automate delivery |
| Final README and acceptance (#76, #77) | Open | Update with final features and verified URL; complete final acceptance evidence |

## 5. Proposed remaining sprint and release plan

The following are proposed planning timeboxes starting on 13 December, not retroactive Scrum records or confirmed deadlines. Owners should confirm capacity and dates, report blockers early and update the backlog when the plan changes. Integration and deployment preparation should proceed in parallel wherever dependencies permit.

| Sprint / checkpoint | Proposed dates | Goal | Main deliverables | Exit criteria |
|---|---|---|---|---|
| Sprint A — Feature completion | 13–15 Dec 2026 | Complete the remaining availability and scheduling foundations; prepare deployment | Nour: #43, #50, #51; Merna: #53, start #52 and update #87; Hamza: integrate #96; Aliaa: prepare #73–#74, review #66/#71; Anas: #64/#65 | Feature PRs available for review; ownership, validation and persistence tests pass; blockers identified |
| Sprint B — Integrated release candidate | 16–17 Dec 2026 | Integrate all features and close technical gaps | #52, #68–#72; #11/#12, #59–#61 and diagram reconciliation; automated delivery and staging configuration | Reviewed PRs merged into main; full regression green; complete requirement-to-test coverage reviewed; deployment candidate ready |
| Release checkpoint — Final acceptance | 18 Dec 2026 (proposed) | Verify live application and prepare demonstration | #73–#77; final SRS/diagrams and Scrum records updated; contribution evidence checked | Public HTTPS URL works, persistence verified, automated deployment succeeds, final acceptance evidence and README complete |
| Discussion and contingency window | 19–31 Dec 2026 (reported academic window) | Demonstrate the accepted application and address defects if required | Demonstration rehearsal, final presentation readiness, tracked fixes if needed | Actual discussion appointment confirmed; team ready; changes reviewed and tested |

If the proposed release date cannot be met, the team must record the blocker, agree a revised plan before the confirmed discussion date, and prioritize mandatory acceptance criteria. No deadline or sprint is marked complete without evidence.

## 6. Dependencies and integration order

- #46 → #44 → #45 → #47: implemented together in the reviewed multi-user baseline, PR #97.
- #43 → #50 → #51: verify availability persistence before extending its rules.
- #53 and the availability chain can progress in parallel; coordinate database migrations and scheduling interfaces with Hamza.
- #52 depends on #47, #48/#49, #50 and #51; it must honor #53 preferences and preserve completed sessions.
- #69/#70/#72 verify the new availability and scheduling behavior together. #68/#71 may progress independently using the updated main.
- #73/#74 can begin with environment and hosting preparation now. Production release requires the integrated tested application, secure credentials and persistent storage.
- #75/#76 depend on verified deployment details; #77 depends on all mandatory features, tests, documentation and the live release.

Use the current main branch as the shared development baseline. Preserve existing branch work when updating older PRs, especially #87 and #96. Every feature or independent fix must have its own branch, focused commits, peer review and passing CI before merge. Do not merge obsolete dependency branches a second time.

## 7. Definition of done and release gates

### Individual issue completion

- Acceptance criteria verified; implementation and tests or documentation are present in the repository.
- Related pull request reviewed, approved and merged; CI passes where applicable.
- Issue references and evidence recorded; project board updated to reflect the actual state.
- Unfinished requirements or discovered defects tracked separately instead of marked complete prematurely.

### Phase 2 completion

- All required features are implemented, integrated and tested; each of the five members has evidence of at least two completed features.
- Phase 1 availability defect is investigated and resolved with regression evidence.
- SRS, required UML diagrams, architecture, deployment documentation, milestones and actual Scrum records are consistent with the final system.
- Full regression and CI pass; automated deployment from main succeeds after successful tests.
- Public HTTPS application supports registration, login/logout, independent user data, academic management, availability, scheduling and progress tracking. Database data survives a restart or redeploy.
- Final README contains correct setup instructions, documentation links and a verified live URL; final acceptance results and demonstration are ready.

## 8. Progress maintenance

Anas maintains this document as team leader. At each actual sprint review or material change, update the dated snapshot, verified checkpoints, remaining dependencies, agreed dates and risks. Keep GitHub milestones and the project board consistent; if the team confirms an official Phase 2 due date, record the same date in GitHub and here. Link the corresponding issues, PRs and test runs. Record genuine meeting outcomes separately under `docs/scrum/` when #65 is implemented.

| Update | Date | Evidence / reason |
|---|---|---|
| Initial milestone document | 2026-12-13 | Repository snapshot after PR #98; remaining dates proposed for team review |

## 9. References

- [Phase 1 milestone](https://github.com/Anosss181/smart-study-planner/milestone/1)
- [Phase 2 milestone](https://github.com/Anosss181/smart-study-planner/milestone/2)
- [GitHub project backlog](https://github.com/users/Anosss181/projects/2)
- [Issue tracker](https://github.com/Anosss181/smart-study-planner/issues)
- [Pull requests](https://github.com/Anosss181/smart-study-planner/pulls)
- [GitHub Actions](https://github.com/Anosss181/smart-study-planner/actions)
- [Software Requirements Specification](SRS.md)
- [System architecture](system-architecture.md), [class diagram](class-diagram.md), [database ERD](database-erd.md)
- [CI/CD documentation](ci-cd-workflow.md), [deployment guide](DEPLOYMENT.md)


## 10. Final Phase 2 progress update - 23 December 2026

| Area | Current status |
|---|---|
| Team features | All ten planned feature issues closed |
| Availability persistence | Current behavior verified; original root cause unconfirmed |
| Automated regression | 423 passed; 51 subtests passed; no failures or skips |
| PostgreSQL integration | All six local tests passed |
| Manual categories | 15/15 reported PASS |
| CI/CD and deployment | Workflow #217 passed after retry |
| Final Scrum review | Recorded for 22 December; PR #125 merged |
| Final README | PR #106 merged |
| Final acceptance | PR #109; review and closure pending |

The team agreed on 22 December that the required implementation scope
was complete and moved to final acceptance and discussion preparation.

At the 23 December repository review, 53 of 56 repository issues were
closed. The remaining issues were #65, #76 and #77.

Historical planning dates and snapshots above remain historical records.
Final milestone closure requires reviewed acceptance evidence, an updated
Project board, confirmation of academic delivery requirements and team sign-off.

See [Final Acceptance](final-acceptance.md) and
[Final Scrum Review](scrum/2026-12-22-final-sprint-review.md).
