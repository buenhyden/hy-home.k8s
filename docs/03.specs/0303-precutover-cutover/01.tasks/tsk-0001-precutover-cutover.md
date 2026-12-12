---
title: "Precutover Cutover Preparation Task"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0303-TSK-0001"
parent_ids: ["SPEC-0303-PLAN-0001"]
---

# Task: Precutover Cutover Preparation

## 문서 개요

### 목적과 독자

This Task records A12-PREPARE-CUTOVER for the [Plan](../plan.md) and
[Spec](../spec.md). The operator and the A13 reviewer read it before deciding
P17.

### 책임과 적용 범위

WORK-001 and WORK-002 serve AC-0001 and AC-0002. This Task owns the work
state, results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-12 the operator asked to continue the prompts in order ("이어서
계속 진행한다."); work starts at `main@da870365`.

### 본문과 규칙

#### Scope

##### Objective and Parent

The work units execute the [Plan work units](../plan.md#work-units) for the
two [Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance, and nothing here approves P17.

- **Allowed Paths**: the Spec in-scope paths and `scripts/workspace_memory.py`
  with its tests.
- **Forbidden Paths**: every real remote ref, ruleset and live database, the
  documents' paths and numbers, and other repositories.
- **Approval Required**: P17 itself, and each of its remote writes by name.
- **Static Validation**: memory tests and staged QA.
- **Live Validation**: a read-only `git ls-remote` and protection read.
- **Secret / Vault Handling**: none.
- **Rollback Plan**: revert the commit and delete the plan file.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | in-progress | none |
| WORK-002 | WORK-002 | platform | in-progress | none |

- `.workspace/governance-v6-cutover/plan.json` (untracked, owned by this
  request, `mutation_allowed` and `writer_fence_active` false) holds the 12
  managed refs read on 2026-12-12 with their expected old object IDs (`main`
  at `da870365`, the Dependabot branch, nine `main-*` and `v0.1.0`, all
  lightweight) and their dispositions: `main` takes the new root, the
  `main-*` tags are deleted and not recreated, `v0.1.0` is deleted and its
  recreation is the operator's P17 decision, and the Dependabot branch goes
  with PR 486 closed as superseded. It also holds the unmanaged refs and
  their owners, the generation rotation command sequence, every protection
  field with its value during the exception and on restore, the writers to
  freeze, the atomic leased transaction and its partial-state fallback, the
  own-commit references (126 distinct commit objects, written as 184
  distinct tokens cited 223 times in 36 files, with the counting rule), the external revisions kept as provenance, the Git bundle
  and database recovery points with a 7-day rollback window, the P17
  re-bind list and the clean-up.
- `workspace_memory.py rotate` moves the memory, session and analysis stores
  and then the identity to the next generation, only while the identity is
  fenced; it finishes a stopped rotation when run again, refuses a store with
  a leftover journal, and leaves the forecast store to be retired so the new
  generation starts it empty. A writer or late event at the old generation is
  refused afterwards.
- Not rehearsed by an agent: the leased atomic push itself and GitHub's
  rulesets, because force-push options are denied to agents; the plan gives
  the operator the push rehearsal against a local bare remote and a
  protection dry run on a scratch GitHub repository, both `NOT_RUN`.

##### Blockers and Decisions

None for this preparation; P17 needs its own approval.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | PASS | EVD-002, EVD-005 |
| WORK-002 | [AC-0002](../spec.md#criteria) | PASS | EVD-003, EVD-004, EVD-006, EVD-007 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-12 in this conversation to continue with A12-PREPARE-CUTOVER of package workspace-governance-precutover 6.1.0 in order","scope":["SPEC-0303","SPEC-0303-PLAN-0001","SPEC-0303-TSK-0001"],"reviewed_spec_sha256":"d4a68f7c0d2f4a22faa852c507ac46f9eafdc878011815bef9342a89f0bd865b","reviewed_plan_sha256":"28f1bbe18f63b870da0ef77a713c46950aba6f06b2f607c5598473250099f4c6","request_revision":"123e252bbb4d1e831a67cbb3fb6236ac05b2f4484098668a6af9ff837f1f581e","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current preparation scope only; no formal Spec or Plan approval, criterion acceptance or P17 approval follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | `git ls-remote origin` and the protection read of 2026-12-12 | Git and the GitHub REST API, read-only | building `plan.json` | 0 | PASS | Plan sha256 `d2646027c1ac44c932942cd1fa35408ea42bf9112fb5b54c702c9d09a329e1f9`; 12 managed refs, `mutation_allowed` false | true | none |
| EVD-003 | [AC-0002](../spec.md#criteria) | WORK-002 | automated | Bare and work clones of this repository in the session scratchpad | Git 2.x, `git update-ref --stdin` transactions | the rehearsal script | 0 | PASS | New root has no parent and the same tree; a stale expected ID refused the whole transaction with every ref unchanged; exact IDs moved `main` and deleted all 10 tags at once; QA refused the old base (`QA-BASE-UNRELATED`), took the all-zero base and resolved the new root after refetch | true | none |
| EVD-004 | [AC-0002](../spec.md#criteria) | WORK-002 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_workspace_memory` | 0 | PASS | 70 tests, including rotation only when fenced, every store and the identity moved, an old-generation writer refused, a mismatched store stopping the whole rotation, a stopped rotation finishing on rerun and a journal refused | true | none |
| EVD-005 | [AC-0001](../spec.md#criteria) | WORK-001 | review | The plan, the rehearsal and the protection record | separate code-reviewer agent | three review rounds | 0 | PASS | Round 1 found three blocking gaps (missing protection fields, an incomplete commit inventory, no rotation mechanism); round 2 closed the first and found the inventory and a missing rotation resume still open; both were fixed and a final check confirmed both closed (the reviewer counts the same 36 files, and a store at N+1 passes only for this workspace); the reviewer had a shell | true | none |
| EVD-006 | [AC-0002](../spec.md#criteria) | WORK-002 | review | The rotation change | separate code-reviewer agent | the same review rounds | 0 | PASS | Same review as EVD-005 for the rotation and rehearsal | true | none |
| EVD-007 | [AC-0002](../spec.md#criteria) | WORK-002 | review | The pushed commits of PR 524 | automated security review (security-guidance plugin) and `python -m unittest tests.test_workspace_memory` | commit security review | 0 | PASS | One finding: a backup kept across a rotation could not be refreshed by a later erase, so an erased body would survive in it. Rotation now refuses while a backup or pre-restore copy exists and names them, so they are retired first; 71 tests pass | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-005 | User answer of 2026-12-12 in this session accepting the SPEC-0303 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003, EVD-004, EVD-006, EVD-007 | User answer of 2026-12-12 in this session accepting the SPEC-0303 criteria on their recorded evidence | user | platform | none |

##### Remaining Conditions

These remain for P17, not for this preparation:

- the operator's push rehearsal and protection dry run, both `NOT_RUN`;
- the `v0.1.0` decision;
- the plan file and its recovery material, kept until P17's last use.

#### Handoff

##### Promotion Receipt

None: no durable contract was introduced.

##### Next Owner

The next input is A13-ACCEPT.

## 적용과 확인

### 적용 방법

A13 reviews this preparation; P17 runs it only under its own approval.

### 확인 기준

Evidence is the plan, the rehearsal, the tests and the reviews.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0303 Plan](../plan.md) |
| verifies | [SPEC-0303](../spec.md) |

### 외부 근거

The Spec lists the sources.
