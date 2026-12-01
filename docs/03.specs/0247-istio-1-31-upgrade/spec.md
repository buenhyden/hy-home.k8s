---
title: "Istio 1.31 Upgrade"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0247"
---

# Istio 1.31 Upgrade Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for implementing ADR-0051 in the
repository: the Istio `base`, `cni` and `istiod` charts move from 1.25.2 to
1.31.4. The platform owner and reviewers use it before the cluster rebuild
that ADR-0051 chose.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order, risks and rollback, and the
[Task](01.tasks/tsk-0001-istio-1-31-upgrade.md) owns execution and evidence.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator asked to carry out ADR-0051, which is accepted and
targets the supported 1.31 line, 1.31.2 or later. The facts at the start:

- Work starts at `main@0637d45a`.
- The three Applications pin 1.25.2 from
  `https://istio-release.storage.googleapis.com/charts`. That index stops at
  1.30.8.
- Istio publishes 1.31.0 to 1.31.4 and 1.32.0 at
  `https://blob.istio.io/istio-release/charts`, which also holds 1.25.2.
- No cluster is observable.

### 본문과 규칙

#### Overview

##### Goal

The three Istio Applications pin 1.31.4, the latest patch of the 1.31 line,
from the new chart host. AppProject `platform` allows that host instead of
the old one. The Application values stay unchanged, and the documents that
state the current version follow.

###### Owning Requirements

[REQ-0004-FR-0012](../../01.requirements/0004-current-local-gitops-platform.md)
and [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md)
own the mesh requirement and its support currency, through ADR-0051.
[AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
stays the architecture owner.

##### Consumers

The consumers are:

- Argo CD, through the three Applications and AppProject `platform`;
- the injected workloads (`adminer`) and Kiali;
- the version tables in `gitops/README.md` and GDE-0013;
- RUN-0003.

#### Scope

##### In Scope

- The chart host and version of the three Applications.
- The AppProject source list.
- The two version tables and the RUN-0003 statements.

##### Out of Scope

These are out of scope:

- the cluster rebuild, which is a live action the operator approves;
- Istio 1.32;
- a Kiali upgrade;
- Gateway API and ambient mode (ADR-0051 non-goals).

#### Behavior Contract

##### Inputs and Outputs

With the same values, the 1.31.4 charts render the same kinds as 1.25.2 with
three differences:

- `base` adds the `trafficextensions.extensions.istio.io` CRD;
- `istiod` adds a `values` ConfigMap;
- `istiod` renders no PodDisruptionBudget, because 1.31 creates one only
  above one replica.

The k3s CNI profile, the CNI paths, the istiod seccomp profile, the CNI
redirection and the tracing provider all render the same. The container
security contexts are the same except for the image tags.

##### Failure Behavior

ADR-0051 chose a rebuild because Istio does not support a six-minor jump on a
running mesh. The three Applications sync automatically, so merging onto a
running 1.25.2 mesh would make exactly that jump, also moving the
VirtualService, DestinationRule and PeerAuthentication storage version from
`v1beta1` to `v1`. The merge is therefore paired with the rebuild, or the
three Applications' automated sync is paused until the rebuild. Rollback
before a rebuild is a revert of the commit; after a rebuild it is another
rebuild at the reverted commit.

`blob.istio.io` redirects to `istio-release.r2.istio.io`; the Argo CD egress
policy already allows HTTPS to both hosts. After the rebuild, the `adminer`
check includes whether 1.31's native sidecar injection changed the pod
shape.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The three Applications pin 1.31.4 from `blob.istio.io`, AppProject `platform` allows that host, and no current manifest or document outside history still names 1.25.2 or the old host. |
| AC-0002 | With the unchanged values, 1.31.4 renders with the same settings and security contexts as 1.25.2, apart from the stated differences, and the static gates pass. |
| AC-0003 | The rebuild requirement, the unsupported in-place jump, the rollback, the Kiali compatibility risk and the post-rebuild checks are stated, and the rebuild stays unobserved. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-RENDER | Same settings under 1.31.4 | Charts 1.25.2 and 1.31.4 with the Application values | Local scratch | Once | Task Results |
| CHK-STATIC | Repository gates | Working tree | Repository static | Once | Task Results |
| CHK-REVIEW | Medium-risk focused review | The diff | Separate reviewer context | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

ADR-0051 owns the decision, and the executable sources own the version.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0012](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Search and diff |
| [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Render comparison and gates |
| [REQ-0004-FR-0012](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Review |

## 적용과 확인

### 적용 방법

The operator rebuilds the local cluster with
`infrastructure/bootstrap-local.sh` at the merged commit. After the rebuild,
the operator checks STRICT mTLS, the `adminer` canary, and the Kiali,
telemetry and tracing providers.

### 확인 기준

All evidence is static or scratch-local. No rebuild or mesh is observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| designs | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) |

### 외부 근거

These external sources support the change:

- The Istio chart indexes at `istio-release.storage.googleapis.com` and
  `blob.istio.io`, and the istio/istio GitHub releases (read 2026-12-01).
- The [Istio supported releases](https://istio.io/latest/docs/releases/supported-releases/)
  page lists Kubernetes 1.32 to 1.37 for Istio 1.31 (search result read
  2026-12-01).
- The [Kiali prerequisites](https://kiali.io/docs/installation/installation-guide/prerequisites/)
  page says releases from 2.4 on are tested against the Istio releases
  supported at their release.
