---
title: "Platform Component Version Ownership Amendment"
version: "1.0.1"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0025"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-27"
---

# PROD-ADR-0025: Platform Component Version Ownership Amendment

**Current owner:** [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

This record states one durable decision: the pinned chart version clauses written
in PROD-ADR-0003, PROD-ADR-0005, PROD-ADR-0018, PROD-ADR-0019, and PROD-ADR-0021
no longer decide which version runs. Readers and reviewers of those decisions use
it together with [PROD-ADR-0024](./0024-component-version-clause-amendment.md).

### 책임과 적용 범위

This ADR owns only the component chart version clauses named in 결정 내용. Every
other clause of the amended ADRs remains unchanged.

## 내용 계약

### 입력과 전제

Following Phase 2 upstream chart upgrades on 2026-12-26 and 2026-12-27, Argo
Rollouts moved from chart `2.40.9` (`v1.9.0`) to `2.43.12` (`v1.10.2`), Istio
(`base`, `cni`, `istiod`) moved from `1.31.4` to `1.32.2`, and Traefik moved
from chart `42.1.3` (`v3.7.16`) to `43.4.0` (`v3.8.3`). On 2026-12-27 the
operator approved authoring and accepting this amendment under the same
executable-source-of-truth pattern established in PROD-ADR-0024. Stage 02 rule 3
forbids rewriting accepted ADR clauses in place without explicit revision.

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

PROD-ADR-0003, PROD-ADR-0019, and PROD-ADR-0021 name Istio chart `1.31.4` as the
current Git pin; PROD-ADR-0005 names Argo Rollouts `v1.9.0` (chart `2.40.9`);
and PROD-ADR-0018 names Traefik chart `42.1.3`. Every subsequent chart upgrade
causes those version clauses to drift from the live GitOps Applications, even
though the underlying architectural choices remain valid.

##### 결정 범위

The scope is strictly those chart version clauses across PROD-ADR-0003,
PROD-ADR-0005, PROD-ADR-0018, PROD-ADR-0019, and PROD-ADR-0021. Excluded are
every other architectural clause, bootstrap Helm pins (`infrastructure/`), and
any manifest change.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Delegate chart version ownership to the executable Application manifests (PROD-ADR-0024 pattern) | Decisions stay accurate across routine chart upgrades without repeated ADR churn | Readers open the referenced Application manifest for the exact current pin | Chosen |
| Write the new chart version numbers into a new ADR | Version numbers appear directly in prose | Becomes stale again on the next minor or major chart upgrade | Not selected |
| Leave the stale version numbers unamended | No new ADR file | Accepted decisions contradict the live GitOps Application pins | Not selected |

##### 대안 설명

- Delegate the current chart version to each component's GitOps `Application`
  manifest, matching PROD-ADR-0024.
- Record the newly upgraded chart versions (`2.43.12`, `1.32.2`, `43.4.0`) as
  static text.
- Leave the outdated version clauses untouched.

##### 비교와 배제 근거

Static version literals in prose drift on every upgrade. Aligning all GitOps
platform components with PROD-ADR-0024 keeps architecture decisions focused on
durable structural choices while the executable `Application` manifests own the
exact `targetRevision`.

#### 선택과 근거

##### 결정 내용

1. **PROD-ADR-0003, PROD-ADR-0019, and PROD-ADR-0021 (Istio):** clauses naming
   `1.31.4` as the current Git chart pin read "Istio is installed from the
   `base`, `cni`, and `istiod` Helm charts at the `targetRevision` pinned in
   `gitops/apps/root/platform-istio-base-app.yaml`,
   `gitops/apps/root/platform-istio-cni-app.yaml`, and
   `gitops/apps/root/platform-istiod-app.yaml`." The supported-release upgrade
   policy of PROD-ADR-0019 remains in force.
2. **PROD-ADR-0005 (Argo Rollouts):** "Argo Rollouts v1.9.0 (chart 2.40.9) is
   installed in the `argo-rollouts` namespace" reads "Argo Rollouts is installed
   in the `argo-rollouts` namespace at the chart `targetRevision` pinned in
   `gitops/apps/root/platform-rollouts-app.yaml`."
3. **PROD-ADR-0018 (Traefik):** "the Application runs chart 42.1.3" reads "the
   Traefik chart `targetRevision` is owned by
   `gitops/apps/root/platform-traefik-app.yaml`, retaining the v42+
   `kubernetesIngressNGINX` provider contract."

Everything else in the amended decisions stays accepted.

##### 권한과 효력

The operator accepted this record on 2026-12-27 during the `/grill-me` review
session (following proposal PR #646, `74144662`). Compliance is confirmed by
comparing each clause with the referenced
`gitops/apps/root/platform-*-app.yaml` Applications.

**Sources**

[REQ-0001-FR-0001](../../01.requirements/0001-argo-rollouts-progressive-delivery.md),
[REQ-0004-FR-0012](../../01.requirements/0004-current-local-gitops-platform.md),
and [REQ-0004-NFR-0004](../../01.requirements/0004-current-local-gitops-platform.md).

**Supersession**

This record supersedes no decision as a whole. It replaces only the named chart
version clauses of
[PROD-ADR-0003](./0003-istio-install-and-ingress-coexist.md),
[PROD-ADR-0005](./0005-argo-rollouts-progressive-delivery.md),
[PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md),
[PROD-ADR-0019](./0019-istio-supported-release-upgrade.md), and
[PROD-ADR-0021](./0021-istio-decision-current-state-amendment.md).

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [PROD-ADR-0003](./0003-istio-install-and-ingress-coexist.md) | Replaces only the Istio current chart version clause | N/A — documentation amendment |
| [PROD-ADR-0005](./0005-argo-rollouts-progressive-delivery.md) | Replaces only the Argo Rollouts version clause | N/A — documentation amendment |
| [PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md) | Replaces only the Traefik current chart version clause | N/A — documentation amendment |
| [PROD-ADR-0019](./0019-istio-supported-release-upgrade.md) | Replaces only the Istio current Git pin clause | N/A — documentation amendment |
| [PROD-ADR-0021](./0021-istio-decision-current-state-amendment.md) | Replaces only the Istio `1.31.4` current pin clause | N/A — documentation amendment |

#### 결정의 결과

##### 영향

- **Positive**: future Istio, Argo Rollouts, and Traefik upgrades no longer make
  accepted ADRs inaccurate.
- **Negative**: readers combine each amended ADR with this record and check the
  referenced `Application` manifest for the active chart version.

##### 후속 조치

None. Recovery is a revert of this record.

## 적용과 확인

### 적용 방법

Read PROD-ADR-0003, PROD-ADR-0005, PROD-ADR-0018, PROD-ADR-0019, and
PROD-ADR-0021 together with this record.

### 확인 기준

Strict Markdown profile, link, and lifecycle checks plus comparison with the
referenced `gitops/apps/root/platform-*-app.yaml` manifests; this record claims
no live cluster state by itself.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Argo Rollouts progressive delivery requirements](../../01.requirements/0001-argo-rollouts-progressive-delivery.md) |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| designs | [PROD-AD-0003](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) |
| cites | [PROD-ADR-0024](./0024-component-version-clause-amendment.md) |

### 외부 근거

No external source is adopted.
