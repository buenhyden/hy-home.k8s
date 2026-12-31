---
title: "External Services Reached Through Host-Published Addresses"
version: "2.0.6"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0016"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0016: External Services Reached Through Host-Published Addresses

**Current owner:** [POL-0001](../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

This ADR changes the path by which the cluster reaches the services of the
external services workspace (`hy-home.docker`). The decisions to use external
backends ([PROD-ADR-0012](./0012-openbao-secret-backend.md),
[PROD-ADR-0015](./0015-stateful-data-stores-stay-external.md),
[PROD-ADR-0023](./0023-authenticated-otlp-trace-and-log-export.md)) stay as they are; the
cluster uses host-published addresses and ports instead of container addresses
on the shared docker network `k3d-hyhome`.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The state as of 2026-09-23:

- At its owner's direction, the external workspace detached every Compose
  service from `k3d-hyhome` (`hy-home.docker` commit `f6d481e74`, PR #218). The
  fixed addresses, the Traefik k3d routes, the Prometheus NodePort job, and the
  k8s dashboards and alert rules are gone. Containers already running keep
  their old addresses until they are recreated.
- The host's primary address is `192.168.0.13`, and the external Traefik binds
  `80/443` on it. The ports reachable at that address from `k3d-hyhome` are:
  - open: `443` (Traefik), `3100` (Loki), `3200` (Tempo), `26379` (`mng-valkey`),
    `25432` (`mng-pg`), `6550` (k3d API)
  - closed: `9090` (Prometheus, not published on the host), `3000` (Grafana, not
    published on the host), `4317` (Alloy OTLP, published but refusing
    connections), `15432/15433` (`pg-router`, profile `postgres-ha` stopped)
- Traefik's Prometheus route sits behind an SSO middleware, so machine clients
  cannot use it. The OpenBao and Grafana routes have no SSO.
- The k3d API certificate's SAN lacks `192.168.0.13`. Once OpenBao leaves
  `k3d-hyhome`, it cannot reach the API by the name `k3d-hyhome-server-0`.

##### 결정 범위

- Every external service contract in this repository used a `172.18.0.x`
  container address. When the containers are recreated, ESO, the ArgoCD
  Valkey, log collection, and Kiali all break together.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Host address `192.168.0.13` with host-published ports | The workspaces share no docker network, so recreating a container breaks no cluster contract; TLS to OpenBao is verified | Depends on the external workspace publishing host ports; bootstrap manages the CoreDNS zone and the root CA ConfigMap | **Chosen** |
| Make the cluster self-sufficient | Changes in the external workspace have no effect | The cluster would own new storage and secret backends | Reverses PROD-ADR-0012, PROD-ADR-0015 and PROD-ADR-0023 |
| Restore the external workspace's `k3d-hyhome` attachment | No change to this repository | Keeps the services on container addresses | Conflicts with the external workspace owner's decision |

##### 대안 설명

The first alternative removes the dependency on the external workspace. The second
keeps it on container addresses.

##### 비교와 배제 근거

Earlier decisions keep these services outside the cluster, and the external workspace
owner ended the shared network. The host address is the path that respects both.

#### 선택과 근거

##### 결정 내용

- The cluster reaches external services at the host address `192.168.0.13`
  and host-published ports. The `*-external` Service names in the `platform`
  namespace stay; only the EndpointSlice addresses and ports change. When a
  Service port differs from the host port, the Service `targetPort` points at
  the host port.
  - Valkey (`mng-valkey`): `192.168.0.13:26379`
  - PostgreSQL (`pg-router`): `192.168.0.13:15432` (write), `15433` (read)
  - Loki `3100`, Tempo `3200`, Alloy OTLP `4317/4318`
  - Prometheus `9090`, Grafana `3000`: these work only once the external
    workspace publishes them on the host
- ESO reaches OpenBao at `https://openbao.hy.home.arpa` (the external Traefik)
  and verifies the certificate with the mkcert root CA. Inside the cluster, a
  CoreDNS custom zone resolves that name to `192.168.0.13`. The `vault-external`
  Service and EndpointSlice, and the cluster-internal HTTP local-only exception,
  are retired.

##### 권한과 효력

- The k3d API binds only `192.168.0.13:6550` and puts that address in its
  certificate SAN. The OpenBao Kubernetes auth `kubernetes_host` is
  `https://192.168.0.13:6550`.
- NetworkPolicy egress allows only `192.168.0.13/32` and the ports needed.
- PostgreSQL is not a required bootstrap dependency. `postgresql-cluster` is
  the service database and its profile may be off, so bootstrap only warns.
  `mng-pg` is the external workspace's administration database and not a
  contract of this repository.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [PROD-ADR-0012](./0012-openbao-secret-backend.md) | Keeps OpenBao as the secret backend; replaces the cluster-internal `vault-external` HTTP path with HTTPS through the external Traefik | N/A — no affected Spec |
| [PROD-ADR-0015](./0015-stateful-data-stores-stay-external.md) | Keeps PostgreSQL and Valkey external; moves their endpoints from container addresses to host-published ports | N/A — no affected Spec |
| N/A — aDR-0046; Git history keeps it | Keeps in-cluster collection with an external backend; moves the backend endpoints to host-published ports | N/A — no affected Spec |

#### 결정의 결과

##### 영향

- **Positive**:
  - The two workspaces no longer share a docker network or container
    addresses, so recreating a container does not break a cluster contract.
  - The cluster-internal HTTP exception between ESO and OpenBao disappears,
    and TLS is verified.
- **Trade-offs**:
  - The contract depends on the external workspace publishing host ports. If
    a port is narrowed to loopback, the cluster cannot reach it.
  - Bootstrap must manage the CoreDNS custom zone and the root CA ConfigMap.
  - Changing the k3d API bind requires recreating the cluster.

##### 후속 조치

**Explicit Non-goals**

- Changing the external workspace's port publishing, bind addresses, or
  Traefik routes; publishing Prometheus and Grafana on the host is a request to
  the external workspace
- Fixing the cause of the Alloy OTLP `4317` connection refusal
- Moving the external backends into the cluster

- **Operational**:
  - The operator changes the OpenBao `kubernetes_host` to the new address.
  - Until Prometheus and Grafana are published on the host, remote write and
    Kiali's metric queries do not work.

## 관계와 출처

### 관련 문서

**Current-state clarification (2026-12-22).** [PROD-ADR-0023](./0023-authenticated-otlp-trace-and-log-export.md) retired Loki
`3100` and Alloy OTLP `4317/4318`. Tempo `3200` stays and Alloy OTLP uses the
authenticated `4322`.

**Current-state clarification (2026-11-05).** The PostgreSQL route
(`pg-router`, `15432/15433`) and the PostgreSQL bootstrap warning above are
retired by [PROD-ADR-0017](./0017-external-data-service-contract-alignment.md);
`mng-pg` and `dev-pg` are host-loopback only and no PostgreSQL K8s interface is
declared. The Valkey and observability clauses are unchanged.

**Current-state clarification (2026-09-23).** The external workspace chose
not to publish Prometheus `9090` or Grafana `3000` on the host. Prometheus
exposes only its HTTP API through the external Traefik at
`https://prometheus.hy.home.arpa/api/v1/`, with Basic Auth
(`hy-home.docker` PR #222). Grafana is reached at `https://grafana.hy.home.arpa`. So the
`prometheus-external` and `grafana-external` Services are retired, and Alloy,
Kiali and the Rollouts controller call those names directly:

- The CoreDNS custom zone resolves the names to the host address.
- The Basic Auth credentials come from OpenBao `platform/prometheus-api`
  through ESO.
- Grafana allows no anonymous API access, so Kiali sends a Viewer service
  account token from OpenBao `platform/grafana-api` through ESO.
- The gateway CA comes from bootstrap-created ConfigMaps (`hy-home-root-ca`,
  `kiali-cabundle`).
- Egress uses `192.168.0.13:443`.

Every other clause of this decision is unchanged.

- **Requirement**: [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) — REQ-0004-FR-0003, REQ-0004-FR-0010
- **AD**: [`../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md`](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)
- **Spec**: N/A — no active Spec package
- **Related ADR**: [`./0012-openbao-secret-backend.md`](./0012-openbao-secret-backend.md)
