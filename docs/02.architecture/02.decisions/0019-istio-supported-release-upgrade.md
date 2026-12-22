---
title: "Istio Supported Release Upgrade"
version: "2.0.3"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-22"
artifact_id: "PROD-ADR-0019"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0019: Istio Supported Release Upgrade

## 문서 개요

### 목적과 독자

이 결정 기록은 제품 플랫폼 구성을 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This decision moves Istio `base`, `cni` and `istiod` from 1.25.2 to the
supported 1.31 line (1.31.2 or later). The local cluster will be rebuilt at the
target version instead of being upgraded in place.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 개발 맥락과 제약

##### Problem and Drivers

- Istio 1.25 reached end of life on 2025-09-30. The Istio supported-releases
  page (read 2026-10-16) lists Kubernetes 1.29 to 1.32 for it, while the
  cluster runs Kubernetes 1.35
  (`rancher/k3s:v1.35.0-k3s1`).
- ISTIO-SECURITY-2025-001 lists 1.25.0 to 1.25.4 as affected.
- On 2026-10-16 the supported releases are 1.31 (end of life about February
  2027) and 1.30 (about December 2026). 1.29 is at its expected end of life.
- ISTIO-SECURITY-2026-007 (2026-10-15) is fixed in 1.31.2.
- Istio does not test or recommend upgrading across more than two minor
  versions in one step. The canary revision method is recommended for Helm.

- Gateway API, which [PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md)
  defers, is Stable in current Istio.

##### Decision Scope

- The three Istio Applications under `gitops/apps/root/` pin 1.25.2.

- The cluster is a disposable local k3d cluster, rebuilt from the repository
  by `infrastructure/bootstrap-local.sh`.

#### 검토한 기술 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

- **Stay on 1.25.2:** rejected. It is out of support and has known advisories.
- **Stop at 1.30:** rejected. Its end of life is about December 2026.
- **Single jump 1.25 to 1.31 on a running cluster:** rejected. Istio does not
  support it.
- **Canary revisions in two-minor-version hops (1.25 to 1.27, 1.29 and 1.31)
  on the running cluster:** rejected. It keeps cluster state but takes three
  upgrades, each needing its own notes and verification, while the cluster
  can be rebuilt from the repository.

##### Trade-offs

Each option's cost and the reason it was excluded or deferred are stated in its Considered Options entry; the Option table above has no rows.

#### 선택과 근거

##### Chosen Option

- Target Istio 1.31.2 or later for `base`, `cni` and `istiod`, with the k3s
  CNI profile and the current values otherwise preserved.
- Method: rebuild the local cluster at the target version with
  `infrastructure/bootstrap-local.sh`, because the cluster is disposable and a
  rebuild avoids three canary hops. The operator chose this method on
  2026-10-20.
- Verify STRICT mTLS, the adminer canary and the Kiali, telemetry and tracing
  providers after the rebuild.

##### Authority and Effect

This document records no approval separate from the operator's method choice stated under Chosen Option; the decisions it leaves in place are named in the Lifecycle Traceability table below.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [PROD-ADR-0003](./0003-istio-install-and-ingress-coexist.md) | Not replaced. It keeps the Istio ingress gateway disabled; only the version changes | N/A — no upgrade Spec exists yet |
| [PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md) | Not replaced. It defers Gateway API until after this upgrade | N/A — no Spec implements the deferral |

#### 운영 영향 및 이관 대상

##### Impacts

- Positive: the mesh returns to a supported release with security fixes, and
  it is within the cluster's Kubernetes range. Gateway API becomes available as
  a later option.
- Negative: the rebuild discards cluster state that the repository does not
  declare. Values or CRD changes across six minor versions may need
  repository edits. The ingress cutover is complete, so the rebuild is the
  next step.
- Operational: the rebuild is a live change and needs operator approval
  when it runs. Keep the version pinned and track Istio's support window.

##### Follow-up

**Explicit Non-goals**

- Adopting Gateway API or the Istio ingress gateway; that is a later decision.
- Changing the ingress controller (PROD-ADR-0018).
- Ambient mode.

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

The research for this decision was read on 2026-10-16 from the Istio supported
releases, upgrade and security pages. The operator chose the rebuild method on
2026-10-20.

**Current-state clarification (2026-12-22).** The rebuild was observed on
2026-12-01, and the Istio 1.31.4 checks passed (`inc-2026-0001`).

**Current-state clarification (2026-11-05).** The rebuild has not run: base, cni
and istiod all still pin 1.25.2.

**Current-state clarification (2026-12-01).** [PROD-ADR-0021](./0021-istio-decision-current-state-amendment.md)
replaces the 2026-11-05 clarification above. Git pins 1.31.4 from
`https://blob.istio.io/istio-release/charts`, because the old
chart host publishes nothing after 1.30.8. The merge is paired with the
rebuild, or automated sync is paused until it; the rebuild and its checks are
operator observations. The decision itself is unchanged.

- **Requirement**: [`../../01.requirements/0004-current-local-gitops-platform.md`](../../01.requirements/0004-current-local-gitops-platform.md)
  (REQ-0004-NFR-0001, REQ-0004-FR-0012)
- **AD**: [`../01.descriptions/0003-current-local-gitops-platform.md`](../01.descriptions/0003-current-local-gitops-platform.md)

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
