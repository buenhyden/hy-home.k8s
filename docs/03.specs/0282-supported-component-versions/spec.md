---
title: "Supported Component Versions"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-03"
artifact_id: "SPEC-0282"
---

# Supported Component Versions Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for moving pinned cluster components off
versions that upstream no longer supports. The platform owner, the operator
and reviewers use it before each merge.

### 책임과 적용 범위

This Spec owns the criteria. The [Plan](plan.md) owns the order, and the
[Task](01.tasks/tsk-0001-supported-component-versions.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

On 2026-12-03 the user directed that the platform must not stay on versions
whose support has ended. This replaces the 2026-12-01 choice to stay on ESO
0.17.0 (SPEC-0246). SPEC-0281 wrongly said that no recorded decision kept the
old pins; that choice was one. Work starts at `main@097b352c`.

### 본문과 규칙

#### Overview

##### Goal

| Component | From | To | Reason |
| --- | --- | --- | --- |
| kube-state-metrics | 2.19.1 | 2.20.0 | Upstream supports only the latest release |
| Kiali | 2.10.0 | 2.35.0 | Istio 1.31 needs Kiali 2.31 or later |
| cert-manager | 1.17.2 | 1.21.3 | Ended on 2025-10-07 |
| External Secrets Operator (ESO) | 0.17.0 | 2.15.0 | Ended on 2025-07-17 |
| Adminer | 4.8.1 | 6.3.1 | No published policy; later releases carry security fixes |

###### Owning Requirements

[REQ-0004-FR-0011](../../01.requirements/0004-current-local-gitops-platform.md) owns ordered review units and
[REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md) owns the integrated components.

##### Consumers

Argo CD, the workloads that use certificates and secrets, the observability
tools, and the version tables in `gitops/README.md` and GDE-0013.

#### Scope

##### In Scope

- The pins and the settings that the new versions require.
- A requirement that pinned components stay on supported versions.

##### Out of Scope

These are out of scope:

- Istio, Argo CD and Traefik, which are supported; Argo Rollouts, Headlamp,
  MetalLB and Alloy, which publish no support policy;
- the Kubernetes version, whose support ends on 2027-02-28;
- secret values, and any cluster write other than Argo CD reconciliation.

#### Behavior Contract

##### Inputs and Outputs

Each merge to `main` is reconciled by Argo CD. One unit is merged only after
the previous one is healthy. cert-manager moves one minor at a time: 1.18.6,
1.19.6, 1.20.5, 1.21.3. ESO moves to 1.3.2 and then 2.15.0; the user chose
these two steps over upstream's advice of one minor at a time.

kube-state-metrics 2.20.0 collects admission policies by default, and
Kubernetes 1.35 may not serve one of them. The 28 resources collected today
are therefore listed explicitly.

##### Failure Behavior

A failed check stops the sequence. Recovery is a revert of that unit's pin.
After ESO 1.3 or later has run, ExternalSecrets carry a cleanup finalizer that
0.17.0 does not know; after a revert, deleting one hangs until the finalizer
is removed by hand.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Each component in the Goal table is pinned at its target, and the version tables match. |
| AC-0002 | After each merge, every Argo CD Application is Synced and Healthy, every ExternalSecret and Certificate is Ready, and the changed component runs its new version. |
| AC-0003 | REQ-0004 requires pinned components to stay on upstream-supported versions. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-GATE | Manifests pass the static gates | Working tree | Repository static | Every unit | Task Results |
| CHK-LIVE | The cluster is healthy | `k3d-hyhome`, read-only | Live cluster | After every merge | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

The executable source owns each version. The upstream pages under External
Evidence state the support periods.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Source read |
| [REQ-0004-FR-0011](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Live read |
| [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | N/A — AD-0007 is temporary architecture content that a Spec may not link | Review |

## 적용과 확인

### 적용 방법

Follow the Plan's units in order and check the cluster after each merge.

### 확인 기준

Static results and live readings are recorded separately.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |

### 외부 근거

| Source | Use |
| --- | --- |
| [cert-manager releases](https://cert-manager.io/docs/releases/) | Support periods |
| [ESO stability and support](https://external-secrets.io/latest/introduction/stability-support/) | Support periods |
| [Kiali prerequisites](https://kiali.io/docs/installation/installation-guide/prerequisites/) | Istio compatibility |
| [kube-state-metrics](https://github.com/kubernetes/kube-state-metrics) | Support policy |
| [Adminer releases](https://github.com/vrana/adminer/releases) | Security fixes |
