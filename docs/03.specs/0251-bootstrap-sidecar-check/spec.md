---
title: "Bootstrap Sidecar Check"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0251"
---

# Bootstrap Sidecar Check Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for a final bootstrap step that
restarts injected Deployments which started before istiod. The platform
owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-bootstrap-sidecar-check.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

After the 2026-12-01 rebuild the Traefik pod started at 16:26:41 KST and
istiod became ready at 16:32:38 KST. Both Applications are sync wave 2, and
Argo CD here does not assess Application health, so a later wave does not
wait for an earlier one. Traefik ran without `istio-proxy`, the `apps`
namespace enforces STRICT mTLS, and every request through Traefik to
adminer returned 502. The operator chose a bootstrap step over re-waving
every Application, because health gating would deadlock on the wave-0
Applications that need the ESO CRDs from wave 1. Work starts at
`main@853c313f`.

### 본문과 규칙

#### Overview

##### Goal

`infrastructure/bootstrap-local.sh` gains step `[10.5/11]`. It waits for
istiod and the `istio-sidecar-injector` webhook, then, in each namespace
labelled `istio-injection=enabled`, restarts once every Deployment whose
ReplicaSet pods lack `istio-proxy` and do not opt out. Another owner, such
as an Argo Rollout, is only reported. A failure warns and does not fail the
bootstrap. The infrastructure contract check requires the step, and
RUN-0001 documents it with a troubleshooting row.

###### Owning Requirements

[REQ-0004-FR-0002](../../01.requirements/0004-current-local-gitops-platform.md)
owns the service mesh, and
[REQ-0004-FR-0004](../../01.requirements/0004-current-local-gitops-platform.md)
owns the bootstrap.
[AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
stays the architecture owner.

##### Consumers

The consumers are the operator who runs the bootstrap, Traefik and other
injected Deployments, and the infrastructure contract check.

#### Scope

##### In Scope

- The bootstrap step, the contract check and RUN-0001.

##### Out of Scope

These are out of scope:

- Argo CD sync waves and Application health assessment;
- injected workloads that are not Deployments, which are only reported.

#### Behavior Contract

##### Inputs and Outputs

After the bootstrap, every Deployment pod in an injected namespace carries
`istio-proxy`, unless it opts out.

##### Failure Behavior

If istiod or the webhook does not appear, or a restart does not finish in
time, the bootstrap warns and points to RUN-0001. A rollback is a revert of
the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The bootstrap has step `[10.5/11]` with `ensure_injected_sidecars`, the contract check requires it, and the script parses. |
| AC-0002 | The detection selects a Deployment whose pods lack `istio-proxy` and leaves injected or opted-out pods alone. |
| AC-0003 | RUN-0001 documents the step and the 502 troubleshooting row, and a review finds no blocking defect. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | Contract check and syntax | Working tree | Repository static | Once | Task Results |
| CHK-LIVE | Detection on the live cluster | Cluster | Read-only kubectl | Once | Task Results |
| CHK-REVIEW | Focused review | The diff | Separate reviewer context | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

ADR-0066 owns opt-in injection, and ADR-0051 owns the rebuild method.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0004](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Contract check |
| [REQ-0004-FR-0002](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Live detection |
| [REQ-0004-FR-0004](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Review |

## 적용과 확인

### 적용 방법

The next bootstrap runs the step after the Argo CD control plane is ready.

### 확인 기준

The detection was observed read-only; the restart path runs on the next
bootstrap.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| designs | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) |

### 외부 근거

No external source is adopted.
