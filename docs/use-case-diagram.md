# Smart Study Planner — Use Case Diagram

Issues [#12](https://github.com/Anosss181/smart-study-planner/issues/12) and
[#11](https://github.com/Anosss181/smart-study-planner/issues/11).
The [PlantUML source](use-case-diagram.puml) defines the UML use cases.
The diagram below provides a GitHub-rendered view of the same associations.

```mermaid
flowchart LR
  V["Visitor"]
  S["Student"]
  subgraph System["Smart Study Planner"]
    R(["Register account"])
    L(["Log in"])
    O(["Log out"])
    C(["Manage courses"])
    T(["Manage lectures"])
    E(["Manage exams"])
    A(["Manage weekly and dated availability"])
    X(["Manage date exceptions"])
    P(["Set session and break durations"])
    G(["Generate study schedule"])
    U(["Regenerate incomplete sessions"])
    W(["View weekly calendar"])
    F(["Complete study session"])
    D(["View dashboard and progress"])
  end
  V --- R
  V --- L
  S --- O
  S --- C
  S --- T
  S --- E
  S --- A
  S --- X
  S --- P
  S --- G
  S --- U
  S --- W
  S --- F
  S --- D
```

## Traceability

| Use case | Stories | SRS |
|---|---|---|
| Register, log in, log out | US2-01 | FR-AUTH-01–07 |
| Manage courses | US1-01 | FR-COURSE-01/02 |
| Manage lectures | US1-02, US2-03 | FR-LECT-01–03 |
| Manage exams | US1-03, US2-03 | FR-EXAM-01–03 |
| Manage availability | US1-04, US2-04 | FR-AV-01–04, FR-AV-06 |
| Manage date exceptions | US2-05 | FR-AV-05/06 |
| Set durations | US2-06 | FR-SET-01/02 |
| Generate, regenerate | US1-05, US2-07 | FR-SCH-01–04, FR-SCH-06, FR-RES-01–03 |
| View calendar, complete session | US1-06/07, US2-09 | FR-CAL-01/02, FR-SCH-05 |
| View dashboard and progress | US1-06/07, US2-08 | FR-DASH-01–03 |
| Account-specific data | US2-02 | FR-AV-06, FR-SCH-06, FR-RES-03 |

See [User Stories](user-stories.md) for acceptance criteria and proposed
priorities. See [SRS](SRS.md) for detailed requirements and constraints.
