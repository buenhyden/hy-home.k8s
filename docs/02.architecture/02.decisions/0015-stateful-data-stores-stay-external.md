---
title: "Stateful Data Stores Stay Outside the Cluster"
version: "2.0.5"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0015"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0015: Stateful Data Stores Stay Outside the Cluster

**Current owner:** [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

This ADR records the review of whether to move the `postgresql-cluster` and
`valkey-cluster` of the external services workspace (`hy-home.docker`) into the
k3d cluster. Both clusters stay in the external workspace, and this repository
connects to them only through Service and EndpointSlice contracts, as before.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The state of the two workspaces as of 2026-09-23:

- `postgresql-cluster` consists of three Spilo (Patroni) nodes, three etcd
  nodes, and the HAProxy `pg-router`. It starts only with the opt-in profile
  `postgres-ha` and was stopped at the time of the decision. Only `pg-router`
  joins the k3d network, at `172.18.0.15`.
- `valkey-cluster` runs in six-node cluster mode and joins only `lab_net`. It
  has no consumer in either workspace. The Valkey this repository's ArgoCD uses
  (`172.18.0.9`) is the standalone `mng-valkey`.
- Both clusters store their data in host bind directories. This repository has
  no PVC, StorageClass, or k3d host volume mapping. The k3d default local-path
  volumes live inside the node containers and vanish when the cluster is
  recreated.

##### 결정 범위

- The external workspace's apps (keycloak, dbt, mlflow) use the standalone
  `mng-pg`. The only consumers of `postgresql-cluster` are this repository's
  `postgres-app-secret` and the adminer workload.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Keep all four data stores in the external workspace | Data lifetime is decoupled from recreating the k3d cluster; no stateful operator or backups here | The PostgreSQL contract depends on an opt-in profile; if it is off, the live connection fails despite a static PASS | **Chosen** |
| Move both clusters into k8s | The IP-based cross-repository contract disappears; the lifecycle is managed through GitOps | Persistent storage, an operator and backups are needed, with a risk of losing data when the cluster is recreated | Triple redundancy brings no benefit on one host, and `valkey-cluster` has no consumer |
| Change the PostgreSQL contract to `mng-pg` | Uses a database that is always running | Mixes the external operations database and k8s app data in one instance | Not recorded |

##### 대안 설명

k3d nodes are containers on the same host. The first alternative moves the data into
them; the second keeps it outside but points at a different external database.

##### 비교와 배제 근거

The cluster can be recreated, so data inside it would need storage, an operator and
backups with no availability gain on one host. Using `mng-pg` would mix operations data
and k8s app data in one instance.

#### 선택과 근거

##### 결정 내용

- `postgresql-cluster`, `valkey-cluster`, `mng-pg`, and `mng-valkey` stay in
  the external workspace. This repository does not own their runtime.

##### 권한과 효력

- The PostgreSQL contract is `pg-router` (`172.18.0.15:15432/15433`); for it to
  work, the external workspace's profile `postgres-ha` must be running.
- The Valkey contract is `mng-valkey` (`172.18.0.9:6379`). `valkey-cluster` is
  not a contract of this repository.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [PROD-ADR-0007](./0007-current-local-gitops-platform-contract.md) | Confirms PROD-ADR-0007's external service contract for PostgreSQL and Valkey; replaces nothing | N/A — no affected Spec |

#### 결정의 결과

##### 영향

- **Positive**:
  - Data lifetime is decoupled from recreating the k3d cluster.
  - This repository takes on no stateful operator or backups.
- **Trade-offs**:
  - The PostgreSQL contract depends on the external workspace's opt-in
    profile; if that profile is off, the live connection fails despite a
    static PASS.

##### 후속 조치

**Explicit Non-goals**

- Changing the external workspace's cluster configuration, backups, or profiles
- Introducing a PostgreSQL operator, StorageClass, or backup system in this repository
- Deciding whether to keep or retire `valkey-cluster`; the external workspace owns that

- **Operational**:
  - Before bootstrap and live validation, the operator confirms that
    `pg-router` and `mng-valkey` are running.

## 관계와 출처

### 관련 문서

**Current-state clarification (2026-11-05).** The Valkey endpoint above moves
from a container address to the host-published port `192.168.0.13:26379` under
[PROD-ADR-0016](./0016-external-services-over-host-addresses.md). The
`pg-router` K8s PostgreSQL route is retired by
[PROD-ADR-0017](./0017-external-data-service-contract-alignment.md); no PostgreSQL
K8s interface is declared, and the operator checks only `mng-valkey` before
bootstrap and live validation. External placement of the stateful stores is
unchanged.

- **Requirement**: [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) — REQ-0004-FR-0003
- **AD**: [`../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md`](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)
- **Spec**: N/A — no active Spec package
- **Related ADR**: [`./0007-current-local-gitops-platform-contract.md`](./0007-current-local-gitops-platform-contract.md)
