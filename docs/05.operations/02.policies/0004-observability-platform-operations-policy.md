---
title: "Observability Platform Operations Policy"
version: "2.3.0"
type: "operation/policy"
status: "active"
owner: "platform"
updated: "2026-12-31"
artifact_id: "POL-0004"
---

# Observability Platform Operations Policy

## 내용 계약

### 본문과 규칙

#### Purpose and Scope

##### Objective

이 문서는 local cluster와 외부 observability backend 사이의 메트릭·로그
수집 통제를 하나의 정책으로 정의한다. 서비스 포트, in-cluster Alloy 수집과 remote write,
Prometheus rule loading, Grafana 접근, AppProject destination을 다룬다.

##### Applies To

- `gitops/platform/external-services/`의 Istio 포트 명명
- `gitops/platform/argocd/`와 `gitops/platform/monitoring/`의 metrics endpoint
- in-cluster Alloy에서 HOME 인증 OTLP 수신기를 거쳐 외부 Loki·Tempo로 이어지는 로그·trace 경계
- 외부 Prometheus/Grafana 설정과 `monitoring` AppProject destination

- **Systems**: `gitops/platform/`, `gitops/clusters/local/`, external observability workspace
- **Roles**: Platform Owner, Observability Owner, approved operator
- **Environment**: Linux server local cluster와 연결된 external observability services

###### Exclusions

범위에서 제외한다고 따로 표시한 항목은 Purpose and Scope 절에 없으며, 외부 observability 설정의 소유 경계는 아래 Exceptions에 적혀 있다.

<a id="decision-reasons"></a>

###### 선택 이유와 버린 대안

이 표는 현재 선택의 배경 설명이며 새 규칙을 만들지 않는다. 통제는 아래 규칙 표가 소유한다.

| 현재 선택 | 고른 이유 | 버린 대안과 이유 |
| --- | --- | --- |
| 로그와 trace는 cluster 안 Alloy가 모아 인증 OTLP로 전송 (`OBSERV-R003`) | token을 pod 하나만 갖고, sidecar는 host로 나가지 않으며, k8s가 보내는 인증 없는 쓰기가 없어진다. `4322`는 TLS 없는 HTTP이며, TLS 적용은 이 선택의 범위 밖이다. LAN 접근 제한은 외부 workspace가 맡는다. 대신 Alloy가 로그와 trace의 단일 지점이 된다. token이 틀리면 두 신호가 멈추고, Secret이 없으면 재시작한 Alloy가 뜨지 못해 메트릭도 멈춘다. | sidecar가 HOME으로 직접 전송: Istio의 OpenTelemetry provider는 gRPC로 보내며 Secret에서 bearer header를 붙일 수 없고, mesh namespace마다 host egress가 필요하다. 익명 경로 유지: k8s의 인증 없는 쓰기가 남고, HOME이 k8s용 익명 전송을 없앤다. 다른 HOME client용 익명 수신기는 남는다. |
| 메트릭은 remote write 유지 (`OBSERV-R002`, `OBSERV-R003`) | 이미 TLS와 인증을 거치는 경로이고, 저장과 조회는 외부 stack이 맡는다. | 모든 신호를 `4322`로 전송: HOME이 그곳에서 메트릭을 받지 않고, OTLP 변환이 Rollouts 분석과 Kiali가 쓰는 메트릭 이름과 label을 바꿀 수 있다. |

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| OBSERV-R001 | Always | `gitops/platform/external-services/`의 Service와 EndpointSlice 포트 이름은 `<protocol>[-suffix]` 형식이어야 한다. 현재 외부 계약은 Alloy `http-otlp-auth`, Valkey `tcp-valkey`, Tempo의 `http`를 사용한다. suffix-only 이름이나 프로토콜이 없는 이름은 금지한다. | OBS-001 | none |
| OBSERV-R002 | Always | k8s 메트릭의 기준 수집 경로는 cluster 안 Alloy다. Alloy는 pod IP와 API server proxy로 scrape하고 외부 Prometheus에 remote write한다. 저장, 조회, alert rule은 외부 workspace가 소유한다. 외부 Prometheus의 NodePort static scrape와 metrics NodePort Service(`30082-30092`)는 폐지되었다. `scripts/validate-infrastructure-contracts.sh`는 `gitops/platform`에 NodePort Service가 다시 생기면 실패한다. 수집을 위해 과도한 kubeconfig 권한을 외부에 부여하지 않는다. | OBS-006 | none |
| OBSERV-R003 | Always | in-cluster `alloy-k8s-logs`는 `monitoring` namespace에서 Kubernetes API를 통해 pod logs/events를 수집하고, Istio sidecar trace를 `alloy-k8s-otlp.monitoring:4317`로 받아, 둘 다 OTLP/HTTP와 bearer token(Secret `k8s-otlp-token`, OpenBao `secret/platform/k8s-otlp`)으로 `alloy-external.platform.svc.cluster.local:4322`에 전송한다. 로그와 trace의 cluster label은 수신 측이 붙이는 `hy-k8s`이고, 메트릭은 remote write의 `k3d-hyhome`을 유지한다. 서버 A(`192.168.0.13`)의 익명 `3100`/`4317`/`4318` 직접 경로는 현행 계약이 아니며 되살리지 않는다. token 값은 문서나 manifest에 쓰지 않고 OpenBao·ESO 경로로만 다룬다. | OBS-004 | none |
| OBSERV-R004 | Always | Alloy는 read-only root filesystem과 전용 storage path를 유지하며, k3d containerd 로그를 Docker socket 또는 host file mount로 수집하지 않는다. | OBS-004 | none |
| OBSERV-R005 | Always | Prometheus `rule_files`는 필요한 고정 파일을 명시적으로 나열한다. glob이 고정 파일의 존재를 암묵적으로 보장한다고 간주하지 않는다. | OBS-004 | none |
| OBSERV-R006 | Always | 외부 Grafana는 익명 API 접근을 허용하지 않는다. Kiali는 Viewer role의 Grafana service account token(OpenBao `platform/grafana-api`, ESO `istio-system/kiali-grafana-auth`)으로 호출한다. Editor/Admin token이나 익명 접근은 쓰지 않는다. | OBS-005 | none |
| OBSERV-R007 | Always | `gitops/clusters/local/appproject-platform.yaml`은 `monitoring` destination을 명시하며 wildcard destination으로 대체하지 않는다. | OBS-005 | none |

| Rule ID | Level | Status |
| --- | --- | --- |
| OBSERV-R001 to OBSERV-R007 | required | active |

###### Control Register

| Control | Accountable role | Enforcement surface | Evidence |
| --- | --- | --- | --- |
| OBS-001 port naming | Platform Owner | Service and EndpointSlice manifests | protocol-prefixed port names |
| OBS-002 ArgoCD metrics | Observability Owner | in-cluster Alloy `platform_pods` relabel for ArgoCD components | `argocd_app_info{cluster="k3d-hyhome"}` in the external Prometheus |
| OBS-003 cluster metrics | Observability Owner | in-cluster Alloy scrape of istiod, argo-rollouts, kube-state-metrics, kubelet, cAdvisor | `up{cluster="k3d-hyhome"}` by job and `app` |
| OBS-004 logs and rules | Observability Owner | Alloy deployment; external Prometheus rule config | Ready `{cluster="hy-k8s"}` log streams; external rule groups when the external workspace defines them |
| OBS-005 access | Platform Owner | Grafana service account role and AppProject destinations | Viewer-only token and monitoring destination |
| OBS-006 in-cluster metric collection | Observability Owner | in-cluster Alloy `prometheus.remote_write` to `https://prometheus.hy.home.arpa/api/v1/write` through the external Traefik with Basic Auth (`monitoring/prometheus-api-auth`) and the `hy-home-root-ca` gateway CA, and `monitoring` egress to host `192.168.0.13:443` | `cluster="k3d-hyhome"` series for jobs `kubernetes-pods`, `kubelet`, `cadvisor` in the external Prometheus |

###### Service Port Naming

`OBSERV-R001`

###### In-Cluster Metric Collection

`OBSERV-R002`

###### Logs, Rules, and Access

- `OBSERV-R003`
- `OBSERV-R004`
- `OBSERV-R005`
- `OBSERV-R006`
- `OBSERV-R007`

##### Exceptions

AppProject live 변경은 [POL-0001](./0001-k8s-gitops-operations-policy.md#exceptions)의
공통 live 변경 예외를 따른다. 이 정책이 추가하는 조건은 manifest와 관련
Runbook을 같은 변경으로 동기화하는 것이다. 외부
Prometheus·Grafana·Loki 설정 변경은 외부 observability workspace가 소유하며
이 저장소의 Runbook은 그 결과를 검증만 한다.

###### Approval and Review

예외 승인은 위 Exceptions가 가리키는 POL-0001의 공통 live 변경 예외를 따른다.

#### Enforcement

##### Mechanisms

| Control Area | Required Evidence | Runbook Owner |
| --- | --- | --- |
| Istio and Grafana connectivity | protocol port names, Viewer-only token and Grafana health | [RUN-0005](../03.runbooks/0005-kiali-observability-connectivity-runbook.md) |
| ArgoCD metrics | ArgoCD components under `kubernetes-pods`, `argocd_app_info` presence | [RUN-0006](../03.runbooks/0006-argocd-metrics-prometheus-runbook.md) |
| Cluster metrics | `kubernetes-pods`, `kubelet`, `cadvisor` jobs with `cluster="k3d-hyhome"` | [RUN-0007](../03.runbooks/0007-k8s-observability-runbook.md) |
| Alloy and Loki | deployment Ready and cluster-labelled streams received | [RUN-0007](../03.runbooks/0007-k8s-observability-runbook.md) |
| Rules and AppProject | required rule groups load; monitoring destination present | [RUN-0007](../03.runbooks/0007-k8s-observability-runbook.md) |

Service/EndpointSlice port, Alloy relabel rule, remote write endpoint, Alloy version,
rule file, Grafana role, Loki endpoint, AppProject destination 변경 시 검토한다.
Alloy의 relabel·remote-write 설정과 실제 외부 Prometheus의 series 수신은
서로 다른 증거다. 명명된 cluster와 외부 endpoint에 대한 관측이 없으면 위
`up`·`argocd_app_info` 조건을 미검증으로 남긴다. 측정식·표본·판정 목표의
단일 원본은 [REQ-0004 telemetry 시나리오](../../01.requirements/0004-current-local-gitops-platform.md#quality-scenario-telemetry)이며,
이 정책과 RUN-0006과 RUN-0007은 책임자와 검증 경로를 제공한다.

- [Kiali Connectivity Runbook](../03.runbooks/0005-kiali-observability-connectivity-runbook.md)
- [ArgoCD Metrics Runbook](../03.runbooks/0006-argocd-metrics-prometheus-runbook.md)
- [K8s Observability Runbook](../03.runbooks/0007-k8s-observability-runbook.md)

##### Limits

Alloy relabel과 remote-write 구성은 외부 Prometheus에 실제로 series가 도착했다는 증거와 종류가 다르다. 이름 있는 클러스터와 외부 endpoint를 관측하기 전까지 `up`과 `argocd_app_info` 조건은 미확인으로 남으며, 이 정책과 RUN-0006, RUN-0007는 담당과 검증 경로를, REQ-0004 telemetry 시나리오는 공식·표본·목표를 제공한다.

#### Ownership

##### Owner

이 정책이 근거로 삼는 상위 문서는 다음과 같다.

- [Service Mesh and cert-manager Policy](./0002-service-mesh-cert-manager-policy.md)

###### Responsibilities

| Role | Responsibility | Escalation owner |
| --- | --- | --- |
| Platform Owner | Service, AppProject GitOps 계약을 승인한다. | Workspace Owner |
| Observability Owner | Prometheus, Grafana, Loki, Alloy 수집 계약을 유지한다. | Platform Owner |
| Approved operator | Runbook에 따라 runtime 증적과 복구 결과를 기록한다. | Platform Owner |

##### Review Triggers

변경 검토 조건은 위 Enforcement의 검토 문단에 적혀 있다.

##### Lifecycle Traceability

| Promoted owner | Control owner | Enforcement surface |
| --- | --- | --- |
| N/A — current GitOps and external observability contracts have no promoting Spec or Task to link | Platform Owner and Observability Owner | service naming, Alloy relabel and remote write, Prometheus/Grafana/Loki config, AppProject destination, owning Runbooks |
