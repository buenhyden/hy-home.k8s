---
title: "K8s Accepted Feature Review"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0240"
---

# K8s Accepted Feature Review Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the P13-I01 change contract: decide from evidence whether the
accepted Kubernetes knowledge-input, GitOps and selective-deployment features
are reused as accepted or improved only where a gap is verified. The platform
owner and reviewers use it to judge each disposition and the one adaptation.

### 책임과 적용 범위

This Spec owns the P13-I01 behavior and acceptance criteria. The
[Plan](plan.md) owns the work order, risks and rollback, and the
[Task](01.tasks/tsk-0001-k8s-accepted-feature-review.md) owns the review table,
execution and evidence.

## 내용 계약

### 입력과 전제

The operator entered `prompts/kubernetes/P13-I01.md` from package
`llm-wiki-task-prompts-v6_1-2026-12-01` (`version: 6.1.0`) on 2026-12-01 at
`main@cbde9cd1`. The package confirms that the Wiki runs on server B
(Linux 192.168.0.13) under Docker and calls the existing Ollama on server A
(Windows 192.168.0.22). Kubernetes deployment of the Wiki is
`NOT_SELECTED`. This repository therefore stays a read-only knowledge input
and a readiness survey subject. The predecessor output
`P13-L01-retirement-disposition.json` has not been produced and is not read.

### 본문과 규칙

#### Overview

##### Goal

Each accepted feature (GitOps declarations, external Service/EndpointSlice
joins, NetworkPolicy, retired-route exclusion, Valkey ownership, API
currency, document and check selection, and selective deployment) receives
one disposition: `REUSE_ACCEPTED`, `NO_CHANGE` or `ADAPT`. Each disposition
cites its original acceptance and the current evidence. An `ADAPT` needs a
reproduced gap, an alternative, a new criterion, an owner, an exact write set
and a rollback. No accepted feature is reimplemented.

###### Owning Requirements

[REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md)
owns the external service interface.
[AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
and ADR-0049 stay the architecture owners. No new decision is needed.

##### Consumers

The `external-service-contracts` gate and its skill reference, and the
package's later P13 prompts that read this review.

#### Scope

##### In Scope

- The review of every accepted feature against its original acceptance.
- The one reproduced gap: a retired `postgres-ha`/`pg-router` Service or
  EndpointSlice passed every static gate.

##### Out of Scope

These are out of scope:

- any manifest, chart, Application or cluster change;
- a Kubernetes Wiki deployment, namespace or secret;
- a chart or k3s version upgrade without a consumer failure;
- the P13-T01, P13-T02, P13-L01 and P13-T03 prompts.

#### Behavior Contract

##### Inputs and Outputs

The `external-service-contracts` checker refuses any Service or EndpointSlice
under `gitops/platform/external-services` in either case:

- it uses a retired name: `postgres-ha`, `pg-router`,
  `postgres-write-external` or `postgres-read-external`;
- it uses a 15432/15433 backend port.

The checker's other joins are unchanged.

##### Failure Behavior

The checker prints `retired postgres-ha/pg-router route (ADR-0049)` and exits 1.
Restoring the route requires an ADR that supersedes ADR-0049 and removes the
guard with it.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Every accepted feature in scope has one disposition with its original acceptance, current evidence and reason. Features whose acceptance still holds stay `REUSE_ACCEPTED` or `NO_CHANGE` and are not reimplemented. |
| AC-0002 | No improvement is claimed without a reproduced gap or a same-baseline measurement. Version currency and performance have no such basis, so they remain unadopted with a reason. |
| AC-0003 | The reproduced retired-route gap is closed by a failing-then-passing regression in the existing checker, and the current tree still passes. The change keeps PG HA retired, Valkey ownership, desired-versus-observed separation and the main-only policy. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | Current GitOps, schema, policy and contract gates | Current checkout | Repository static | Once for this change | Task Results |
| CHK-REPRO | Retired-route gap before and after | Scratch copy with a synthetic `pg-router` file | Local scratch | Once for this change | Task Results |
| CHK-REGRESSION | Checker behavior | `tests/test_external_service_contracts.py` | Repository static | Checker change | Staged QA |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

ADR-0049 owns the retirement. The package references are dated inputs.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Static gates and source read |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Review of API versions and pins |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Reproduction and regression |

## 적용과 확인

### 적용 방법

Read the Task's review table for each feature's disposition, and use the
checker to keep the retired route out.

### 확인 기준

Static gates and the scratch reproduction are repository and local evidence.
No live cluster, sync or rollback is observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| designs | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) |

### 외부 근거

The [Kubernetes deprecation policy](https://kubernetes.io/docs/reference/deprecation-policy/)
(package source card RS-K8S-DEPRECATION, read 2026-11-11 and not re-read) is
the basis of the API currency review.
