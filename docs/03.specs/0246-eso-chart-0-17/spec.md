---
title: "ESO Chart 0.17"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0246"
---

# ESO Chart 0.17 Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for moving the External Secrets Operator
chart from 0.16.2 to 0.17.0. The platform owner and reviewers use it to judge
the upgrade before any reconciliation.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order, risks and rollback, and the
[Task](01.tasks/tsk-0001-eso-chart-0-17.md) owns execution and evidence.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator accepted SPEC-0245 and asked to move to ESO 0.17.
The facts at the start:

- Work starts at `main@878a3612`.
- SPEC-0245 already moved every ESO manifest to `external-secrets.io/v1`.
- 0.17.0 is the only stable 0.17 release; 0.17.1 exists only as a release
  candidate.
- No cluster is observable, so the live cluster may still run 0.14.4.

### 본문과 규칙

#### Overview

##### Goal

The Application `platform-external-secrets-operator` pins chart 0.17.0, and
the version tables say so. Manifests, chart values, store, paths and keys
stay unchanged.

###### Owning Requirements

[REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md)
owns the external secret interface.
[AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
stays the architecture owner, and the executable source owns the version.

##### Consumers

Argo CD, ESO and its ExternalSecrets, and the version tables in
`gitops/README.md` and GDE-0013.

#### Scope

##### In Scope

- The chart pin and the two version tables.

##### Out of Scope

These are out of scope:

- 0.17.1 and later;
- chart values;
- any manifest field;
- a cluster sync.

#### Behavior Contract

##### Inputs and Outputs

Chart 0.17.0 differs from 0.16.2 only in `Chart.yaml`, its README and the
CRDs. The templates and values are identical. Its CRDs keep `v1` as the
served storage version and keep `v1beta1` defined but no longer served. The
only `v1` schema change is an added provider, `onepasswordSDK`.

##### Failure Behavior

The upgrade paths and rollback:

- **From 0.16.2:** a rollback to 0.16.2 stays possible, because 0.16.2
  defines and serves `v1`.
- **From 0.14.4 directly:** the SPEC-0245 limits apply. The operator first
  checks that the ESO CRDs' `storedVersions` hold no `v1alpha1`, and backs
  up the ESO objects. After the jump, a revert cannot return to 0.14.4.
- **Clients:** any `v1beta1` client outside this repository fails after the
  upgrade, because 0.17.0 stops serving that version.

Before reconciliation, the operator checks four things on the live cluster:

1. The ESO CRDs' `status.storedVersions` hold no `v1alpha1`.
2. Which objects are still stored as `v1beta1`. They stay readable under
   conversion `None`, because the schemas match.
3. No tool or client outside this repository still calls
   `external-secrets.io/v1beta1`.
4. A backup of the ESO objects and CRDs exists.

After reconciliation, the operator checks that the CRDs no longer carry a
`Webhook` conversion block left from 0.14.4, and that each ExternalSecret is
ready.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The chart pin is 0.17.0, the version tables match, and no `external-secrets.io/v1beta1` consumer remains in the repository. |
| AC-0002 | Each ESO document validates against the 0.17.0 CRD `v1` schema, apart from the documented placeholder. The template and values difference from 0.16.2 is verified as none. |
| AC-0003 | The upgrade paths from 0.16.2 and from 0.14.4, the rollback limits and the pre-flight check are stated, and reconciliation stays unobserved. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-CHART | Chart and CRD differences | Charts 0.16.2 and 0.17.0 | Local scratch | Once | Task Results |
| CHK-SCHEMA | Manifests fit the 0.17.0 `v1` schema | The 13 documents | Local scratch | Once | Task Results |
| CHK-REVIEW | Medium-risk focused review | The diff | Separate reviewer context | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

The executable source owns the version. SPEC-0245 states the upgrade limits
from 0.14.4.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Search and diff |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Chart diff and schema check |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Review |

## 적용과 확인

### 적용 방법

Run the SPEC-0245 pre-flight check before Argo CD reconciles, then observe
ExternalSecret readiness.

### 확인 기준

All evidence is static. No live cluster is observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| designs | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) |

### 외부 근거

The `external-secrets` charts 0.16.2 and 0.17.0 from
`https://charts.external-secrets.io` (pulled 2026-12-01) and the chart index
of that day give the CRDs, templates, values and release list.
