---
title: "Authenticated OTLP Export of k8s Traces and Logs"
version: "2.0.4"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "PROD-ADR-0023"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0023: Authenticated OTLP Export of k8s Traces and Logs

**Current owner:** [POL-0004](../../05.operations/02.policies/0004-observability-platform-operations-policy.md#decision-reasons). This decision is implemented and its meaning has moved there. This record stays only until the references to its ID are corrected; do not edit it further.

## 문서 개요

### 목적과 독자

This record states one durable decision: how k8s telemetry leaves the cluster
for the external observability backend. It carries the still-valid decisions of
the earlier telemetry decision and replaces its trace and log paths with an authenticated OTLP
export. The platform owner and the hy-home.docker
operator use it.

### 책임과 적용 범위

This ADR owns where k8s telemetry is collected, how each signal leaves the
cluster and which label identifies the cluster. PROD-AD-0003 owns the current
structure and runbook 0007 the operating procedure.
hy-home.docker owns the receiver, its storage and its label mapping.

## 내용 계약

### 입력과 전제

On 2026-12-03 hy-home.docker replied (`_workspace/hy-home-k8s-reply-20261203c.md`)
with a fixed receiver contract: an OTLP/HTTP receiver on `192.168.0.13:4322`
for traces and logs only, with bearer authentication, a token in OpenBao
`secret/platform/k8s-otlp` (property `token`), a resource-attribute to Loki
label mapping, and a forced `cluster="hy-k8s"`. The operator asked this
repository to move to it. The operator accepted this record on 2026-12-03, and
the earlier decision was deleted in that change.

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

- Istio sidecars send traces to `alloy-external` on `192.168.0.13:4317`, an
  anonymous OTLP receiver, and the in-cluster Alloy pushes logs to Loki on
  `192.168.0.13:3100` without authentication. Anything on the LAN that reaches
  those ports can write to the HOME backend.
- HOME now offers one authenticated receiver for k8s traces and logs and will
  retire the anonymous k8s sends once this cluster moves.
- Metrics already travel over TLS with Basic Auth to
  `https://prometheus.hy.home.arpa` (PROD-ADR-0016), and the 4322 receiver does not
  accept metrics.
- This repository runs no storage backend
  ([PROD-ADR-0015](./0015-stateful-data-stores-stay-external.md)).

##### 결정 범위

The scope is the collection point, the transport and authentication of each
signal, and the cluster label. Excluded are the HOME receiver configuration,
retention and alert rules, the HOME `default` anonymous receiver (which stays
for other HOME clients), TLS on 4322, and any change to the metric pipeline.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| In-cluster collection, authenticated OTLP for traces and logs, remote write for metrics | One token, held by one pod; sidecars stay inside the cluster; metrics keep a path that already authenticates over TLS | Alloy now carries a trace receiver and Loki-to-OTLP conversion; logs change from Loki labels to resource attributes | Chosen |
| All signals over 4322 | One export path | HOME does not accept metrics on 4322; an OTLP round trip changes metric names and labels that Rollouts analysis and Kiali query today | Not selected |
| Sidecars send to 4322 directly | No in-cluster trace hop | The Istio OpenTelemetry provider sends gRPC and cannot add a bearer header from a Secret; every meshed namespace would need egress to the host | Not selected |
| Keep anonymous paths | No change | Unauthenticated writes to the HOME backend stay possible, and HOME retires them | Not selected |

##### 대안 설명

- Collect in-cluster and export traces and logs over authenticated OTLP/HTTP;
  keep metrics on Prometheus remote write.
- Send every signal, metrics included, over the authenticated OTLP receiver.
- Give every sidecar the token and send traces from the sidecars straight to
  4322.
- Keep the anonymous 4317 and 3100 paths.

##### 비교와 배제 근거

HOME takes traces and logs over an authenticated receiver and will retire the anonymous
k8s sends. Metrics stay on a path that already authenticates, because 4322 does not
accept them, and sidecars cannot add the token themselves.

#### 선택과 근거

##### 결정 내용

1. **Backend stays external.** Prometheus, Loki, Tempo, Grafana and
   Alertmanager stay in hy-home.docker. No storage backend or Grafana runs in
   this cluster. (Carried from the earlier decision.)
2. **Collection is in-cluster.** The Alloy in the `monitoring` namespace
   collects pod logs and Kubernetes events through the Kubernetes API, scrapes
   pod annotations and the sidecars, kube-state-metrics, kubelet and cAdvisor
   (`nodes/proxy`), istiod, Argo CD and Argo Rollouts, and receives the
   sidecars' traces. (Collection carried from the earlier decision; traces added.)
3. **Metrics: remote write, unchanged.** Alloy remote-writes metrics to
   `https://prometheus.hy.home.arpa/api/v1/write` through the external Traefik
   with Basic Auth and mkcert CA verification, and labels every series
   `cluster="k3d-hyhome"` and `env="dev"` (with the PROD-ADR-0016
   clarification). Metrics do not move to 4322: they already authenticate over
   TLS, HOME does not accept them there, and an OTLP round trip risks the
   metric names and labels that Rollouts analysis and Kiali depend on.
4. **Traces.** Mesh-wide `defaultProviders.tracing` sends sidecar traces over
   OTLP gRPC to the in-cluster Service `alloy-k8s-otlp.monitoring:4317`.
   Alloy batches them and exports them over OTLP/HTTP.
5. **Logs.** Alloy converts pod logs and events to OTLP and moves their
   labels to resource attributes: `k8s.namespace.name`, `k8s.pod.name`,
   `k8s.container.name`, `k8s.node.name`, `service.name` (the
   `app.kubernetes.io/name` label, else the container name) and
   `deployment.environment="dev"`. Events carry
   `service.name="kubernetes-events"` and `deployment.environment="dev"`.
   Record-level attributes are not sent. HOME maps these to the Loki labels
   `namespace`, `pod`, `container`, `node`, `service_name`, `app`, `env` and,
   for events, `job="kubernetes-events"`.
6. **Export and authentication.** Traces and logs go to
   `http://alloy-external.platform.svc.cluster.local:4322` (Service and
   EndpointSlice to `192.168.0.13:4322`, PROD-ADR-0016 transport) with
   `Authorization: Bearer <token>`. ESO writes the token from OpenBao
   `secret/platform/k8s-otlp` (property `token`) into Secret
   `monitoring/k8s-otlp-token`, and Alloy reads it from
   `/etc/k8s-otlp/token` as a secret value. The stored value carries no
   trailing newline, because Alloy sends the file content as it is.
7. **Cluster label.** Traces and logs are identified by
   `cluster="hy-k8s"`, which the receiver forces; this cluster does not send
   `cluster`. Metrics keep `cluster="k3d-hyhome"`.
8. **Retirement.** This cluster stops sending to the anonymous
   `192.168.0.13:4317/4318` and to Loki `192.168.0.13:3100`. The
   `loki-external` Service and EndpointSlice and the `alloy-external` ports
   4317 and 4318 are removed, and the `apps` and `monitoring` egress policies
   no longer allow them.
9. **NodePort retirement stays.** The metrics NodePort Services
   (`30082-30092`) and the external static scrape job stay retired; only the
   ingress controller keeps fixed NodePorts (PROD-ADR-0014). (Carried from
   the earlier decision.)

##### 권한과 효력

The operator, as request owner, asked for this change on 2026-12-03 and
accepted this record the same day, after the HOME prerequisites and the live
checks; the earlier decision was deleted in that change. Compliance is confirmed by
`scripts/validate-infrastructure-contracts.sh`, the external-service
verifier, an offline Alloy check and the live checks of runbook 0007.

**Sources**

[REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md)
and [REQ-0004-NFR-0001](../../01.requirements/0004-current-local-gitops-platform.md);
[PROD-AD-0003](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md).

**Supersession**

This record supersedes the earlier telemetry decision
as a whole. Clauses 1, 2, 3 and 9 carry its still-valid decisions and its
2026-09-23 clarifications; clauses 4 to 8 replace its 2026-09-24 trace
clarification and its log push. It keeps
[PROD-ADR-0016](./0016-external-services-over-host-addresses.md) as the transport
decision and does not edit it.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| N/A — earlier telemetry decision; Git history keeps it | Supersedes it; carries its backend, collection, metric and NodePort decisions and replaces its trace and log paths | N/A — no affected Spec |

#### 결정의 결과

##### 영향

- **Positive**: no unauthenticated k8s write reaches the HOME backend; one
  pod holds the token; the sidecars need no host egress.
- **Negative**: the in-cluster Alloy becomes a single point for traces as
  well as logs; a wrong token stops both signals while metrics keep flowing,
  and a missing token Secret keeps a restarted Alloy from starting, which stops
  metrics too. Log queries use `cluster="hy-k8s"` and metric queries
  `cluster="k3d-hyhome"`.
- **Operational**: the token is written to OpenBao by the operator and rotated
  there; a rotated token is read after an Alloy restart; ESO and kubelet
  refresh timing is not verified.

##### 후속 조치

The operator applies the HOME receiver, writes the OpenBao value and applies
the LAN guard before merge, then runs the live checks. Recovery
is a revert of the implementing change, which restores the anonymous paths while
HOME still serves them.

## 적용과 확인

### 적용 방법

Read this record for the current trace and log export; its
predecessor left the tree on acceptance.

### 확인 기준

The static contracts and the offline Alloy check confirm the configuration;
receipt at HOME is the live check that the operator runs.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| designs | [PROD-AD-0003](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) |

### 외부 근거

The receiver contract is hy-home.docker's reply of 2026-12-03, a
cross-repository source. The Alloy component behavior follows the Grafana
Alloy v1.18 documentation for `otelcol.receiver.loki`,
`otelcol.processor.transform`, `otelcol.auth.bearer` and
`otelcol.exporter.otlphttp`.
