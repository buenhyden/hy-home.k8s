---
title: "Precutover Workspace Path Task"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0292-TSK-0001"
parent_ids: ["SPEC-0292-PLAN-0001"]
---

# Task: Precutover Workspace Path

## 문서 개요

### 목적과 독자

This Task records A04A part 2 for the [Plan](../plan.md) and
[Spec](../spec.md): the move of the temporary work area to `.workspace/`.
The operator reads it before deciding the criteria.

### 책임과 적용 범위

WORK-001 serves AC-0001 and AC-0002, WORK-002 serves AC-0003. This Task owns
the work state, results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-11 the operator asked to continue ("이어서 계속 진행한다.")
after SPEC-0291, which is A04A part 2. Work starts at `main@e41e28ce`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 and WORK-002 execute the [Plan work units](../plan.md#work-units)
for the three [Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message and decision Q12 of the package are the scoped
request reference, and EVD-001 records the execution receipt. The Spec and
Plan stay `draft`; the receipt grants no formal approval or criterion
acceptance.

- **Allowed Paths**: the Spec in-scope paths and, for WORK-002 only, the
  main checkout's `_workspace/` and `.workspace/`.
- **Forbidden Paths**: `.workspace-memory/`, `.worktrees/`, the cluster and
  other repositories.
- **Approval Required**: none beyond the current request.
- **Static Validation**: focused tests, Ruff, registry, links, boundary and
  staged QA.
- **Live Validation**: the move report (WORK-002).
- **Secret / Vault Handling**: none; moved files are compared by digest only.
- **Rollback Plan**: the Plan's rollback.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | completed | none |
| WORK-002 | WORK-002 | platform | in-progress | Move done and accepted; completion is recorded in the next commit |

- `.gitignore` ignores `/.workspace/` whole; the `_workspace` README
  exceptions are gone, and `.graphifyignore` names `.workspace/`.
- `scripts/validate-workspace-boundary.py` refuses any tracked entry under
  `.workspace/` or the old `_workspace/` (both index queries under literal
  pathspecs) and requires the committed `.gitignore`, read in an isolated
  repository, to ignore a top-level file, a README and a nested request file
  under `.workspace/`. Its tests were rewritten for this contract; the
  README cardinality, mode and unignored-README cases went with the READMEs.
- The `workspace-boundary` surface is removed: the validator now runs from
  `root-config` when `.gitignore` changes, and the router refuses any staged
  path under `.workspace/` as unmatched.
- The Workspace README profile and template profile, the `workspace-readme`
  form, its template file and the seven READMEs are removed from the
  registry, the profile schema, `scripts/document_contracts.py` and the
  tests, as pure deletions. The moved secret-baseline line of the registry
  was committed first, alone.
- REF-003 denies a durable reference to `.workspace/**`; the reference
  contract is 1.1.0 and its registry binding carries the new digest and
  the Q12 approval reference.
- A separate code-reviewer agent found no blocking defect (EVD-004). From
  its findings, a second request folder is probed, a real-Git test now
  proves that negated or partial root patterns fail, and the dead
  `.workspace` entry in the document target roots is gone.
- The quality policy (4.4.0) now owns the temporary-work rule: per-request
  folders, nothing tracked or force-added, no credentials or keys, delete
  only the own request, and `.workspace-memory/` and `.worktrees/` apart.

##### Blockers and Decisions

No blocker is open. WORK-002 waits for the merge.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | EVD-002, EVD-004 |
| WORK-002 | [AC-0003](../spec.md#criteria) | PASS | EVD-005 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-11 in this conversation to continue A04A-MEMORY-LAYOUT of package workspace-governance-precutover 6.1.0, with package decision Q12","scope":["SPEC-0292","SPEC-0292-PLAN-0001","SPEC-0292-TSK-0001"],"reviewed_spec_sha256":"3c5be17a4715feff8700a693e5fb1f55fbee1839bac0c4ba792e65b1e058e154","reviewed_plan_sha256":"7e582ea5d84e5c164182bc3a704c356e637a89c2d944e89aa761490027c85437","request_revision":"8d2ce9359152590e070c1c49a5a04593cdeb9896f712e3a80a0ad9a17a0d77f8","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_workspace_boundary tests.test_validate_affected_surfaces tests.test_reference_policy tests.test_common_form_tree tests.test_document_generator`; registry, links and boundary validators; `ruff check scripts tests` | 0 | PASS | 17, 32, 36 and 469 tests pass; the registry has 527 paths; the boundary reports nothing tracked and four probes ignored | true | none |
| EVD-003 | [AC-0003](../spec.md#criteria) | WORK-002 | observation | The main checkout's untracked `_workspace/` content after the merge | `mv` within one file system | file list and SHA-256 before and after | none | NOT_RUN | Runs once right after the merge | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | review | Uncommitted diff of this change | separate code-reviewer agent | one review round, then the fixes and the EVD-002 command | 0 | PASS | No blocking finding; a second request probe, a real-Git negation test and the dead target root fixed; the subfolder names stay policy, not a validated contract. The reviewer ran in the same session surface, so this is an ordinary review, not a verified read-only boundary | true | none |
| EVD-005 | [AC-0003](../spec.md#criteria) | WORK-002 | observation | The main checkout's untracked `_workspace/` content after the merge | `mv` within one file system | file list and SHA-256 before and after | 0 | PASS | Run at `main@48b62f68`, 2026-12-11 10:59 UTC, right after the merge: 1,550 files moved and 1,550 equal by SHA-256, none left behind; the five request packages kept their names under `.workspace/` and the handoff note went to `.workspace/legacy-workspace/repo-support/analysis/`; the empty `_workspace/` folders were removed, `git status` stayed clean and the boundary check passed on main | true | EVD-003 |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002 | User message of 2026-12-11 in this session accepting the SPEC-0292 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002 | User message of 2026-12-11 in this session accepting the SPEC-0292 criteria on their recorded evidence | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-005 | User message of 2026-12-11 in this session accepting the SPEC-0292 criteria on their recorded evidence | user | platform | none |

##### Remaining Conditions

These remain:

- A04A part 3 (the common logical core).
- Prompts that name `_workspace/...` must name `.workspace/...` from now on.

#### Handoff

##### Promotion Receipt

PRM-001: the [Quality Policy](../../../00.workspace/04.quality/quality.md)
owns the temporary-work rule.

##### Next Owner

The next input is A04A part 3 (the common logical core).

## 적용과 확인

### 적용 방법

Move the folders once after the merge and record the report here.

### 확인 기준

Evidence is repository-static until the move runs.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0292 Plan](../plan.md) |
| verifies | [SPEC-0292](../spec.md) |

### 외부 근거

The Spec lists the sources.
