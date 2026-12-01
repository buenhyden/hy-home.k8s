---
title: "K3d Subnet Pin"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0248"
---

# K3d Subnet Pin Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for pinning the k3d cluster network to
`10.250.0.0/24` and moving every address that assumed `172.18` onto it. The
platform owner and reviewers use it before the cluster is rebuilt.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-k3d-subnet-pin.md) owns execution and evidence.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator rebuilt the cluster. The facts at that point:

- Docker assigned `k3d-hyhome` the range `172.23.0.0/16`, because
  hy-home.docker's `search_net` holds `172.18.0.0/16`.
- Five NetworkPolicies allowed the API server only on `172.18.0.0/24`, so
  Argo CD lost API access and every sync failed.
- The operator chose to pin a dedicated subnet and rebuild, and to reserve
  `10.250.0.0/24` in hy-home.docker.
- Work starts at `main@4b5378c3`.

### 본문과 규칙

#### Overview

##### Goal

The k3d configuration pins `subnet: "10.250.0.0/24"`. The following all move
onto that range:

- the five NetworkPolicy API CIDRs;
- the MetalLB pool (`.240`–`.250`) and Traefik's address (`10.250.0.240`);
- the ingress validator constant and its test;
- two infrastructure contract lines;
- AD-0007, RUN-0001 and `infrastructure/README.md`.

The bootstrap refuses to reuse a cluster whose network differs from the pin.
The infrastructure contract check rejects a hard-coded `10.250.0.x` node
address.

###### Owning Requirements

[REQ-0004-FR-0004](../../01.requirements/0004-current-local-gitops-platform.md)
owns cluster access, and
[REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md)
owns the external interface.
[AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
stays the architecture owner.

##### Consumers

The consumers are Argo CD, ESO, Kiali and the monitoring and platform
egress, MetalLB and Traefik, the bootstrap, and the infrastructure and
platform assurance checks.

#### Scope

##### In Scope

- The subnet pin, the address moves and the two checks above.

##### Out of Scope

These are out of scope:

- `.env.example`, which the agent may not edit, and its stale `172.18`
  lines;
- the `172.18` statements in accepted ADR-0042, ADR-0043 and ADR-0050;
- the hy-home.docker reservation, which that repository records;
- the cluster delete and rebuild, which the operator runs.

#### Behavior Contract

##### Inputs and Outputs

A new cluster gets `10.250.0.0/24`. Pods reach the API at `10.250.0.0/24:6443`,
and MetalLB gives Traefik `10.250.0.240`.

##### Failure Behavior

When the bootstrap finds an existing cluster with another subnet, it stops
and names the delete step. A rollback is a revert of the commit and a rebuild
at the reverted commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The k3d configuration pins `10.250.0.0/24`, and no current manifest, validator or document outside history assumes the k3d network is `172.18`. |
| AC-0002 | The ingress validator fails before its constant moves and passes after, the reuse check refuses a cluster on another subnet, and the guard rejects a hard-coded `10.250.0.x` node address. |
| AC-0003 | The rebuild order is stated: merge first, then delete the cluster, confirm the network is gone, and bootstrap. Live behavior stays unobserved until then. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | Gates and tests | Working tree | Repository static | Once | Task Results |
| CHK-CASES | Failing and passing cases | Validator, reuse check and guard | Local | Once | Task Results |
| CHK-REVIEW | Focused review | The diff | Separate reviewer context | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

ADR-0043 and ADR-0046 own the router and the host transport. This change
moves only the k3d-internal range.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0004](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Search and gates |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Failing and passing cases |
| [REQ-0004-FR-0004](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Review |

## 적용과 확인

### 적용 방법

After the merge, delete the cluster, confirm `k3d-hyhome` is gone and
bootstrap again.

### 확인 기준

All evidence is static or a local read of the current network. The new
network is not yet observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| designs | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) |

### 외부 근거

No external source is adopted; the facts are the host's Docker networks
observed on 2026-12-01.
