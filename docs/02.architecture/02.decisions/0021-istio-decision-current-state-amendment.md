---
title: "Istio Decision Current-State Amendment"
version: "2.0.3"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0021"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0021: Istio Decision Current-State Amendment

**Current owner:** [POL-0002](../../05.operations/02.policies/0002-service-mesh-cert-manager-policy.md#decision-reasons) and [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md#decisions-in-force). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

This record states one durable decision: it replaces the clauses of the
accepted PROD-ADR-0003 and PROD-ADR-0019 that no longer describe the repository. The
platform owner and readers of the Istio decisions use it, together with the
two amended records.

### 책임과 적용 범위

This ADR owns only the replaced clauses named in 결정 내용. PROD-ADR-0003 and
PROD-ADR-0019 keep every other clause. PROD-AD-0003 owns the current structure.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator asked to review, update and complete the stale
statements in PROD-ADR-0003 and PROD-ADR-0019. Stage 02 rule 3 forbids rewriting an
accepted decision in place, and
[PROD-ADR-0020](./0020-platform-decision-current-state-amendment.md) set the
pattern of one record that replaces named clauses.

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

On 2026-12-01 the three Istio Applications moved to chart 1.31.4 from
`https://blob.istio.io/istio-release/charts`. The old host
`istio-release.storage.googleapis.com` publishes nothing after 1.30.8.
PROD-ADR-0018 had replaced ingress-nginx with Traefik, and PROD-ADR-0013 had made the
platform host a single Linux server. The two accepted Istio decisions still
say:

- **PROD-ADR-0003:**
  - Istio comes from the `istio-base` and `istiod` charts at the old host,
    at version v1.25.x.
  - ingress-nginx provides external exposure, and its namespace is injected
    (its 2026-09-14 clarification).
  - Resource limits follow a WSL2 budget.
- **PROD-ADR-0019:** its 2026-11-05 clarification says that the rebuild has not
  run and that all three Applications pin 1.25.2.

##### 결정 범위

The scope is the wording of those clauses. Excluded are any manifest, chart
value or validator; Istio 1.32; Gateway API; the Istio ingress gateway;
ambient mode; and any claim that a cluster runs 1.31.4.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Amend the named clauses in one record | Both decisions read true; their still-valid clauses and inbound links stay | A reader combines each amended ADR with this record | Chosen |
| Supersede with successor ADRs | One document per decision | Deletes two records whose other clauses (sidecar model, opt-in injection, disabled IngressGateway, the rebuild method) stay current, and churns inbound links | Not selected |
| Edit in place | No extra record | Forbidden by Stage 02 rule 3 | Not selected |

##### 대안 설명

- Amend the named clauses in one record.
- Supersede PROD-ADR-0003 and PROD-ADR-0019 with successor ADRs.
- Edit the accepted clauses in place.

##### 비교와 배제 근거

Only the named clauses are stale. One amendment corrects them and keeps the clauses that
still hold, which a successor would delete and an in-place edit is not allowed to do.

#### 선택과 근거

##### 결정 내용

These clauses are replaced; everything else in PROD-ADR-0003 and PROD-ADR-0019 stays
accepted.

1. **PROD-ADR-0003 install source and version.** Istio is installed from the
   `base`, `cni` and `istiod` Helm charts at
   `https://blob.istio.io/istio-release/charts`. The version is the one
   PROD-ADR-0019 governs, currently 1.31.4. The CNI node agent runs at sync
   wave 1, and istiod enables CNI redirection.
2. **PROD-ADR-0003 ingress coexistence.** Traefik provides external exposure under
   PROD-ADR-0018, and the Istio IngressGateway stays disabled because no gateway
   is declared. Sidecar injection stays namespace opt-in: `apps` and
   `traefik` are injected, and `monitoring` is explicitly not injected. This
   replaces the ingress-nginx clauses and the 2026-09-14 clarification.
3. **PROD-ADR-0003 resource rationale.** "WSL2 resource budget" reads "the single
   Linux host's resource budget" (PROD-ADR-0013). The `istiod` resource values
   are unchanged.
4. **PROD-ADR-0019 current state.** Git pins 1.31.4 from the new host (merged on
   2026-12-01). The Applications sync automatically, so the merge
   is paired with the rebuild, or automated sync is paused until it. The
   rebuild and its checks are operator observations, recorded where they
   run. This replaces the 2026-11-05 clarification.

##### 권한과 효력

The operator, as request owner, asked for this update on 2026-12-01 and
accepted this record the same day in this session. Compliance is
confirmed by the strict document checks and by comparing each clause with
the Istio Applications, `gitops/clusters/local/appproject-platform.yaml` and
`gitops/platform/namespaces/`.

**Sources**

[REQ-0004-FR-0002](../../01.requirements/0004-current-local-gitops-platform.md),
[REQ-0004-FR-0012](../../01.requirements/0004-current-local-gitops-platform.md)
and [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md);
[PROD-AD-0003](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md).

**Supersession**

This record supersedes no decision as a whole. It replaces the named clauses
of [PROD-ADR-0003](./0003-istio-install-and-ingress-coexist.md) and
[PROD-ADR-0019](./0019-istio-supported-release-upgrade.md), whose 2026-12-01
clarifications point here.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [PROD-ADR-0003](./0003-istio-install-and-ingress-coexist.md) | Replaces the install source, version, ingress-coexistence and WSL2 resource clauses and its 2026-09-14 clarification | N/A — documentation amendment |
| [PROD-ADR-0019](./0019-istio-supported-release-upgrade.md) | Replaces only its 2026-11-05 current-state clarification | N/A — documentation amendment |

#### 결정의 결과

##### 영향

- **Positive**: both accepted Istio decisions read true against the
  repository through this record.
- **Negative**: a reader combines PROD-ADR-0003 and PROD-ADR-0019 with this record.
- **Operational**: the rebuild, STRICT mTLS, the `adminer` canary and the
  Kiali, telemetry and tracing checks remain operator observations.

##### 후속 조치

The platform owner records the rebuild observations in the Task that runs
them. A later Istio version or host change amends clause 1 again. Recovery
is a revert of this record and the two clarifications.

## 적용과 확인

### 적용 방법

Read PROD-ADR-0003 and PROD-ADR-0019 together with this record for the current Istio
decisions.

### 확인 기준

The strict document checks and a comparison with the named manifests; no
cluster state is claimed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| designs | [PROD-AD-0003](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) |

### 외부 근거

The Istio chart indexes at the old and new hosts (read 2026-12-01) show where
1.31.x is published; no other external source is adopted.
