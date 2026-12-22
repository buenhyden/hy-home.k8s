---
title: "로컬 GitOps 플랫폼 구조 가이드"
version: "1.0.1"
type: "operation/guide"
status: "active"
owner: "platform"
updated: "2026-12-22"
artifact_id: "GDE-0005"
---

# 로컬 GitOps 플랫폼 구조 가이드

## 문서 개요

### 목적과 독자

이 가이드는 로컬 k3d GitOps 플랫폼의 현재 구조를 한 번에 이해해야 하는 운영자와 변경 검토자를 위한 설명이다. 시스템 context, container, deployment 세 도식과 "무엇을 어느 정책·런북·소스가 소유하는가"의 지도만 담는다.

### 책임과 적용 범위

platform은 이 구조 설명을 유지한다. 통제 기준은 [정책](../02.policies/README.md), 실행 절차는 [런북](../03.runbooks/README.md), 정확한 값과 버전은 아래 지도의 실행 소스가 소유한다. 이 가이드는 정책이나 절차를 복사하지 않으며 실행 권한도 주지 않는다.

## 내용 계약

### 입력과 전제

입력은 `gitops/`, `infrastructure/`의 현재 manifest와 [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md)다. 도식은 선언된 구조이며 live 클러스터 상태, 외부 서비스 가용성, secret 준비 상태를 증명하지 않는다.

### 본문과 규칙

#### Purpose

##### Audience

독자는 platform 운영자와 변경 검토자다. 독자는 Kubernetes, ArgoCD, Git 기반 배포의 기본 개념을 안다고 가정한다.

##### Outcome

독자는 어떤 변경이 어느 container와 어느 소유 문서를 건드리는지 찾을 수 있다. 분류는 explanation(구조 설명)이다.

###### Boundaries

다루는 것은 현재 구조의 C4 context, container, deployment 설명과 소유 지도다. 다루지 않는 것은 통제 기준(정책), 설치·복구 절차(런북), 정확한 버전과 주소 값(실행 소스), 제품 요구(REQ-0004)다. K8s에 LLM Wiki나 DB 서비스를 두지 않으며, Wiki 읽기 계약은 REQ-0004-IF-0002가 소유한다.

#### Prerequisites

##### Environment

별도 실행 환경이 필요 없다. Mermaid를 렌더링하는 Markdown 뷰어가 있으면 도식을 볼 수 있다.

##### Authority

이 문서는 읽기와 이해를 위한 것이다. live 변경은 [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md#exceptions)과 [승인 및 안전 정책](../../00.workspace/04.quality/0002-approval-and-safety.md)을 따른다.

#### Procedure

##### Steps

###### 1. System context

운영자는 검토된 pull request로 GitHub 저장소의 desired state를 바꾸고, bootstrap으로 클러스터를 처음 만든다. 플랫폼은 `main`을 pull해 reconcile하고, 외부 `hy-home.docker` 서비스에서 secret과 cache를 읽고 telemetry를 보낸다.

```mermaid
flowchart LR
  P1["P1 Operator"]
  P2["P2 Browser user"]
  S1["S1 Local GitOps platform<br/>k3d cluster hyhome"]
  E1["E1 GitHub repository"]
  E2["E2 Chart and image registries"]
  E3["E3 hy-home.docker services<br/>OpenBao, Valkey, Prometheus,<br/>Grafana, Tempo, Alloy receiver"]
  E4["E4 Slack"]
  P1 -->|"reviewed pull requests"| E1
  P1 -->|"bootstrap"| S1
  P2 -->|"name.hy-k8s.home.arpa over HTTPS"| S1
  S1 -->|"pulls main and reconciles"| E1
  S1 -->|"pulls pinned charts and images"| E2
  S1 -->|"secrets, cache, queries, telemetry"| E3
  S1 -->|"deploy and rollout notifications"| E4
```

###### 2. Container

C4 container는 따로 실행되는 애플리케이션이나 데이터 저장소다. namespace나 Docker container 하나가 곧 container는 아니다. Argo CD(C1)는 다른 모든 container의 manifest를 적용한다.

```mermaid
flowchart LR
  P2["P2 Browser user"]
  E1["E1 GitHub repository"]
  E3["E3 hy-home.docker services"]
  subgraph S1["S1 Local GitOps platform"]
    C1["C1 Argo CD"]
    C2["C2 Traefik"]
    C3["C3 cert-manager"]
    C4["C4 External Secrets Operator"]
    C5["C5 Istio istiod and CNI"]
    C6["C6 Kiali"]
    C7["C7 Argo Rollouts"]
    C8["C8 Headlamp"]
    C9["C9 Alloy and kube-state-metrics"]
    C10["C10 Workloads"]
  end
  C1 -->|"pulls desired state"| E1
  C1 -->|"uses Valkey"| E3
  P2 -->|"HTTPS"| C2
  C2 -->|"routes by host"| C1
  C2 -->|"routes by host"| C6
  C2 -->|"routes by host"| C7
  C2 -->|"routes by host"| C8
  C2 -->|"routes by host"| C10
  C3 -->|"issues Ingress TLS"| C2
  C4 -->|"reads secrets"| E3
  C5 -->|"sidecars in traefik and apps"| C10
  C6 -->|"queries"| E3
  C7 -->|"analysis queries"| E3
  C7 -->|"canary weights"| C10
  C9 -->|"metrics, traces and logs"| E3
  C10 -->|"sidecar traces"| C9
```

###### 3. Deployment

| Deployment node | Hosts | Source |
| --- | --- | --- |
| Linux server with the native Docker Engine | k3d node containers and the k3d server load balancer; API on the host address, browser entry on the dedicated router address | [k3d config](../../../infrastructure/k3d/k3d-cluster.yaml) |
| k3d cluster `hyhome` | Containers C1 to C10 in their namespaces | [namespaces](../../../gitops/platform/namespaces/) |
| k3d load balancer to Traefik | Forwards to fixed Traefik NodePorts; MetalLB gives Service `traefik/traefik` its address from the local pool | [MetalLB pool](../../../infrastructure/ipaddresspool.yaml), [Traefik Application](../../../gitops/apps/root/platform-traefik-app.yaml) |
| CoreDNS host mapping | Resolves the external HTTPS service names to the host address | [CoreDNS custom](../../../infrastructure/coredns-custom.yaml) |
| `hy-home.docker` workspace on the same host | E3: OpenBao, management Valkey, Prometheus, Grafana, Tempo and the authenticated Alloy receiver | [external services](../../../gitops/platform/external-services/) |

###### 4. Ownership map

| Boundary | Source of exact values | Policy owner | Runbook owner |
| --- | --- | --- | --- |
| Reconciliation, AppProjects, source revision | [cluster declarations](../../../gitops/clusters/local/), [platform Applications](../../../gitops/apps/root/) | [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md) | [RUN-0001](../03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |
| Network, pool, host and browser entry | [k3d config](../../../infrastructure/k3d/k3d-cluster.yaml), [MetalLB pool](../../../infrastructure/ipaddresspool.yaml), [apex redirects](../../../gitops/platform/ingress-routes/) | [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md) | [RUN-0001](../03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |
| Pod Security labels | [namespace declarations](../../../gitops/platform/namespaces/) | [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md) | [RUN-0001](../03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |
| Secrets (OpenBao, ESO) | [ESO configuration](../../../gitops/platform/eso/) | [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md) | [RUN-0002](../03.runbooks/0002-argocd-eso-vault-recovery-runbook.md) |
| External data services | [external services](../../../gitops/platform/external-services/) | [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md) | [RUN-0001](../03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |
| Certificates, mesh, Kiali | [cert-manager](../../../gitops/platform/cert-manager/), [Istio Applications](../../../gitops/apps/root/platform-istiod-app.yaml), [Kiali](../../../gitops/platform/kiali/) | [POL-0002](../02.policies/0002-service-mesh-cert-manager-policy.md) | [RUN-0003](../03.runbooks/0003-platform-expansion-bootstrap-runbook.md), [RUN-0005](../03.runbooks/0005-kiali-observability-connectivity-runbook.md) |
| Rollouts, notifications, Headlamp | [Rollouts Application](../../../gitops/apps/root/platform-rollouts-app.yaml), [Headlamp](../../../gitops/platform/headlamp/) | [POL-0003](../02.policies/0003-rollouts-notifications-headlamp-policy.md) | [RUN-0004](../03.runbooks/0004-rollouts-notifications-headlamp-runbook.md) |
| Telemetry | [monitoring](../../../gitops/platform/monitoring/) | [POL-0004](../02.policies/0004-observability-platform-operations-policy.md) | [RUN-0007](../03.runbooks/0007-k8s-observability-runbook.md), [RUN-0006](../03.runbooks/0006-argocd-metrics-prometheus-runbook.md) |
| Workload onboarding | [workloads](../../../gitops/workloads/) | [POL-0005](../02.policies/0005-app-gitops-onboarding-policy.md) | [RUN-0008](../03.runbooks/0008-github-app-gitops-onboarding-runbook.md) |
| Wiki read contract | tracked files at one fixed `main` commit | [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) | not applicable (no K8s Wiki) |

##### Expected Results

독자는 변경하려는 대상의 소스, 정책, 런북을 한 행에서 찾는다. 정확한 버전은 Application manifest의 `targetRevision`, `infrastructure/`의 bootstrap·설정 파일, workload manifest의 image에서 읽고 이 문서에서 읽지 않는다.

#### Troubleshooting

##### Symptoms

지도의 소스와 실제 manifest가 다르면 이 가이드가 낡은 것이다. 소스가 우선한다.

##### Next Action

낡은 행은 같은 변경에서 고친다. 통제 의미가 다르면 해당 정책 owner에게 넘긴다.

##### Lifecycle Traceability

| Promoted owner | Audience outcome | Operating surface |
| --- | --- | --- |
| N/A — 이 가이드가 현재 구조 설명의 지속 owner이며 승격 대상 Spec이나 Task가 없다 | 운영자가 구조와 소유 문서를 찾는다 | k3d cluster, ArgoCD reconciliation, external services, ingress, telemetry |

## 적용과 확인

### 적용 방법

구조 변경을 검토하기 전에 지도를 읽고, 해당 행의 정책과 런북으로 이동한다.

### 확인 기준

링크와 문서 profile 검사는 정적 근거다. 도식이 live 상태와 같다는 증거는 아니다.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| cites | [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) |
| cites | [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md) |
| cites | [RUN-0001](../03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |

### 외부 근거

C4 model(https://c4model.com/)을 도식 구분의 참고로 썼다. 외부 자료는 권위를 주지 않는다.
