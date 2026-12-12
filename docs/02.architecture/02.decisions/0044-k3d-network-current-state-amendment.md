---
title: "K3d Network Current-State Amendment"
version: "1.0.1"
type: "sdlc/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-02"
artifact_id: "ADR-0044"
---

# ADR-0044: K3d Network Current-State Amendment

## 문서 개요

### 목적과 독자

This record states one durable decision: it replaces the statements of the
accepted ADR-0021, ADR-0022 and ADR-0028 that name the k3d network address
`172.18.0.240`. The platform owner and readers of those decisions use it,
together with the three amended records.

### 책임과 적용 범위

This ADR owns only the replaced statements named in Chosen Option. ADR-0021,
ADR-0022 and ADR-0028 keep every other clause. AD-0006 owns the current
structure, and SPEC-0248 implemented the manifests.

## 내용 계약

### 입력과 전제

On 2026-12-01 the operator asked for an amendment ADR for these statements.
Stage 02 rule 3 forbids rewriting an accepted decision in place, and
[ADR-0032](./0032-platform-decision-current-state-amendment.md) and
[ADR-0043](./0043-istio-decision-current-state-amendment.md) set the pattern
of one record that replaces named clauses.

### 본문과 규칙

#### Context

##### Problem and Drivers

The k3d network was never pinned. After the 2026-12-01 rebuild Docker gave
`k3d-hyhome` the range `172.23.0.0/16`, because hy-home.docker's `search_net`
held `172.18.0.0/16`. The NetworkPolicies allowed the API only on
`172.18.0.0/24`, so Argo CD lost API access (inc-2026-0001). SPEC-0248 pinned
the network to `10.250.0.0/24` and moved the MetalLB pool to
`10.250.0.240`–`10.250.0.250` and Traefik's LoadBalancer address to
`10.250.0.240`. hy-home.docker reserves that range in its hy-home.docker AD-0026 and
hy-home.docker GDE-0077. The accepted decisions still say:

- **ADR-0021:** the ingress LoadBalancer `172.18.0.240` does not change
  (Decision), and its 2026-11-05 clarification names `172.18.0.240` for
  Service `traefik/traefik`.
- **ADR-0022:** ingress-nginx is a LoadBalancer on MetalLB `172.18.0.240`
  (Context), the Service keeps that address (Decision), and its 2026-10-27
  clarification names `172.18.0.240` for Traefik.
- **ADR-0028:** its 2026-11-05 clarification says the Traefik Application
  uses the MetalLB address `172.18.0.240`.

##### Decision Scope

The scope is the wording of those statements. Excluded are any manifest,
chart value or validator; the router address `192.168.0.14`; the API address
`192.168.0.13:6550`; and the pod and service CIDRs.

#### Options

##### Considered Options

- Amend the named statements in one record.
- Supersede the three decisions with successor ADRs.
- Edit the accepted statements in place.

##### Trade-offs

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Amend the named statements in one record | All three decisions read true; their still-valid clauses and inbound links stay | A reader combines each amended ADR with this record | Chosen |
| Supersede with successor ADRs | One document per decision | Deletes three records whose other clauses (single Linux host, the dedicated router, the Traefik provider) stay current, and churns inbound links | Not selected |
| Edit in place | No extra record | Forbidden by Stage 02 rule 3 | Not selected |

#### Decision

##### Chosen Option

These statements are replaced; everything else in ADR-0021, ADR-0022 and
ADR-0028 stays accepted.

1. **The k3d network.** `k3d-hyhome` is pinned to `10.250.0.0/24` in
   `infrastructure/k3d/k3d-cluster.yaml`. Node addresses are dynamic, and no
   manifest names one. hy-home.docker reserves the range.
2. **The router backend address.** Service `traefik/traefik` has the MetalLB
   address `10.250.0.240` from the pool `10.250.0.240`–`10.250.0.250`. It is
   the server-internal validation path; browser entry stays the router
   `192.168.0.14` (ADR-0022).
3. **Where each statement applies.** ADR-0021's "the ingress-nginx
   LoadBalancer `172.18.0.240` … do not change", ADR-0022's Context and
   Decision statements about `172.18.0.240`, and the 2026-11-05 (ADR-0021,
   ADR-0028) and 2026-10-27 (ADR-0022) clarifications read with clauses 1
   and 2. ADR-0022's ingress-nginx wording stays history, as its own
   clarification says.
4. **Changing the address.** A change to the MetalLB pool or Traefik's
   address also updates the `k3d-hyhome` row in hy-home.docker AD-0026 in the
   same delivery. A change to the subnet also moves the NetworkPolicy API
   CIDR and the validators, and rebuilds the cluster.

##### Authority and Effect

The operator, as request owner, asked for this update on 2026-12-01 and
accepted this record the same day in this session. Compliance is
confirmed by the strict document checks and by comparing each clause with
`infrastructure/k3d/k3d-cluster.yaml`, `infrastructure/ipaddresspool.yaml`
and `gitops/apps/root/platform-traefik-app.yaml`.

###### Sources

[REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md)
and [REQ-0004-FR-0004](../../01.requirements/0004-current-local-gitops-platform.md);
[AD-0006](../01.descriptions/0006-current-local-gitops-platform.md).

###### Supersession

This record supersedes no decision as a whole. It replaces the named
statements of [ADR-0021](./0021-linux-server-single-host-baseline.md),
[ADR-0022](./0022-dedicated-k8s-ingress-router.md) and
[ADR-0028](./0028-ingress-nginx-replacement-with-traefik.md), whose
2026-12-01 clarifications point here.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [ADR-0021](./0021-linux-server-single-host-baseline.md) | Replaces the `172.18.0.240` statement in the Decision and its 2026-11-05 clarification address | N/A — SPEC-0248 implements the manifests; documentation amendment |
| [ADR-0022](./0022-dedicated-k8s-ingress-router.md) | Replaces the `172.18.0.240` statements in Context and Decision and its 2026-10-27 clarification address | N/A — SPEC-0248 implements the manifests; documentation amendment |
| [ADR-0028](./0028-ingress-nginx-replacement-with-traefik.md) | Replaces only the address in its 2026-11-05 clarification | N/A — SPEC-0248 implements the manifests; documentation amendment |

#### Consequences

##### Impacts

- **Positive**: the three accepted decisions read true against the
  repository through this record.
- **Negative**: a reader combines each amended ADR with this record.
- **Operational**: the hy-home.docker coupling in clause 4 is an obligation
  on every later address change.

##### Follow-up

A later address change amends clauses 1 and 2 again. Recovery is a revert of
this record and the three clarifications.

## 적용과 확인

### 적용 방법

Read ADR-0021, ADR-0022 and ADR-0028 together with this record for the
current k3d network and router backend address.

### 확인 기준

The strict document checks and a comparison with the named manifests; no
cluster state is claimed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| designs | [AD-0006](../01.descriptions/0006-current-local-gitops-platform.md) |

### 외부 근거

No external source is adopted. hy-home.docker AD-0026 and hy-home.docker GDE-0077 are
cross-repository references for the reservation.
