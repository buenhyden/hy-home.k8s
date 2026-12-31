---
title: "K3d Network Current-State Amendment"
version: "2.0.3"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0022"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0022: K3d Network Current-State Amendment

**Current owner:** [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

This record states one durable decision: it replaces the statements of the
accepted PROD-ADR-0013, PROD-ADR-0014 and PROD-ADR-0018 that name the k3d network address
`172.18.0.240`. The platform owner and readers of those decisions use it,
together with the three amended records.

### 책임과 적용 범위

This ADR owns only the replaced statements named in 결정 내용. PROD-ADR-0013,
PROD-ADR-0014 and PROD-ADR-0018 keep every other clause. PROD-AD-0003 owns the current
structure.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator asked for an amendment ADR for these statements.
Stage 02 rule 3 forbids rewriting an accepted decision in place, and
[PROD-ADR-0020](./0020-platform-decision-current-state-amendment.md) and
[PROD-ADR-0021](./0021-istio-decision-current-state-amendment.md) set the pattern
of one record that replaces named clauses.

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The k3d network was never pinned. After the 2026-12-01 rebuild Docker gave
`k3d-hyhome` the range `172.23.0.0/16`, because hy-home.docker's `search_net`
held `172.18.0.0/16`. The NetworkPolicies allowed the API only on
`172.18.0.0/24`, so Argo CD lost API access (inc-2026-0001). The fix pinned
the network to `10.250.0.0/24` and moved the MetalLB pool to
`10.250.0.240`–`10.250.0.250` and Traefik's LoadBalancer address to
`10.250.0.240`. hy-home.docker reserves that range in its hy-home.docker AD-0026 and
hy-home.docker GDE-0077. The accepted decisions still say:

- **PROD-ADR-0013:** the ingress LoadBalancer `172.18.0.240` does not change
  (권한과 효력), and its 2026-11-05 clarification names `172.18.0.240` for
  Service `traefik/traefik`.
- **PROD-ADR-0014:** ingress-nginx is a LoadBalancer on MetalLB `172.18.0.240`
  (맥락과 제약), the Service keeps that address (권한과 효력), and its 2026-10-27
  clarification names `172.18.0.240` for Traefik.
- **PROD-ADR-0018:** its 2026-11-05 clarification says the Traefik Application
  uses the MetalLB address `172.18.0.240`.

##### 결정 범위

The scope is the wording of those statements. Excluded are any manifest,
chart value or validator; the router address `192.168.0.14`; the API address
`192.168.0.13:6550`; and the pod and service CIDRs.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Amend the named statements in one record | All three decisions read true; their still-valid clauses and inbound links stay | A reader combines each amended ADR with this record | Chosen |
| Supersede with successor ADRs | One document per decision | Deletes three records whose other clauses (single Linux host, the dedicated router, the Traefik provider) stay current, and churns inbound links | Not selected |
| Edit in place | No extra record | Forbidden by Stage 02 rule 3 | Not selected |

##### 대안 설명

- Amend the named statements in one record.
- Supersede the three decisions with successor ADRs.
- Edit the accepted statements in place.

##### 비교와 배제 근거

Only the named statements are stale. One amendment corrects all three decisions and
keeps their other clauses, which successors would delete and an in-place edit is not
allowed to do.

#### 선택과 근거

##### 결정 내용

These statements are replaced; everything else in PROD-ADR-0013, PROD-ADR-0014 and
PROD-ADR-0018 stays accepted.

1. **The k3d network.** `k3d-hyhome` is pinned to `10.250.0.0/24` in
   `infrastructure/k3d/k3d-cluster.yaml`. Node addresses are dynamic, and no
   manifest names one. hy-home.docker reserves the range.
2. **The router backend address.** Service `traefik/traefik` has the MetalLB
   address `10.250.0.240` from the pool `10.250.0.240`–`10.250.0.250`. It is
   the server-internal validation path; browser entry stays the router
   `192.168.0.14` (PROD-ADR-0014).
3. **Where each statement applies.** PROD-ADR-0013's "the ingress-nginx
   LoadBalancer `172.18.0.240` … do not change", PROD-ADR-0014's 맥락과 제약 and
   권한과 효력 statements about `172.18.0.240`, and the 2026-11-05 (PROD-ADR-0013,
   PROD-ADR-0018) and 2026-10-27 (PROD-ADR-0014) clarifications read with clauses 1
   and 2. PROD-ADR-0014's ingress-nginx wording stays history, as its own
   clarification says.
4. **Changing the address.** A change to the MetalLB pool or Traefik's
   address also updates the `k3d-hyhome` row in hy-home.docker AD-0026 in the
   same delivery. A change to the subnet also moves the NetworkPolicy API
   CIDR and the validators, and rebuilds the cluster.

##### 권한과 효력

The operator, as request owner, asked for this update on 2026-12-01 and
accepted this record the same day in this session. Compliance is
confirmed by the strict document checks and by comparing each clause with
`infrastructure/k3d/k3d-cluster.yaml`, `infrastructure/ipaddresspool.yaml`
and `gitops/apps/root/platform-traefik-app.yaml`.

**Sources**

[REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md)
and [REQ-0004-FR-0004](../../01.requirements/0004-current-local-gitops-platform.md);
[PROD-AD-0003](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md).

**Supersession**

This record supersedes no decision as a whole. It replaces the named
statements of [PROD-ADR-0013](./0013-linux-server-single-host-baseline.md),
[PROD-ADR-0014](./0014-dedicated-k8s-ingress-router.md) and
[PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md), whose
2026-12-01 clarifications point here.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [PROD-ADR-0013](./0013-linux-server-single-host-baseline.md) | Replaces the `172.18.0.240` statement in 권한과 효력 and its 2026-11-05 clarification address | N/A — documentation amendment |
| [PROD-ADR-0014](./0014-dedicated-k8s-ingress-router.md) | Replaces the `172.18.0.240` statements in 맥락과 제약 and 권한과 효력 and its 2026-10-27 clarification address | N/A — documentation amendment |
| [PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md) | Replaces only the address in its 2026-11-05 clarification | N/A — documentation amendment |

#### 결정의 결과

##### 영향

- **Positive**: the three accepted decisions read true against the
  repository through this record.
- **Negative**: a reader combines each amended ADR with this record.
- **Operational**: the hy-home.docker coupling in clause 4 is an obligation
  on every later address change.

##### 후속 조치

A later address change amends clauses 1 and 2 again. Recovery is a revert of
this record and the three clarifications.

## 적용과 확인

### 적용 방법

Read PROD-ADR-0013, PROD-ADR-0014 and PROD-ADR-0018 together with this record for the
current k3d network and router backend address.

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

No external source is adopted. hy-home.docker AD-0026 and hy-home.docker GDE-0077 are
cross-repository references for the reservation.
