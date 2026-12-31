---
title: "Design in the Spec Package and Shared Form Standards Plan"
version: "1.0.0"
type: "sdlc/plan"
status: "approved"
owner: "platform"
updated: "2026-12-31"
artifact_id: "SPEC-0007-PLAN-0001"
parent_ids: ["SPEC-0007"]
---

# Design in the Spec Package and Shared Form Standards Plan

## 문서 개요

### 목적과 독자

This Plan gives the implementer and the reviewer the order, checks, risks and rollback of
[SPEC-0007](spec.md).

### 책임과 적용 범위

This Plan owns order, verification placement and promotion. The contract stays in
[SPEC-0007](spec.md), and state and evidence stay in [SPEC-0007-TSK-0001](01.tasks/tsk-0001-design-in-spec-package-and-form-standards.md).

## 내용 계약

### 입력과 전제

The base is `main` `7edcf7fd2`. The operator asked for a draft of the Spec and the Plan on
`2026-12-31`. Nothing else is approved by that request.
On the same day the operator approved the Spec and this Plan.

### 본문과 규칙

#### Overview

##### Outcome

One pull request for each of `WORK-001` to `WORK-007`, each of which leaves `main`
consistent. `WORK-004` uses two, edges first, if the synthetic history shows that the check
reads the edges of the base. The exit of the finished package follows as its disposition in
a pull request of its own and is not part of a work unit.

##### Constraints

[WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) and
[WS-ADR-0019](../../00.workspace/02.architecture/02.decisions/0019-package-exit-and-current-namespace-identity.md) apply.
`WS-AD-0002` changes with the work, because it describes the stages.

###### Global Constraints

- The [Spec scope](spec.md#scope) applies to every work unit.
- Readers change before what they read: checks and routes first, then documents, then the
  deletion.
- Heavy runs use low priority and wait while the host shows I/O stalls, because
  [inc-2026-0002](../../05.operations/04.incidents/2026/inc-0002-k3s-kine-sqlite-crash-loop/incident.md)
  is still being observed.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A test or script that no route selects still reads the removed stage | Search by path, profile, form and prefix; run all 14 suites, not only the selected ones | platform |
| A rule loses its meaning when several owners become one | The reviewer gets the deleted text and names where each rule went | platform |
| The staged lifecycle check compares with a base that still has the old profiles and domains | Add states and edges before the documents move, remove old states in a later pull request, and prove both steps on a synthetic history first | platform |
| A diagram with 19 nodes becomes unreadable or loses content at nine nodes | Split it, or remove what a table already says, and record the choice | platform |

###### Escalation

Stop when an open question of the Spec is unanswered, when a rule outside the list of the
Spec would have to change, or when a check would have to be weakened. The operator decides.

#### Dependencies

##### Prerequisites

- The operator approved the Spec and then this Plan on `2026-12-31`. The operator accepts the workspace decision within `WORK-001`, before its merge and
  before `WORK-002` starts.
- The locked validation environment
  ([WS-ENV-0001](../../00.workspace/05.environment/0001-local-validation-environment.md)).

##### Shared Resources

`docs/99.templates/registry.json`, `scripts/validation/registry.json`,
`scripts/validation/repository/quality.py` and the process policies serve several work
units. The units that write them run one after another, each from the newest `main`.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0012](spec.md#criteria) | Count the consumers again, record the accepted decision and name it in `WS-AD-0002` | None | [Task](01.tasks/tsk-0001-design-in-spec-package-and-form-standards.md) | CHK-STATIC, CHK-SUITES, CHK-REVIEW, CHK-CI |
| WORK-002 | [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria), [AC-0004](spec.md#criteria), [AC-0011](spec.md#criteria) | Add the design profile, form, question and checks, state what each document carries, and route every new design to the package | WORK-001 | [Task](01.tasks/tsk-0001-design-in-spec-package-and-form-standards.md) | CHK-STATIC, CHK-SUITES, CHK-REVIEW, CHK-CI |
| WORK-003 | [AC-0001](spec.md#criteria), [AC-0009](spec.md#criteria) | Move the remaining readers, delete the stage with its forms and profiles, and split the index of the descriptions | WORK-002 | [Task](01.tasks/tsk-0001-design-in-spec-package-and-form-standards.md) | CHK-STATIC, CHK-SUITES, CHK-REVIEW, CHK-CI |
| WORK-004 | [AC-0013](spec.md#criteria) | Add the new states and edges, change the lifecycle rules, and move the documents | WORK-003 | [Task](01.tasks/tsk-0001-design-in-spec-package-and-form-standards.md) | CHK-STATIC, CHK-SUITES, CHK-REVIEW, CHK-CI |
| WORK-005 | [AC-0005](spec.md#criteria), [AC-0006](spec.md#criteria), [AC-0007](spec.md#criteria) | Remove the unused states, state language, writing form and form shape once, and align the prompts | WORK-004 | [Task](01.tasks/tsk-0001-design-in-spec-package-and-form-standards.md) | CHK-STATIC, CHK-SUITES, CHK-REVIEW, CHK-CI |
| WORK-006 | [AC-0008](spec.md#criteria) | Redraw or remove the seven fenced diagrams and refuse new ones | WORK-005 | [Task](01.tasks/tsk-0001-design-in-spec-package-and-form-standards.md) | CHK-STATIC, CHK-SUITES, CHK-REVIEW, CHK-CI |
| WORK-007 | [AC-0010](spec.md#criteria) | Run every suite, collect the acceptance and freeze the exit decision | WORK-006 | [Task](01.tasks/tsk-0001-design-in-spec-package-and-form-standards.md) | CHK-STATIC, CHK-SUITES, CHK-REVIEW, CHK-CI |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Count the consumers again, record the accepted decision and name it in `WS-AD-0002` | none | platform | `docs/00.workspace/02.architecture/`, `docs/03.specs/` | AC-0012 | CHK-STATIC, CHK-SUITES, CHK-REVIEW, CHK-CI |
| WORK-002 | Add the design profile, form, question and checks, state what each document carries, and route every new design to the package | WORK-001 | platform | `docs/99.templates/`, `docs/00.workspace/`, `docs/02.architecture/`, `docs/03.specs/`, `docs/README.md`, `docs/AGENTS.md`, `.agents/`, `.claude/`, `.codex/`, `scripts/`, `tests/` | AC-0002, AC-0003, AC-0004, AC-0011 | CHK-STATIC, CHK-SUITES, CHK-REVIEW, CHK-CI |
| WORK-003 | Move the remaining readers, delete the stage with its forms and profiles, and split the index of the descriptions | WORK-002 | platform | `docs/`, `.agents/`, `.claude/`, `.codex/`, `scripts/`, `tests/`, `.github/`, `README.md`, `AGENTS.md`, `gitops/README.md`, `infrastructure/README.md` | AC-0001, AC-0009 | CHK-STATIC, CHK-SUITES, CHK-REVIEW, CHK-CI |
| WORK-004 | Add the new states and edges, change the lifecycle rules, and move the documents | WORK-003 | platform | the README and `AGENTS.md` files under `docs/`, `docs/98.archive/README.md`, `docs/99.templates/`, `docs/00.workspace/`, `docs/03.specs/`, `.agents/`, `.claude/`, `.codex/`, `scripts/`, `tests/` | AC-0013 | CHK-STATIC, CHK-SUITES, CHK-REVIEW, CHK-CI |
| WORK-005 | Remove the unused states, state language, writing form and form shape once, and align the prompts | WORK-004 | platform | the README and `AGENTS.md` files under `docs/`, `docs/98.archive/README.md`, `docs/99.templates/`, `docs/00.workspace/`, `docs/03.specs/`, `docs/README.md`, `.agents/`, `.claude/`, `.codex/`, `scripts/`, `tests/` | AC-0005, AC-0006, AC-0007 | CHK-STATIC, CHK-SUITES, CHK-REVIEW, CHK-CI |
| WORK-006 | Redraw or remove the seven fenced diagrams and refuse new ones | WORK-005 | platform | `docs/00.workspace/`, `docs/03.specs/`, `scripts/validation/repository/quality.py`, `tests/` | AC-0008 | CHK-STATIC, CHK-SUITES, CHK-REVIEW, CHK-CI |
| WORK-007 | Run every suite, collect the acceptance and freeze the exit decision | WORK-006 | platform | `docs/03.specs/` | AC-0010 | CHK-STATIC, CHK-SUITES, CHK-REVIEW, CHK-CI |

###### Change and Rollback

Each pull request is reverted by its merge commit, the newest first. The deletion in
`WORK-003` follows the recovery rule of the
[lifecycle policy](../../00.workspace/03.process/0003-document-lifecycle.md#requirements), so each source can also be
restored alone. After `WORK-004` a rollback is a forward change: a moved document keeps its
state and version, and only a new approved edge returns a status.

##### Dependency Edges

Each unit starts from `main` after the one before it, because they write the same files.
`WORK-002` creates the new place and closes the old one for new designs, so `main` never
offers two; `WORK-003` then removes the old one. `WORK-005` follows `WORK-004`, because a
state leaves only after its documents moved.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | Forms, identities, lifecycles, links and routes agree | Working tree and exact index | Local static checks only | Before each commit | Command, exit code and gate count |
| CHK-SUITES | No unselected regression is broken | Working tree | Local static checks only | Before each pull request leaves draft | Result of all 14 suites |
| CHK-REVIEW | Meaning is kept, and policy, form and check say the same | Diff with the deleted sources | A reviewer who did not write it, in the write-denied environment | Before each merge | Findings and verdict |
| CHK-CI | The hosted checks pass at the merged head | Pull request head | Hosted runner | Before each merge | Pull request, SHA and check result |

##### Evidence Plan

A changed check shows its failing case first. Local results are recorded for the commit
that they ran on, hosted results for the pull request head. The Task records the hosted result of the commit
before the recording commit; the result at the merged head stays in the pull request. Each
merge is asked separately.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| DESIGN-PLACE | [SDLC](../../00.workspace/03.process/0001-sdlc.md) | When a design is needed, where it stands and who approves it is stated once | Requirements section, after `WORK-003` |
| DESIGN-TRANSFER | [Document lifecycle](../../00.workspace/03.process/0003-document-lifecycle.md) | The transfer table names the design as its source, and one table names each kind, its Registry domain and the meaning of its states, without edges | Transfer section, after `WORK-003`, and rules, after `WORK-005` |
| WRITING-FORM | [Document authoring](../../00.workspace/03.process/0002-document-authoring.md) | What each document carries, language, writing form, form shape and the diagram rule are rules of this policy | Requirements section, after `WORK-002`, `WORK-005` and `WORK-006` |
| DESIGN-DECISION | [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) | The description names one new workspace decision that holds `DEC-0001` to `DEC-0005` and the exception to `LIFECYCLE-PACKAGE-EXIT` | Decision links of the description, after `WORK-001` |

##### Consumer Updates

Stage READMEs, folder instructions, the `architect` role and the Skills
`docs-stage-routing`, `docs-stage-conformance` and `requirements-to-design` follow in the
pull request that changes their subject.

## 적용과 확인

### 적용 방법

Start with `WORK-001` when the prerequisites hold. The Task records the version level and the
reason of each changed contract.

### 확인 기준

The Plan is done when every criterion has PASS evidence in the Task and the operator's
acceptance.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0007](spec.md) |

### 외부 근거

No external source was adopted.
