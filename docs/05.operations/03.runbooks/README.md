---
title: "05.operations/runbooks"
version: "1.0.2"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-11"
---
# 05.operations/runbooks

## 문서 개요

### 목적과 독자

이 README는 docs/05.operations/03.runbooks에서 현재 소유 문서를 찾는 작성자와 검토자를 안내한다. 이 컬렉션의 목적은 [Purpose](#purpose)에 기록한다.

### 책임과 적용 범위

platform은 docs/05.operations/03.runbooks의 탐색 경로를 유지한다. 소유 파일은 [Paths](#paths), 진입 방법은 [Usage](#usage)에 연결하며 개별 문서의 계약은 해당 정본이 소유한다.

## 내용 계약

### 입력과 전제

입력과 전제는 아래 역할별 본문의 해당 절에 기록한다.

### 본문과 규칙

#### Responsibility

##### Purpose

> 반복 가능한 운영 작업을 즉시 실행할 수 있는 체크리스트/절차 문서를 관리한다.

이 경로는 운영자가 장애 상황 또는 재구축 상황에서 바로 실행 가능한 절차를 제공한다.
정책 정의는 [policies](../02.policies/README.md), 가이드 설명은 [guides](../01.guides/README.md), 사고 분석은 [incidents](../04.incidents/README.md)에서 관리한다.

런북은 “정해진 순서로 실행하고, 증적을 남기고, 실패 시 복구하는 문서”다.
배경 설명과 온보딩은 [guides](../01.guides/README.md), 허용/금지/예외 기준은 [policies](../02.policies/README.md), 실제 사고 기록은 [incidents](../04.incidents/README.md)로 보낸다.

###### Collection Readers

이 README의 주요 독자:

- Operators
- Developers
- Documentation Writers

###### Inputs and Outputs

<a id="in-scope"></a>

**In Scope**

- 실행 순서 중심 체크리스트
- 검증 커맨드와 성공 기준
- 오류 시그니처 기반 트러블슈팅
- 안전한 롤백/복구 절차

<a id="out-of-scope"></a>

**Out of Scope**

- 정책 통제의 정의 자체
- 튜토리얼 중심 배경 설명
- 사고 원인 분석 보고서

##### Excluded Responsibilities

이 collection은 정책 통제의 정의 자체, 튜토리얼 중심 배경 설명, 사고 원인 분석 보고서를 소유하지 않는다. 정책 정의와 허용/금지/예외 기준은 policies에서, 가이드 설명과 배경·온보딩은 guides에서, 사고 분석과 실제 사고 기록은 incidents에서 관리한다.

#### Current Contents

##### Paths

###### 문서 인덱스

| Path | Purpose |
| --- | --- |
| [`./0001-argocd-platform-bootstrap-runbook.md`](./0001-argocd-platform-bootstrap-runbook.md) | 부트스트랩과 외부 서비스 endpoint 복구의 단일 owner |
| [`./0002-argocd-eso-vault-recovery-runbook.md`](./0002-argocd-eso-vault-recovery-runbook.md) | OpenBao sealed·auth drift 분류, ESO 복구, CoreDNS·gateway CA 재적용의 단일 owner |
| [`./0003-platform-expansion-bootstrap-runbook.md`](./0003-platform-expansion-bootstrap-runbook.md) | cert-manager/Istio/Kiali 부트스트랩 런북 |
| [`./0004-rollouts-notifications-headlamp-runbook.md`](./0004-rollouts-notifications-headlamp-runbook.md) | Rollouts/Notifications/Headlamp 운영·복구 런북 |
| [`./0007-kiali-observability-connectivity-runbook.md`](./0007-kiali-observability-connectivity-runbook.md) | Kiali 외부 route·Tempo·Grafana auth 진단 런북 |
| [`./0008-argocd-metrics-prometheus-runbook.md`](./0008-argocd-metrics-prometheus-runbook.md) | ArgoCD component 메트릭(in-cluster 수집) 진단 런북 |
| [`./0009-k8s-observability-runbook.md`](./0009-k8s-observability-runbook.md) | in-cluster Alloy 메트릭·로그·remote write·AppProject 진단 런북 |
| [`./0010-github-app-gitops-onboarding-runbook.md`](./0010-github-app-gitops-onboarding-runbook.md) | 앱 GitOps 온보딩·검증·복구 런북 |
| [`./0014-openbao-cluster-integration-runbook.md`](./0014-openbao-cluster-integration-runbook.md) | 클러스터 재구축(새 API 서버 CA) 등 OpenBao 연동 런북 |

##### Owners

| 필요 상황                                | 문서 유형     |
| ---------------------------------------- | ------------- |
| 명령 순서, 검증 기준, 복구 경로가 필요함 | Runbook       |
| 장애 시그니처를 보고 대응해야 함         | Runbook       |
| 정책의 허용/금지 기준을 확인해야 함      | Policy로 이동 |
| 작업 배경과 선행 지식을 익혀야 함        | Guide로 이동  |

#### Usage

##### Entry Points

1. 관련 Requirement/Policy를 먼저 확인해 계약값을 고정한다.
2. [runbook.template.md](../../99.templates/02.templates/05.operations/runbook.template.md)를 기반으로 작성한다.
3. 절차는 명령 실행 순서와 검증 기준을 함께 제시한다.
4. 실패 시 필요한 복구 확인과 증적을 적는다. 실행이 상태나 산출물을
   바꾸면 원복 조건과 절차를 적고, GitOps 재동기화는 해당 변경을 반영하는
   절차일 때 포함한다.
5. 정책 통제 기준은 런북에 복제하지 말고 [policies](../02.policies/README.md)로 연결한다.
6. 고위험 명령 예시는 [Operations Mutation Boundary](../README.md#operations-mutation-boundary)를 따른다.

###### Usage Instructions

이 영역은 운영자가 정해진 순서대로 실행할 절차가 필요할 때 사용한다.

1. 관련 Policy와 Requirement에서 허용 범위와 계약값을 확인한다.
2. Runbook의 `Trigger and Scope`와 `Preflight`를 확인한 뒤 `Steps`를 따라 실행한다.
3. 실행 후 `Verification`과 그 `Unverified Conditions`에 맞춰 증적을 남긴다.

###### Verification and Monitoring

- Runbook 문서 구조 검증은 [runbook.template.md](../../99.templates/02.templates/05.operations/runbook.template.md)와 `scripts/qa.py`를 기준으로 한다.
- 작업 증적은 명령 출력, GitOps diff, ArgoCD sync 상태, dashboard/log snapshot, CI 결과 중 해당 Runbook이 요구하는 항목으로 남긴다.

###### Incident and Recovery Links

- Policies: [05.operations/policies](../02.policies/README.md)
- Incident Records: [05.operations/incidents](../04.incidents/README.md)
- Postmortems: `../04.incidents/<year>/inc-####-<slug>/postmortem.md`

###### Relative Link Rules

이 README의 링크 기준 위치는 `docs/05.operations/03.runbooks/`다.

- 같은 폴더의 Runbook 문서는 `./`로 시작한다.
- sibling operations folder는 `../01.guides/`, `../02.policies/`, `../04.incidents/`로 연결한다.
- 운영 문서는 현재 지속 owner로 의미를 완결하며 `docs/02.architecture/`(임시 제품 설계)와 `docs/03.specs/`에 의미를 의존하지 않는다. upstream 요구는 `../../01.requirements/`로 연결한다.

###### Upstream and Downstream

- [05.operations/guides](../01.guides/README.md)
- [05.operations/policies](../02.policies/README.md)
- [05.operations/incidents](../04.incidents/README.md)

###### Policy and Templates

- [Operations Policy](../02.policies/0001-k8s-gitops-operations-policy.md)
- [Runbook Template](../../99.templates/02.templates/05.operations/runbook.template.md)
- [Collection Index README Form](../../99.templates/02.templates/93.common/readme-collection-index.template.md)

##### Checks

이 README는 상태 전환·승격·종료 규칙을 따로 정하지 않는다.

## 적용과 확인

### 적용 방법

아래 역할별 본문에 기록된 사용 조건과 절차를 적용한다.

### 확인 기준

아래 역할별 본문의 검증·확인 조건과 그 한계에 따른다.

## 관계와 출처

### 관련 문서

관련 문서와 정본 링크는 아래 역할별 본문에서 확인한다.

### 외부 근거

외부 근거가 사용된 경우 아래 역할별 본문의 출처와 적용 범위에서 확인한다.
