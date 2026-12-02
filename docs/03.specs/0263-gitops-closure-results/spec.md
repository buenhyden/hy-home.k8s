---
title: "GitOps Closure Results"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0263"
---

# GitOps Closure Results Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt C10-PRODUCT of package
`workspace_governance_precutover_3_2_0_20261201`: GitOps checks follow the
Argo CD Application source closure, render, schema, server dry-run and
rollout stay separate results, a kind without a pinned schema is never a
pass, and the retired VM residue leaves the selective environment. The
platform owner and reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-gitops-closure-results.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

Design D10 and findings K26-07 and K32-07 found that affected roots followed
the Kustomize graph only, that Helm `valueFiles` and `parameters` were
ignored silently, that kinds without a schema were `DEFER` or `FAIL` with no
skipped or unsupported state, that the selective cluster ran server dry-run
and apply as one step, and that retired VM codes and comments remained. The
Wiki read contract and the ESO and Istio operator checks were already moved
to durable owners. Work starts at `main@31aa81a2`.

### 본문과 규칙

#### Overview

##### Goal

- A changed root also selects the root that holds the Application consuming
  it, and a changed Application selects its source root.
- Helm `valueFiles` and `parameters` fail closed, and each chart
  Application has an explicit deferred render row.
- A known CRD without a pinned schema is `SKIPPED`; any other kind without
  one is `UNSUPPORTED` and blocks like a failure.
- The selective cluster records server dry-run (admission) before apply as
  its own stage and never applies after a rejected dry-run.
- Retired VM codes and comments are replaced by the host route's terms.

###### Owning Requirements

[REQ-0004-FR-0008](../../01.requirements/0004-current-local-gitops-platform.md)
owns composed validation depths and the selective environment.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md)
stays the architecture owner.

##### Consumers

The consumers are the local and hosted GitOps lanes, the lane runner's
platform row contract and the operator running the selective cluster.

#### Scope

##### In Scope

- `scripts/validation/platform/assurance.py`, the lane runner's platform
  row contract, the selective cluster adapter and admission comments, their
  tests and `scripts/README.md`.

##### Out of Scope

These are out of scope:

- product manifests and the Wiki, ESO and Istio decisions;
- cluster apply, new VMs or full-stack starts;
- moving the selective validation guide, which the P17 transition set holds.

#### Behavior Contract

##### Inputs and Outputs

The assurance reads repository manifests only and reports one row per
target and depth; the lane runner fails on `FAIL` or `UNSUPPORTED`. The
cluster adapter raises `CLUSTER_ADMISSION` for a rejected dry-run and
`CLUSTER_APPLY` for a failed apply.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Affected roots follow the Kustomize graph and the Argo CD Application source closure in both directions; an unreadable Application shape fails closed. |
| AC-0002 | Helm `valueFiles` or `parameters` fail, each chart Application has a deferred render row, a known CRD without schema is `SKIPPED` and non-blocking, any other kind without schema is `UNSUPPORTED` and blocking, and the lane runner accepts exactly these rows. |
| AC-0003 | The selective cluster records server dry-run and apply as separate stages, does not apply after a rejected dry-run, and uses host-route names instead of retired VM codes; the Wiki contract and ESO and Istio checks are verified in their durable owners. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-REPO | Platform assurance and its lane on the repository | Working tree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

D10 of the package and findings K26-07 and K32-07 define the scope.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0008](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |
| [REQ-0004-FR-0008](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression and repository run |
| [REQ-0004-FR-0008](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression and read review |

## 적용과 확인

### 적용 방법

The lanes apply the closure and result rules on every GitOps change.

### 확인 기준

All evidence is repository-static; no cluster was contacted.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
