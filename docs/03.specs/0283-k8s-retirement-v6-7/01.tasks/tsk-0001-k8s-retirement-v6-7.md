---
title: "K8s Retirement Review v6.7 Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-03"
artifact_id: "SPEC-0283-TSK-0001"
parent_ids: ["SPEC-0283-PLAN-0001"]
---

# Task: K8s Retirement Review v6.7

## 문서 개요

### 목적과 독자

This Task records the P13-L01 dispositions of package `llm-wiki-v6_7` for the
[Plan](../plan.md) and [Spec](../spec.md).

### 책임과 적용 범위

WORK-001 serves AC-0001. This Task owns the work state, results and criterion
decision.

## 내용 계약

### 입력과 전제

On 2026-12-03 the operator entered prompt `prompts/hy-home.k8s/P13-L01.md` of
package `llm-wiki-v6_7`, authorizing bounded work, verification and commit,
push, pull request and merge. Work starts at `main@db67d2d1`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the
[Spec criterion](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records the
execution receipt. The Spec and Plan stay `draft`; the receipt grants no formal
approval or criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: secret values, other repositories, any retired route.
- **Approval Required**: none beyond the current request for Git delivery.
- **Static Validation**: the infrastructure contract script, platform
  assurance, the policy gates and staged QA.
- **Live Validation**: read-only `kubectl` against `k3d-hyhome`.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The dispositions are under Remaining Conditions, after the evidence rows.

##### Blockers and Decisions

No blocker is open.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria) | PASS | EVD-002, EVD-003 |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-03 in this conversation entering prompts/hy-home.k8s/P13-L01.md of package llm-wiki-v6_7; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0283","SPEC-0283-PLAN-0001","SPEC-0283-TSK-0001"],"reviewed_spec_sha256":"fff81aee9e02e5da5f2697c9785b003c7723a2995c226ab37553c3df90c87e4b","reviewed_plan_sha256":"4a2790c36dcfe56d52defb46c45deaf0b85841ddd6848b33df5ffd36331351f9","request_revision":"dda1dc1c66b98868e1c8466caf00e6d6d0234099b7267cbdf2167fddbdb2a7c5","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | The tree of pull request #480 | Validation venv Python 3.12.3; conftest 0.69.0; kustomize v5.8.1 | `validate-infrastructure-contracts.sh`, before and after; `validate-gitops-structure.sh`; `validate-k8s-manifests.sh`; `validate-policy-gates.sh`; `assurance.py`; `validate-service-endpoints.py`; a search of the pinned ESO, cert-manager and Kiali CRDs for deprecated fields in use | 0 | PASS | The new pod-security check failed before the fix and passes after it; 25 of 25 policy tests and 1233 of 1233 policy checks; no retired route, NodePort, AAD example or ESO `v1beta1`; the three Kiali fields were the only deprecated fields in use | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria) | WORK-001 | observation | `k3d-hyhome` after pull request #480 merged, 2026-12-03 | `kubectl`, read-only | Read the namespace labels, the Kiali settings and log, and every Application | 0 | PASS | Three namespaces enforce v1.36; Kiali runs with the current setting names, connected to Prometheus and logged no deprecation notice; every Application Synced and Healthy | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria) | WORK-001 | review | The Azure example row of this Task | The independent review recorded in SPEC-0270 | Compare the example with ADR-0046 | none | PASS | Correction: the REPLACE disposition gave the retired name `vault-external` a working Service. The object is deleted instead; it had no consumer, its bytes stay in Git, and a contract check refuses the name in `gitops` and `examples` | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User answer of 2026-12-03 in this session accepting SPEC-0283 AC-0001 | user | platform | none |

##### Remaining Conditions

The package's logical output `P13-L01-retirement-disposition.json` maps to this
table; no JSON file is created. `asset_version` and `current_source_digest` are
`db67d2d1`; `decision_owner` is platform; `exact_write_set` is pull
request #480; `rollback` is a revert; `preserved_history` is Git history and the cited
Tasks; `runtime_input_role` is none. `actual_search_scope` is `gitops`,
`examples`, `infrastructure`, `scripts`, `policy`, `.github`, `docs` outside
Stage 03, and the branch protection.

| Asset | Class | Consumers | Retention and replacement | Disposition |
| --- | --- | --- | --- | --- |
| Pod-security `enforce-version: v1.35` | Legacy after the 1.36.6 rebuild; ADR-0028 pins the cluster minor | Three namespaces | v1.36, which adds no check | UPDATE, with a contract check |
| Kiali `in_cluster_url` and `url` | Deprecated upstream | The Kiali Application, the contract script, POL-0003, RUN-0007 | `internal_url` and `external_url` | UPDATE |
| `Endpoints` in the Azure example | Deprecated upstream | None found; no Service of that name existed | Service with EndpointSlice; the old blob `797f6528` was read back from Git | REPLACE |
| ESO 0.17, cert-manager 1.17, Kiali 2.10, kube-state-metrics 2.19, Adminer 4.8 | Ended or superseded | None | SPEC-0282 | REUSE_ACCEPTED; not restored |
| Kubernetes 1.35 | Support ends 2027-02-28 | None after the rebuild | 1.36.6 | REPLACE, done in pull request #475 |
| `loki-external` | Retired by ADR-0069 | None; the contract script refuses it | OTLP receiver | NO_CHANGE |
| Every SPEC-0267 row (PostgreSQL route and ports, loopback endpoints, `independent-review`, NodePorts, ESO `v1beta1`, AAD example, Valkey, Wiki deployment) | As recorded there | Read again (EVD-002) | As recorded there | REUSE_ACCEPTED |
| Istio `v1beta1` resources | Legacy, not deprecated in 1.31.4 | Three adminer manifests | `v1`; the window closes when a pinned Istio deprecates `v1beta1` | Retain |
| Ingress class `nginx` | Name of a retired controller | Every Ingress; Traefik serves it (ADR-0050) | None needed | Retain |
| "ESO chart 0.17.0" check in RUN-0003 | Legacy procedure with observations | RUN-0003 readers | Its readiness check still applies | Retain |
| EKS and AKS 1.35 examples | Support dates not checked | Example readers | Unknown | Retain; unknown stays open |
| Version text in ADR-0006 and ADR-0037 | Out of date | Readers of the decisions | The executable source owns versions (REQ-0004-FR-0012); an accepted ADR is not edited in place | Retain until the user decides on an amendment |

The acceptance cases read as follows:

| Case | Reading |
| --- | --- |
| AC-P13-L01-01, AC-P13-L01-06 | Met: each row names its reason, owner, replacement and evidence. |
| AC-P13-L01-02, AC-P13-L01-07 | Met: nothing retired was restored and no failing test was removed. |
| AC-P13-L01-03, AC-P13-L01-04 | Met: no path was deleted because a text search found nothing. |
| AC-P13-L01-05 | Met: the replaced example's blob was read from Git. |
| R65-P13-L01-01 | Met: current declarations stay on the newer versions. |

These remain: the user approved an amendment ADR for the version text, and its
acceptance is a separate decision. P17 disposes of the
temporary documents and the 110 pending references. Backups and restore stay
with their runtime owners.

#### Handoff

##### Promotion Receipt

None; the contract script carries the pod-security check.

##### Next Owner

The user accepted AC-0001 and the Task is completed.
This Task runs no further package input.

## 적용과 확인

### 적용 방법

Read the disposition table before the next P13 input.

### 확인 기준

Static results and the live reading are recorded separately.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0283 Plan](../plan.md) |
| verifies | [SPEC-0283](../spec.md) |

### 외부 근거

The Spec lists the sources.
