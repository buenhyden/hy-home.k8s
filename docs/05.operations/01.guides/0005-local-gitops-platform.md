---
title: "로컬 GitOps 플랫폼 구조 가이드"
version: "2.1.0"
type: "operation/guide"
status: "active"
owner: "platform"
updated: "2026-12-30"
artifact_id: "GDE-0005"
---

# 로컬 GitOps 플랫폼 구조 가이드

## 문서 개요

### 목적과 독자

이 가이드는 로컬 k3d GitOps 플랫폼을 운영하는 운영자와 변경 검토자가 어떤 영역이 어느 실행 소스·정책·런북의 소유인지 한 번에 찾도록 돕는 운영자 진입 지도다. 시스템 컨텍스트·컨테이너·배포 토폴로지 도식과 요구사항 추적성의 정본은 [WS-AD-0005 로컬 k3d GitOps 플랫폼 아키텍처](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)가 소유한다.

### 책임과 적용 범위

platform은 이 소유 지도를 유지한다. 아키텍처 도식과 경계는 [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md), 통제 기준은 [정책](../02.policies/README.md), 실행 절차는 [런북](../03.runbooks/README.md), 정확한 값과 버전은 아래 지도의 실행 소스가 소유한다. 이 가이드는 아키텍처 도식·정책·절차를 복사하지 않으며 실행 권한도 주지 않는다.

## 내용 계약

### 입력과 전제

입력은 `gitops/`, `infrastructure/`의 현재 manifest, [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md), [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md)다. 이 지도는 선언된 소유 관계이며 live 클러스터 상태, 외부 서비스 가용성, secret 준비 상태를 증명하지 않는다.

### 본문과 규칙

#### Purpose

##### Audience

독자는 platform 운영자와 변경 검토자다. 독자는 Kubernetes, Argo CD, Git 기반 배포의 기본 개념을 안다고 가정한다.

##### Outcome

독자는 변경하려는 플랫폼 영역의 실행 소스, 아키텍처 기준선, 통제 정책, 실행 런북을 한 표에서 찾을 수 있다. 분류는 explanation(운영 진입 지도)이다.

###### Boundaries

다루는 것은 영역별 실행 소스·정책·런북 소유 지도다. 다루지 않는 것은 C4 아키텍처 도식([WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)), 통제 기준(정책), 설치·복구 절차(런북), 정확한 버전과 주소 값(실행 소스), 제품 요구([REQ-0001](../../01.requirements/0001-argo-rollouts-progressive-delivery.md)·[REQ-0002](../../01.requirements/0002-argo-notifications-slack.md)·[REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md))다. K8s에 LLM Wiki나 DB 서비스를 두지 않으며, Wiki 읽기 계약은 REQ-0004-IF-0002가 소유한다.

#### Prerequisites

##### Environment

별도 실행 환경이 필요 없다. 전체 C4 도식과 배포 매핑은 [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)에서 확인한다.

##### Authority

이 문서는 읽기와 이해를 위한 것이다. live 변경은 [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md#exceptions)과 [승인 및 안전 정책](../../00.workspace/04.quality/0002-approval-and-safety.md)을 따른다.

#### Procedure

##### Steps

###### 1. 아키텍처 기준선 확인

전체 C4 System context, Container(`C1`~`C10`), Deployment 토폴로지 매핑 및 인터페이스 계약은 중복을 피하기 위해 [WS-AD-0005 로컬 k3d GitOps 플랫폼 아키텍처](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)에서 직접 확인한다.

요청이 Pod에 닿는 경로와 변경이 클러스터에 반영되는 순서는 같은 문서의 "클러스터 리소스 연결망"과 "매니페스트 변경과 배포 루프" 도식에서 본다.

###### 2. 영역별 소유 지도 (Ownership map)

| Boundary | Source of exact values | Policy owner | Runbook owner |
| --- | --- | --- | --- |
| Reconciliation, AppProjects, source revision | [cluster declarations](../../../gitops/clusters/local/), [platform Applications](../../../gitops/apps/root/) | [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md) | [RUN-0001](../03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |
| Network, pool, host and browser entry | [k3d config](../../../infrastructure/k3d/k3d-cluster.yaml), [MetalLB pool](../../../infrastructure/ipaddresspool.yaml), [apex redirects](../../../gitops/platform/ingress-routes/) | [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md) | [RUN-0001](../03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |
| Pod Security labels | [namespace declarations](../../../gitops/platform/namespaces/) | [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md) | [RUN-0001](../03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |
| Secrets (OpenBao, ESO) | [ESO configuration](../../../gitops/platform/eso/) | [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md) | [RUN-0002](../03.runbooks/0002-argocd-eso-vault-recovery-runbook.md), [RUN-0011](../03.runbooks/0011-openbao-cluster-integration-runbook.md) |
| External data services | [external services](../../../gitops/platform/external-services/) | [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md) | [RUN-0001](../03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |
| Certificates, mesh, Kiali | [cert-manager](../../../gitops/platform/cert-manager/), [Istio Applications](../../../gitops/apps/root/platform-istiod-app.yaml), [Kiali](../../../gitops/platform/kiali/) | [POL-0002](../02.policies/0002-service-mesh-cert-manager-policy.md) | [RUN-0003](../03.runbooks/0003-platform-expansion-bootstrap-runbook.md), [RUN-0005](../03.runbooks/0005-kiali-observability-connectivity-runbook.md) |
| Rollouts, notifications, Headlamp | [Rollouts Application](../../../gitops/apps/root/platform-rollouts-app.yaml), [Headlamp](../../../gitops/platform/headlamp/) | [POL-0003](../02.policies/0003-rollouts-notifications-headlamp-policy.md) | [RUN-0004](../03.runbooks/0004-rollouts-notifications-headlamp-runbook.md) |
| Telemetry | [monitoring](../../../gitops/platform/monitoring/) | [POL-0004](../02.policies/0004-observability-platform-operations-policy.md) | [RUN-0007](../03.runbooks/0007-k8s-observability-runbook.md), [RUN-0006](../03.runbooks/0006-argocd-metrics-prometheus-runbook.md) |
| Workload onboarding | [workloads](../../../gitops/workloads/) | [POL-0005](../02.policies/0005-app-gitops-onboarding-policy.md) | [RUN-0008](../03.runbooks/0008-github-app-gitops-onboarding-runbook.md) |
| Wiki read contract | tracked files at one fixed `main` commit | [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) | not applicable (no K8s Wiki) |

##### Expected Results

독자는 변경하려는 대상의 소스, 정책, 런북을 한 행에서 찾고, 상세 토폴로지는 [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)로 이동한다. 정확한 버전은 Application manifest의 `targetRevision`, `infrastructure/`의 bootstrap·설정 파일, workload manifest의 image에서 읽고 이 문서에서 읽지 않는다.

#### Troubleshooting

##### Symptoms

지도의 소스와 실제 manifest가 다르면 이 가이드가 낡은 것이다. 소스가 우선한다.

##### Next Action

낡은 행은 같은 변경에서 고친다. 아키텍처 경계 변경은 [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)로, 통제 의미 변경은 해당 정책 owner에게 넘긴다.

##### Lifecycle Traceability

| Promoted owner | Audience outcome | Operating surface |
| --- | --- | --- |
| N/A — 이 가이드가 운영자 진입·소유 지도의 지속 owner이며 아키텍처 정본은 `WS-AD-0005`가 소유한다 | 운영자가 구조 기준선과 소유 문서를 찾는다 | k3d cluster, Argo CD reconciliation, external services, ingress, telemetry |

## 적용과 확인

### 적용 방법

구조 변경을 검토하기 전에 지도를 읽고, 아키텍처 기준선([WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md))과 해당 행의 정책·런북으로 이동한다.

### 확인 기준

링크와 문서 profile 검사는 정적 근거다. 지도가 live 상태와 같다는 증거는 아니다.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| cites | [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) |
| cites | [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) |
| cites | [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md) |
| cites | [RUN-0001](../03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |

### 외부 근거

외부 자료는 권위를 주지 않으며, 도식 모델 출처는 [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)가 소유한다.
