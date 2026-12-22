---
title: "Stateful Data Stores Stay Outside the Cluster"
version: "2.0.2"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-22"
artifact_id: "PROD-ADR-0015"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0015: Stateful Data Stores Stay Outside the Cluster

## 문서 개요

### 목적과 독자

이 결정 기록은 제품 플랫폼 구성을 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This ADR records the review of whether to move the `postgresql-cluster` and
`valkey-cluster` of the external services workspace (`hy-home.docker`) into the
k3d cluster. Both clusters stay in the external workspace, and this repository
connects to them only through Service and EndpointSlice contracts, as before.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 개발 맥락과 제약

##### Problem and Drivers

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

##### Decision Scope

- The external workspace's apps (keycloak, dbt, mlflow) use the standalone
  `mng-pg`. The only consumers of `postgresql-cluster` are this repository's
  `postgres-app-secret` and the adminer workload.

#### 검토한 기술 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

**Move both clusters into k8s**

- Good:
  - The IP-based cross-repository contract disappears, and the lifecycle is
    managed through GitOps.
- Bad:
  - k3d nodes are containers on the same host, so the triple redundancy of
    Patroni and etcd brings no availability benefit.
  - Persistent storage, an operator, and backups would have to be introduced,
    with a risk of losing data when the cluster is recreated.
  - `valkey-cluster` has no consumer.

**Change the PostgreSQL contract to `mng-pg`**

- Good:
  - Uses a database that is always running.
- Bad:
  - Mixes the external workspace's operations database and k8s app data in one
    instance.

##### Trade-offs

No separate cost-and-risk analysis exists apart from the options; each option's cost, risk and exclusion reason is stated with that option under Considered Options.

#### 선택과 근거

##### Chosen Option

- `postgresql-cluster`, `valkey-cluster`, `mng-pg`, and `mng-valkey` stay in
  the external workspace. This repository does not own their runtime.

##### Authority and Effect

- The PostgreSQL contract is `pg-router` (`172.18.0.15:15432/15433`); for it to
  work, the external workspace's profile `postgres-ha` must be running.
- The Valkey contract is `mng-valkey` (`172.18.0.9:6379`). `valkey-cluster` is
  not a contract of this repository.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [PROD-ADR-0007](./0007-current-local-gitops-platform-contract.md) | Confirms PROD-ADR-0007's external service contract for PostgreSQL and Valkey; replaces nothing | N/A — no affected Spec |

#### 운영 영향 및 이관 대상

##### Impacts

- **Positive**:
  - Data lifetime is decoupled from recreating the k3d cluster.
  - This repository takes on no stateful operator or backups.
- **Trade-offs**:
  - The PostgreSQL contract depends on the external workspace's opt-in
    profile; if that profile is off, the live connection fails despite a
    static PASS.

##### Follow-up

**Explicit Non-goals**

- Changing the external workspace's cluster configuration, backups, or profiles
- Introducing a PostgreSQL operator, StorageClass, or backup system in this repository
- Deciding whether to keep or retire `valkey-cluster`; the external workspace owns that

- **Operational**:
  - Before bootstrap and live validation, the operator confirms that
    `pg-router` and `mng-valkey` are running.

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

**Current-state clarification (2026-11-05).** The Valkey endpoint above moves
from a container address to the host-published port `192.168.0.13:26379` under
[PROD-ADR-0016](./0016-external-services-over-host-addresses.md). The
`pg-router` K8s PostgreSQL route is retired by
[PROD-ADR-0017](./0017-external-data-service-contract-alignment.md); no PostgreSQL
K8s interface is declared, and the operator checks only `mng-valkey` before
bootstrap and live validation. External placement of the stateful stores is
unchanged.

- **Requirement**: [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) — REQ-0004-FR-0003
- **AD**: [`../01.descriptions/0003-current-local-gitops-platform.md`](../01.descriptions/0003-current-local-gitops-platform.md)
- **Spec**: N/A — no active Spec package
- **Related ADR**: [`./0007-current-local-gitops-platform-contract.md`](./0007-current-local-gitops-platform-contract.md)

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
