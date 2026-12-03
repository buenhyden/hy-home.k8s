---
title: "Supported Component Versions Task"
version: "0.1.0"
type: "sdlc/task"
owner: "platform"
updated: "2026-12-03"
artifact_id: "SPEC-0282-TSK-0001"
parent_ids: ["SPEC-0282-PLAN-0001"]
---

# Task: Supported Component Versions

## 문서 개요

### 목적과 독자

This Task records the upgrades and their evidence for the [Plan](../plan.md)
and [Spec](../spec.md). The operator and reviewers use it before each merge.

### 책임과 적용 범위

This Task owns the work state, results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-03 the user directed that the platform must not stay on versions
whose support has ended, and approved the steps below.

### 본문과 규칙

#### Scope

##### Objective and Parent

The items execute the [Plan work units](../plan.md#work-units) for the
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The user's messages are the scoped request reference, and EVD-001 records the
execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the [Plan](../plan.md#work-units) write scopes and
  `.secrets.baseline` for this Task's receipt digests.
- **Forbidden Paths**: secret values and other repositories.
- **Approval Required**: the user approved, on 2026-12-03 in this session,
  merging each step in order and reading the `k3d-hyhome` cluster after each
  one. Argo CD applies each merge. The agent merges; the approval covers
  SPEC-0282 only and has not been revoked.
- **Static Validation**: the infrastructure contract script, platform
  assurance, the policy gates and staged QA.
- **Live Validation**: read-only `kubectl` against `k3d-hyhome`.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the unit's commit; the Spec states the ESO limit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

| Item | Work Unit | Owner | Status | Blocker |
| --- | --- | --- | --- | --- |
| WORK-001 | WORK-001 | platform | completed | none |
| WORK-002 | WORK-002 | platform | completed | none |
| WORK-003 | WORK-003 | platform | completed | none |
| WORK-004 | WORK-004 | platform | completed | none |
| WORK-005 | WORK-005 | platform | completed | none |

The Results rows record each change and reading.

##### Blockers and Decisions

No blocker is open. The user chose ESO 1.3.2 and then 2.15.0.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | EVD-003 |
| WORK-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | EVD-004 |
| WORK-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | EVD-005 |
| WORK-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | EVD-006 |
| WORK-005 | [AC-0003](../spec.md#criteria) | PASS | EVD-007 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-03 in this conversation approving the ordered merges, the read-only cluster checks and the two ESO steps","scope":["SPEC-0282","SPEC-0282-PLAN-0001","SPEC-0282-TSK-0001"],"reviewed_spec_sha256":"06628fb48a57427bcc5507f4f7ae50521ec902987631e625cccbdcbb9363a3e4","reviewed_plan_sha256":"d2241efe8c2c1df2ba1a627a456bd8484efb04241b1a42c9e901f862b552971e","request_revision":"9f4fc0eb5c358df29ba70552f6dd0840c328be0aaf730d5b2428fc9bc98001ff","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0002](../spec.md#criteria) | WORK-001 | observation | `k3d-hyhome` before any change, 2026-12-03 | `kubectl`, read-only | Read nodes, Applications, ExternalSecrets, Certificates, pods and images | 0 | PASS | 22 Applications Synced and Healthy; 8 ExternalSecrets and 5 Certificates Ready; every pod running | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | Pull request #464 merged; `k3d-hyhome`, 2026-12-03 | `kubectl --context k3d-hyhome`, read-only | Read Applications, ExternalSecrets, Certificates, pods and images | 0 | PASS | kube-state-metrics 2.20.0 and Kiali 2.35.0 run; 22 Applications Synced and Healthy; every ExternalSecret and Certificate Ready. The operator replaced the Kiali Ingress once during the upgrade, and Argo CD restored it. Kiali's connections to Prometheus and Grafana were not read | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-002 | observation | Pull requests #465 to #468 merged in order | `kubectl --context k3d-hyhome`, read-only | The same reading after each step | 0 | PASS | cert-manager 1.18.6, 1.19.6, 1.20.5 and 1.21.3 each ran with the ClusterIssuer and 5 Certificates Ready | true | none |
| EVD-005 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-003 | observation | Pull requests #469 and #470 merged in order | `kubectl --context k3d-hyhome`, read-only | The same reading after each step, with ExternalSecret refresh times | 0 | PASS | ESO 1.3.2 and 2.15.0 each ran with 8 ExternalSecrets and `vault-backend` Ready. Secrets refreshed from OpenBao under 1.3.2 at 07:01Z and under 2.15.0 at 07:16Z | true | none |
| EVD-006 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-004 | observation | Pull request #471 merged; a local run of the image with the planned settings | `kubectl --context k3d-hyhome`, read-only; Docker | The same reading, and the Rollout and its analysis | 0 | PASS | Adminer 6.3.1 is the stable version; the canary analysis succeeded and the Application is Healthy | true | none |
| EVD-007 | [AC-0003](../spec.md#criteria) | WORK-005 | review | REQ-0004 4.2.0 | none | Read the added requirement | none | PASS | REQ-0004-NFR-0004 requires supported versions | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-003, EVD-004, EVD-005, EVD-006 | User answer of 2026-12-03 in this session accepting SPEC-0282 AC-0001 to AC-0003 | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003, EVD-004, EVD-005, EVD-006 | User answer of 2026-12-03 in this session accepting SPEC-0282 AC-0001 to AC-0003 | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-007 | User answer of 2026-12-03 in this session accepting SPEC-0282 AC-0001 to AC-0003 | user | platform | none |

##### Remaining Conditions

These remain:

- Kiali's connections to Prometheus and Grafana need a look at its UI.
- Kubernetes 1.35 support ends on 2027-02-28; that upgrade is separate work.

#### Handoff

##### Promotion Receipt

Supported versions rule: REQ-0004-NFR-0004 in REQ-0004 4.2.0.

##### Next Owner

The user accepted the criteria on 2026-12-03, and the Task is completed.

## 적용과 확인

### 적용 방법

Follow the items in order.

### 확인 기준

Static results and live readings are recorded separately.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0282 Plan](../plan.md) |
| verifies | [SPEC-0282](../spec.md) |

### 외부 근거

The Spec lists the sources.
