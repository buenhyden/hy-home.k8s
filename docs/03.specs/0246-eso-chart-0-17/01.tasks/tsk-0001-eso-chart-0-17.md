---
title: "ESO Chart 0.17 Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0246-TSK-0001"
parent_ids: ["SPEC-0246-PLAN-0001"]
---

# Task: ESO Chart 0.17

## 문서 개요

### 목적과 독자

This Task records the ESO 0.17 upgrade, its review and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before any reconciliation.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0003. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator accepted SPEC-0245 and asked to move to ESO 0.17.
The request authorizes implementation, verification and commit, push, pull
request and merge. Work starts at `main@878a3612` on branch
`claude/eso-0-17-0`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the [Plan WORK-001](../plan.md#work-units) write scope.
- **Forbidden Paths**: forbidden are manifest fields, chart values, secret
  paths and keys, other repositories and the package directory.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery. A live pre-flight check, a backup or a sync each need the
  operator.
- **Static Validation**: the chart diff, the schema check, the gates and
  staged QA.
- **Live Validation**: none; no cluster is observable.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit to return to 0.16.2; see the Spec for
  a cluster that jumped from 0.14.4.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The changes:

- `platform-external-secrets-operator` pins chart 0.17.0.
- `gitops/README.md` and GDE-0013 name it.
- After the review, the Spec gained four live checks before reconciliation
  and two after it.

##### Blockers and Decisions

No blocker is open. 0.17.0 is the target because 0.17.1 exists only as a
release candidate in the chart index.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Consumers (EVD-002), chart and schema (EVD-003), gates (EVD-004), review (EVD-005) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-01 in this conversation accepting SPEC-0245 and asking to move to ESO 0.17, bounded implementation, verification and commit/push/PR/merge","scope":["SPEC-0246","SPEC-0246-PLAN-0001","SPEC-0246-TSK-0001"],"reviewed_spec_sha256":"b35c31633fb2d7cd5f0c9f8dca2f494453e1730806121e7da003823b594c4598","reviewed_plan_sha256":"62dfc851f9279acdc3794a3e10dbee38bda8c8448cf1bccc82c15c2801ea4d59","request_revision":"aa26b7510a0fe4f8f0afbe16edb7235bbc2a57a32ffccc063ead7777c04b46d1","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | review | Checkout `878a3612` plus this change | `git grep` | Search `external-secrets.io/v1beta1` and `0.16.2` in `gitops`, `examples`, `scripts`, `tests`, `policy`, `infrastructure`, `.github` and current docs | 0 | PASS | No `v1beta1` ESO consumer remains. `0.16.2` appeared only in the three changed places | true | none |
| EVD-003 | [AC-0002](../spec.md#criteria) | WORK-001 | automated | Charts 0.16.2 and 0.17.0 pulled on 2026-12-01; the 13 ESO documents | `helm pull`, `diff`, jsonschema Draft 7 | Compare the chart trees and the CRD versions, then validate each document against the 0.17.0 `v1` schema | 0 | PASS | Only `Chart.yaml`, README and the CRDs differ, so templates and values are identical. In 0.17.0, `v1` is served and stored, and `v1beta1` is defined but not served. The ExternalSecret `v1` schema is unchanged; ClusterSecretStore and SecretStore only add `onepasswordSDK`. 12 of 13 documents are valid, and the 13th is the known `examples/sample-app` placeholder | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | Working tree | Python 3.12.3; conftest 0.69.0; kustomize v5.8.1 | `validate-gitops-structure.sh`; `validate-k8s-manifests.sh`; `validate-policy-gates.sh`; `validate-vault-eso-contracts.py`; `assurance.py` | 0 | PASS | Every gate exited 0, and assurance reports no FAIL | true | none |
| EVD-005 | [AC-0003](../spec.md#criteria) | WORK-001 | review | The diff against `main`; charts 0.14.4, 0.16.2 and 0.17.0; the operator's requirement, without the author's conclusions | A separate `code-reviewer` agent in a fresh context; read-only by instruction only (advisory, not enforced) | Medium-risk focused review (QUAL-R015) | 0 | PASS | The verdict was approve with findings: 1 medium and 2 low. The medium one, extending the live pre-flight, was applied in the Spec. The low ones were the index row, added in this change, and confirmation of the schema claim. Both upgrade paths and the rollback to 0.16.2 were judged correct. Enforcement: `unobserved`; source write: `unobserved` | true | none |
| EVD-006 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Pull request #379, head `8a47e4ea` | GitHub Actions CI run 46570035226; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr (1 min 14 s), label, greeting and GitGuardian passed | true | none |

##### Resolution Links

No earlier failure is open.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-004, EVD-006 | User answer of 2026-12-01 in this session accepting the SPEC-0246 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003, EVD-006 | User answer of 2026-12-01 in this session accepting the SPEC-0246 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-005, EVD-006 | User answer of 2026-12-01 in this session accepting the SPEC-0246 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- The user accepted AC-0001 to AC-0003 on 2026-12-01, and the Task is completed. The user chose to stay on 0.17.0.
- Hosted checks passed on `8a47e4ea` (EVD-006).
- The live checks in the Spec, before and after reconciliation, stay with
  the operator.

#### Handoff

##### Promotion Receipt

The Plan promotes no durable contract.

##### Next Owner

The platform owner records the hosted results, and the operator decides the
criteria and runs the live checks when a cluster is available.

## 적용과 확인

### 적용 방법

Run the Spec's live checks around reconciliation.

### 확인 기준

All evidence is static or scratch-local, and the review is advisory. No live
cluster is observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0246 Plan](../plan.md) |
| verifies | [SPEC-0246](../spec.md) |

### 외부 근거

The Spec lists the chart sources.
