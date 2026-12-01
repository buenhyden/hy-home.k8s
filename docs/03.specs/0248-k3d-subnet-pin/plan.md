---
title: "K3d Subnet Pin Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0248-PLAN-0001"
parent_ids: ["SPEC-0248"]
---

# K3d Subnet Pin Implementation Plan

## 문서 개요

### 목적과 독자

This Plan orders the k3d subnet pin for [SPEC-0248](spec.md). The platform
owner and reviewers use it to follow the work unit, its checks and its
rollback.

### 책임과 적용 범위

This Plan owns the work order, risks, rollback and promotion. The Spec owns
the change contract, and the [Task](01.tasks/tsk-0001-k3d-subnet-pin.md)
owns execution and evidence.

## 내용 계약

### 입력과 전제

The inputs are:

- the operator's choice recorded in the Spec;
- the checkout `4b5378c3`;
- the host's Docker networks;
- the focused review.

### 본문과 규칙

#### Overview

##### Outcome

WORK-001 pins the k3d subnet and moves every `172.18` k3d assumption onto
`10.250.0.0/24`. It also adds the reuse check and the node-address guard.

##### Constraints

The change stays within ADR-0043, ADR-0046 and
[AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md).

###### Global Constraints

Every unit inherits the [Spec](spec.md#scope) scope. These stay unchanged:

- the API host address;
- the router address;
- the pod and service CIDRs.

###### Risks and Mitigations

| Risk | Mitigation | Owner |
| --- | --- | --- |
| A rebuild runs before the merge and syncs the old policies | The root Application tracks `main`; the merge comes first | operator |
| An old cluster is reused with another network | The bootstrap refuses it and names the delete step | platform |
| hy-home.docker later allocates `10.250.0.0/24` | That repository records the reservation in GDE-0077 and AD-0026 | hy-home.docker owner |

###### Escalation

Stop if any gate fails or the review requests changes.

#### Dependencies

##### Prerequisites

PR #384 merged.

##### Shared Resources

None.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](spec.md#criteria), [AC-0002](spec.md#criteria), [AC-0003](spec.md#criteria) | Subnet pin, address moves, reuse check and guard | None | [Task](01.tasks/tsk-0001-k3d-subnet-pin.md) | CHK-STATIC, CHK-CASES, CHK-REVIEW, CHK-DOCS |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | The k3d network is pinned and every consumer follows it | none | platform | `infrastructure/k3d/k3d-cluster.yaml`, `infrastructure/ipaddresspool.yaml`, `infrastructure/bootstrap-local.sh`, `infrastructure/README.md`, `gitops/apps/root/platform-traefik-app.yaml`, `gitops/platform/network-policies/argocd-egress-to-external-valkey.yaml`, `gitops/platform/network-policies/egress-to-external-services.yaml`, `gitops/platform/network-policies/external-secrets-egress-to-vault.yaml`, `gitops/platform/network-policies/kiali-egress-to-observability.yaml`, `gitops/platform/network-policies/monitoring-egress.yaml`, `scripts/validate-infrastructure-contracts.sh`, `scripts/validation/platform/ingress.py`, `tests/test_platform_ingress.py`, `docs/02.architecture/01.descriptions/0007-current-local-gitops-platform.md`, `docs/05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md`, `docs/03.specs/README.md`, this package | AC-0001, AC-0002, AC-0003 | CHK-STATIC, CHK-CASES, CHK-REVIEW, CHK-DOCS |

###### Change and Rollback

Revert the commit and rebuild the cluster at the reverted commit.

##### Dependency Edges

None; there is one work unit.

#### Verification Plan

##### Selected Checks

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | Gates and tests | Working tree | Repository static | Once | Task Results |
| CHK-CASES | Failing and passing cases | Checks | Local | Once | Task Results |
| CHK-REVIEW | Focused review | Diff | Separate reviewer context | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Document changes | Staged QA |

##### Evidence Plan

The selected checks run on the staged index before the commit and again in
the hosted pull request route.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| none | none | none | No durable contract was introduced |

##### Consumer Updates

AD-0007, RUN-0001 and `infrastructure/README.md` name `10.250.0.240`.

## 적용과 확인

### 적용 방법

Follow WORK-001 in the Task and record each check there.

### 확인 기준

Completion needs the evidence for all three criteria and the operator's
criterion decisions.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0248](spec.md) |

### 외부 근거

No external source is adopted beyond the Spec's.
