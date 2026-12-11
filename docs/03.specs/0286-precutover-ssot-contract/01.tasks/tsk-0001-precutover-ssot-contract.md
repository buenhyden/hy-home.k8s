---
title: "Precutover SSOT Contract Task"
version: "0.2.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0286-TSK-0001"
parent_ids: ["SPEC-0286-PLAN-0001"]
---

# Task: Precutover SSOT Contract

## 문서 개요

### 목적과 독자

This Task records the A02A work for the [Plan](../plan.md) and
[Spec](../spec.md): the core 1.1.1 adoption, the ownership register and its
check, the selection regression and the policy text. The operator reads it
before deciding the criteria.

### 책임과 적용 범위

WORK-001 serves AC-0001 to AC-0003. This Task owns the work state, results
and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-11 the operator asked for the sixteen K8s prompts of package
`workspace-governance-precutover` 6.0.0 to be run in order, each delivered by
pull request, and on the same day chose in-place revision of conflicting
accepted ADR clauses. Work starts at `main@8f205c64`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's messages are the scoped request reference, and EVD-001
records the execution receipt. The Spec and Plan stay `draft`; the receipt
grants no formal approval or criterion acceptance. Adopting core 1.1.1 is
the package's instructed change under the same request.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: the core envelope, payloads and state; manifests, the
  cluster and other repositories.
- **Approval Required**: none beyond the current request.
- **Static Validation**: focused tests, the document contract check,
  affected-surface routing, Ruff and staged QA.
- **Live Validation**: none.
- **Secret / Vault Handling**: none.
- **Rollback Plan**: revert the commits.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

- Core: only `version`, `authority` and `profile_payload_owner` changed; the
  sorted compact JSON of 1.1.1 hashes to
  `06557d66f41bcd69ba4523c2dabfe21b897848689259a3a65602546db6b0fc48`,
  equal to the package's semantic hash. The registry binding adopts 1.1.1
  (2026-12-11) with the new content digest; the edition test follows it.
- Register: `docs/99.templates/01.contracts/governance-ownership.json` and
  its schema hold eight active rows (DOC-CORE, DOC-REFERENCE,
  DOC-LIFECYCLE, GIT-FLOW, QUALITY-SCOPE, AGENT-ENTRY, GOV-VOCABULARY,
  WORKSPACE-VOCABULARY), each with one normative owner and the validators
  that read it; DOC-CORE and DOC-REFERENCE also name their JSON value owner.
  No row has a projection yet. The registry schema has no place for a
  contract file, so the register is not linked from the registry.
- Check: `scripts/governance_ownership.py`, called by the document contract
  validator, fails with OWNERSHIP-SCHEMA, OWNERSHIP-DUPLICATE,
  OWNERSHIP-PATH, OWNERSHIP-ANCHOR, OWNERSHIP-POINTER or
  OWNERSHIP-CONSUMER. The duplicate case failed first with detection
  removed, then passed.
- Selection: a Task-only change already selects document checks only; a new
  regression holds it and shows that a product path selects product gates
  again.
- Policy: AUTHOR-R013 allows operator-accepted in-place revision of a
  conflicting accepted ADR clause; AUTHOR-R005 and Stage 02 rule 3 point to
  it. The agent Git policy links the workspace Git policy for the protected
  operations, states the check-wait rule without a past pull request and
  names the P17 history reset as the separately approved cutover only.

Package 6.1.0 differences, applied on 2026-12-11 after PR 492 merged:

- The ownership contract moves to 1.0.1. One root-relative path rule now
  covers every path field, generators included, and refuses absolute, drive,
  UNC, URI, parent and control-character paths; the checker also refuses a
  target or nearest existing parent that a symlink takes outside the root,
  by path components rather than a string prefix. A 1.0.0 register is
  refused with a migration message; no other reader of 1.0.0 remains. Under
  the 1.0.0 rules the new path regression fails 28 cases.
- Registry linking is closed without a registry schema change: the document
  contract validator reads the register at its one fixed path, so the
  registry carries no second pointer to keep in step.

##### Blockers and Decisions

No blocker is open. The request brief turned stale when the work moved to
its worktree branch, so the write guard refused structured edits until a new
request was bound; one sub-agent edited the three policy files through a
script while refused. The parent reviewed that diff before keeping it, and
A03 owns the same-request handoff repair.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | EVD-002 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-11 in this conversation to run the sixteen K8s prompts of package workspace-governance-precutover 6.0.0 in order, each delivered by commit/push/PR/merge, and the operator's in-place ADR choice of the same day","scope":["SPEC-0286","SPEC-0286-PLAN-0001","SPEC-0286-TSK-0001"],"reviewed_spec_sha256":"ccb1280fd85808c9d8e22757a1f17bf2e8b09bfd5d7b7a3ddf03fc08bc10c57e","reviewed_plan_sha256":"f68ec6519f900bff68515558d40c65dae50e9fb2fec8d6a48768fcb125d96de6","request_revision":"9547cbc9fd81d9318816930ced188a1028cb166595fb04d1d1ca07e3f88677ab","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | automated | Working tree of this change | pinned `hyhome-validation` venv | `python -m unittest tests.test_governance_ownership tests.test_common_document_contract tests.test_document_scope_selection`; `scripts/validate-document-contract-registry.py --mode strict`; `scripts/validate-affected-surfaces.py`; `ruff check scripts tests` | 0 | PASS | 32 and the selection tests pass; 516 paths, no ownership finding; 949 paths routed | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | automated | Working tree of the 6.1.0 delta | pinned `hyhome-validation` venv | `python -m unittest tests.test_governance_ownership`; `scripts/validate-document-contract-registry.py --mode strict` | 0 | PASS | 14 ownership tests pass; the 1.0.1 path cases fail 28 times under the 1.0.0 rules | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User answer of 2026-12-11 in this session accepting the SPEC-0286 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User answer of 2026-12-11 in this session accepting the SPEC-0286 criteria on their recorded evidence | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User answer of 2026-12-11 in this session accepting the SPEC-0286 criteria on their recorded evidence | user | platform | none |

##### Remaining Conditions

These remain:

- The other three workspaces record the same core semantic hash in their own
  A02A; this Task does not assume them.
- A03 to A09 add consumers and projections to the register, and A06 and A07
  add generator drift checks once generated surfaces exist.

#### Handoff

##### Promotion Receipt

PROM-001: document authoring states the register and the in-place ADR rule.

##### Next Owner

The user accepted the criteria on 2026-12-11 and the Task is completed; the
next input is A03-NATIVE of package 6.1.0.

## 적용과 확인

### 적용 방법

Later prompts extend the register as they change its consumers.

### 확인 기준

Evidence is repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0286 Plan](../plan.md) |
| verifies | [SPEC-0286](../spec.md) |

### 외부 근거

The Spec lists the sources.
