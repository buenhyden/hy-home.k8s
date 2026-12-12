---
title: "Precutover Product Task"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-12"
artifact_id: "SPEC-0302-TSK-0001"
parent_ids: ["SPEC-0302-PLAN-0001"]
---

# Task: Precutover Product

## 문서 개요

### 목적과 독자

This Task records A11-PRODUCT for the [Plan](../plan.md) and [Spec](../spec.md).
The operator reads it before deciding the criteria.

### 책임과 적용 범위

WORK-001 and WORK-002 serve AC-0001 and AC-0002. This Task owns the work
state, results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-12 the operator asked to continue the prompts in order ("이어서
계속 진행한다. 완료하고, 순서에 따라 다음 프롬프트를 이어서 계속 진행한다."); work
starts at `main@9053e6a9`.

### 본문과 규칙

#### Scope

##### Objective and Parent

The work units execute the [Plan work units](../plan.md#work-units) for the
two [Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: this package and the Stage 03 README.
- **Forbidden Paths**: every product file, the cluster and other
  repositories.
- **Approval Required**: none beyond the operator's request.
- **Static Validation**: the repository inventory and staged QA.
- **Live Validation**: none; the accepted 2026-12-03 rebuild covers the
  current pins.
- **Secret / Vault Handling**: none.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | in-progress | none |
| WORK-002 | WORK-002 | platform | in-progress | none |

- No file under `gitops/` or `infrastructure/` changed after 2026-12-03, so
  the accepted rebuild of that day (Ready, Synced, secrets synced) still
  covers cert-manager v1.21.3, ESO 2.15.0, Istio 1.31.4 and Kiali 2.35.0; no
  render or cluster action was run, and none is claimed.
- Fourteen Argo CD Applications track `main`; every chart pins a version
  (for example `1.31.4`, `v1.21.3`, `2.15.0`), never a commit, so after P17
  Argo CD follows the new `main` with no pin to change. `.gitattributes` sets
  line endings only, so there is no LFS object, and there is no submodule.
- Commit references: 216 `commit:path` recovery proofs and 67 other commit
  SHAs in `REQ-0003`, and one local commit in ADR-0049, name objects of this
  repository that P17 removes; they go to A12, which owns removing past-object
  dependencies. ADR-0049's second SHA and the external-service reference's
  revision name `hy-home.docker` revisions; they stay dated provenance of what
  was checked, and rewriting them would falsify their source.
- External obligations: the Wiki stays not selected and nothing of it runs
  here; the server-B read-only collection contract stays; the earlier
  uninjected plaintext probe keeps its narrow accepted scope, and the injected
  probe and Rollout stay `NOT_RUN` without opening a new obligation. No
  required external obligation blocks P17, and no Blog or Docker obligation
  is made a precondition here.

##### Blockers and Decisions

None.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | PASS | EVD-002 |
| WORK-002 | [AC-0002](../spec.md#criteria) | PASS | EVD-003 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-12 in this conversation to continue with A11-PRODUCT of package workspace-governance-precutover 6.1.0 in order","scope":["SPEC-0302","SPEC-0302-PLAN-0001","SPEC-0302-TSK-0001"],"reviewed_spec_sha256":"4ec16fed73557b7876cbbd3c5409e88247e7db01085a2567f999bd6fa2d35b7b","reviewed_plan_sha256":"841ff4c1749bb3b49707d001e88a68af96c528b7a0b140a35b2884c20e70ce71","request_revision":"459e6f71755d1cd59c585db515838514559e383f47ae86ae2a277df9503649c4","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | The checkout at `9053e6a9` | Git and grep | `git log --since=2026-12-04 -- gitops/ infrastructure/`; the `targetRevision` and `revision` values; `.gitattributes`; `git submodule status`; a search for 40-hex commit references outside Stage 03 and the archive | 0 | PASS | 0 product commits since 2026-12-04; 14 Applications on `main` and version pins only; no LFS or submodule; 283 commit SHAs in `REQ-0003` (216 `commit:path`), one own commit in ADR-0049, two `hy-home.docker` revisions | true | none |
| EVD-003 | [AC-0002](../spec.md#criteria) | WORK-002 | review | REQ-0004, the runbooks and the earlier Tasks | author review | reading the current scope and the narrow earlier scopes | 0 | PASS | Wiki not selected, server-B read-only collection kept, injected probe and Rollout `NOT_RUN` with no new obligation; no required external obligation blocks P17 | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002 | User answer of 2026-12-12 in this session accepting the SPEC-0302 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003 | User answer of 2026-12-12 in this session accepting the SPEC-0302 criteria on their recorded evidence | user | platform | none |

##### Remaining Conditions

None remain beyond the operator's decisions; A12 removes the own-repository
commit references.

#### Handoff

##### Promotion Receipt

None: no durable contract was introduced.

##### Next Owner

The next input is A12-PREPARE-CUTOVER.

## 적용과 확인

### 적용 방법

A12 takes the own-repository commit references.

### 확인 기준

Evidence is the repository inventory.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0302 Plan](../plan.md) |
| verifies | [SPEC-0302](../spec.md) |

### 외부 근거

The Spec lists the sources.
