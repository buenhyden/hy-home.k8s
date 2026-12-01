---
title: "ESO Chart Upgrade"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0245"
---

# ESO Chart Upgrade Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for upgrading the External Secrets
Operator chart from 0.14.4 to 0.16.2 and moving every ExternalSecret and
ClusterSecretStore manifest from `external-secrets.io/v1beta1` to `v1`.
The platform owner and reviewers use it to judge the upgrade before any
reconciliation.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order, risks and rollback, and the
[Task](01.tasks/tsk-0001-eso-chart-upgrade.md) owns execution and evidence.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator asked to proceed with the ESO upgrade to 0.16 or
later, then chose 0.16.2 as the target. SPEC-0241 recorded the compatibility
window: ESO v0.17 stops serving `v1beta1`. The chart pinned at 0.14.4 serves
only `v1beta1` and `v1alpha1`. Chart 0.16.2 serves `v1`, its storage version,
and still serves `v1beta1`. Work starts at `main@a4b71b1e`. No cluster is
observable.

### 본문과 규칙

#### Overview

##### Goal

The Application `platform-external-secrets-operator` pins chart 0.16.2.
Thirteen documents in eleven files use `external-secrets.io/v1`, and the
platform assurance check knows the `v1` kinds. The OpenBao store, secret
paths, keys and refresh settings stay unchanged.

###### Owning Requirements

[REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md)
owns the external secret interface.
[AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
stays the architecture owner, and the executable sources own the exact
version.

##### Consumers

These read the upgraded chart or the `v1` manifests:

- Argo CD, through the root Applications;
- ESO and its `vault-backend` ClusterSecretStore;
- the ExternalSecrets of Argo CD, Kiali, the monitoring stack and Rollouts;
- the examples;
- `scripts/validation/platform/assurance.py`;
- the version tables in `gitops/README.md` and GDE-0013;
- the Applications `platform-argocd-config` and `platform-eso-config`.

#### Scope

##### In Scope

- The chart pin, the API version of the 13 documents, the assurance kind
  list and the two version tables.
- A `retry` block on `platform-argocd-config` and `platform-eso-config`,
  the two Applications holding ESO objects that had none.

##### Out of Scope

These are out of scope:

- a chart later than 0.16.2;
- chart values;
- any secret path or key;
- a cluster sync, which stays with Argo CD reconciliation and a separate
  observation.

#### Behavior Contract

##### Inputs and Outputs

After reconciliation, ESO 0.16.2 stores `v1` objects. The manifests declare
the same fields under `v1`, and the field schema of `v1` matches what these
manifests use (EVD-004). The chart default `crds.conversion.enabled` changes
from `true` to `false`, so the CRDs move from webhook conversion to strategy
`None`. This is intended: the schemas of the fields in use are identical.
Argo CD retries a failed config sync while the new CRDs appear.

Before reconciliation, the operator checks `status.storedVersions` of the
ESO CRDs on the live cluster. 0.16.2 drops `v1alpha1`, so a CRD that still
lists `v1alpha1` must be migrated first. The operator also takes a backup
of the ESO objects and CRDs.

##### Failure Behavior

Reverting the commit is not a rollback once 0.16.2 has reconciled. The CRDs'
`storedVersions` then include `v1`, which 0.14.4 does not define, so the API
server refuses the downgrade. Recovery is forward: fix the problem on
0.16.2. A downgrade needs a separate break-glass procedure:

1. Stop automated sync.
2. Set `v1beta1` as the storage version and rewrite every ESO object.
3. Patch `storedVersions` to `v1beta1`.
4. Revert the commit.

Never delete the objects: `creationPolicy: Owner` would remove their target
Secrets.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The chart pin is 0.16.2. Every ESO document in `gitops` and `examples` uses `external-secrets.io/v1`, and no `v1beta1` ESO reference remains outside history. |
| AC-0002 | Each `v1` document validates against the chart 0.16.2 CRD `v1` schema, apart from the documented placeholder that also failed under 0.14.4. The assurance check fails before its kind list moves to `v1` and passes after it. |
| AC-0003 | Store, paths, keys and refresh settings are unchanged. The two config Applications retry a failed sync. The rollback limit, the pre-flight check and the conversion default change are stated, and reconciliation stays unobserved until a separate observation. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-SCHEMA | Manifests fit the target CRD schema | Chart 0.16.2 CRDs and the 13 documents | Local scratch | Once | Task Results |
| CHK-ASSURANCE | Assurance before and after its kind list change | Working tree | Repository static | Once | Task Results |
| CHK-REVIEW | Medium-risk focused review in a fresh context | The diff | Separate reviewer context | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

The executable sources own the version. The chart's CRDs are the external
evidence.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Search and diff |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Schema check and assurance |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Diff and review |

## 적용과 확인

### 적용 방법

Argo CD reconciles the chart at sync wave 1, before the ESO configuration.
Readiness of each ExternalSecret is then observed separately.

### 확인 기준

All evidence is static. No live cluster, sync or secret refresh is observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| designs | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) |

### 외부 근거

The CRDs of the `external-secrets` charts 0.14.4 and 0.16.2 from
`https://charts.external-secrets.io` (pulled 2026-12-01) give the served
versions and the `v1` schema. Chart 0.17.0 and later serve `v1` only
(secondary report, 2026-12-01).
