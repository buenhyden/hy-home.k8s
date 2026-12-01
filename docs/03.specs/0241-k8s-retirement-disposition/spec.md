---
title: "K8s Retirement Disposition"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0241"
---

# K8s Retirement Disposition Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the P13-L01 change contract. Each legacy, deprecated or
retired asset among the Kubernetes knowledge inputs, GitOps declarations and
selective-deployment surfaces gets one disposition, based on its current
consumers and its retention duty. The platform owner and reviewers use it to
judge each disposition and the one deletion.

### 책임과 적용 범위

This Spec owns the P13-L01 behavior and acceptance criteria. The
[Plan](plan.md) owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-k8s-retirement-disposition.md) owns the disposition
table, execution and evidence.

## 내용 계약

### 입력과 전제

The operator entered `prompts/kubernetes/P13-L01.md` from package
`llm-wiki-task-prompts-v6_1-2026-12-01` (`version: 6.1.0`) on 2026-12-01. Work
started after PR #370 merged at `main@92da4970`. The operator approved deleting
`examples/azure/gitops/platform/managed-identity.yaml` together with its
README fixes. The predecessor output `P13-T02-gitops-consumer-validation.json`
has not been produced and is not read. Kubernetes deployment of the Wiki stays
`NOT_SELECTED`.

### 본문과 규칙

#### Overview

##### Goal

Every candidate is classified as legacy, deprecated or retired. Each gets one
disposition: retain, update, replace, delete or `NO_CHANGE`. Each disposition
names its current consumers, retention, replacement, recovery and
verification. A deletion also needs a verified replacement, zero remaining
active consumers and a recovery check against a fixed source revision.

###### Owning Requirements

[REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md)
owns the external service interface and
[REQ-0004-FR-0005](../../01.requirements/0004-current-local-gitops-platform.md)
the classification of each tracked surface.
[AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
and ADR-0049 stay the architecture owners.

##### Consumers

The Azure example readers, the policy-gates scan of `examples/`, and the
package's later P13 prompts.

#### Scope

##### In Scope

- The disposition of every candidate found in the current tree.
- The approved deletion of the AAD Pod Identity example and the matching
  README text.

##### Out of Scope

These are out of scope:

- any change to the local desired state, charts, Applications or a cluster;
- an ESO or Istio upgrade;
- restoring any retired route, check or document.

#### Behavior Contract

##### Inputs and Outputs

The Azure GitOps example no longer declares `aadpodidentity.k8s.io`
resources. Its READMEs point to the Workload Identity example as the
replacement.

##### Failure Behavior

A candidate whose consumers or recovery cannot be confirmed is retained and
recorded, not deleted. A retired asset is never restored to preserve history;
Git history keeps it.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Each candidate has one disposition with its class, consumers, retention, replacement, recovery and verification. |
| AC-0002 | No retired PG HA/pg-router route, loopback endpoint or removed required check is restored. Valkey ownership, desired-versus-observed separation and the main-only policy stay. |
| AC-0003 | The one deletion has a verified replacement and zero remaining active consumers. Its blob was recovered from the fixed source revision in a separate location before deletion, and the remaining gates pass afterwards. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-CONSUMERS | Static and dynamic consumers of each candidate | Current checkout, registry, CI, validators, remote required checks | Repository static and GitHub read | Once | Task Results |
| CHK-RECOVERY | Byte-identical recovery of the deleted blob | `92da4970` | Local read-only | Before deletion | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

ADR-0049 owns the PG retirement. Upstream deprecation notices are dated
external evidence.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0005](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Consumer search |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Consumer search and existing guards |
| [REQ-0004-FR-0005](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Recovery check and staged QA |

## 적용과 확인

### 적용 방법

Read the Task's disposition table before reusing or removing a K8s asset.

### 확인 기준

The evidence is repository-static or a GitHub read. No live cluster is
observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| designs | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) |

### 외부 근거

These external sources support the dispositions:

- The [AAD Pod Identity project](https://github.com/Azure/aad-pod-identity)
  states its deprecation on 2022-10-24 and its archiving.
- External Secrets Operator v0.17 stops serving `v1beta1`; this is a
  secondary report, and the upstream changelog was not re-read.
- The [Kubernetes deprecation policy](https://kubernetes.io/docs/reference/deprecation-policy/)
  and [Git restore](https://git-scm.com/docs/git-restore) are used through
  the package's source cards RS-K8S-DEPRECATION and RS-GIT-RESTORE.
