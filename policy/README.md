---
title: "policy"
version: "1.0.2"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-22"
---
# policy

## 문서 개요

### 목적과 독자

이 README는 policy의 사용·연결·검사 위치를 찾는 운영자와 기여자를 안내한다. 현재 역할은 [Service](#service)와 [Usage](#usage)에 기록한다.

### 책임과 적용 범위

platform은 policy의 진입 경로를 유지한다. 이 경로의 파일과 경계는 [Purpose](#purpose), 사용 조건은 [Usage](#usage), 검사는 [Checks](#checks)가 설명한다.

## 내용 계약

### 입력과 전제

입력과 전제는 아래 역할별 본문의 해당 절에 기록한다.

### 본문과 규칙


#### Service

##### Purpose

`policy/`는 Kubernetes 매니페스트에 적용되는 **선언형 정책 규칙**의 소유
경로다. 규칙은 Rego로 작성되어 Conftest로 평가된다. Conftest는 선택 도구가
아니라 필수 도구이며, 없으면 `policy-gates`는 통과가 아니라 실패한다. 같은
규칙의 두 번째 구현은 존재하지 않는다.

이 폴더는 정책 *규칙*을 소유하고, 정책이 언제 어떤 레인에서 실행되는지는
`scripts/validation/registry.json`이 소유한다.

| Path | Purpose |
| --- | --- |
| [conftest/](./conftest/) | `package main`의 deny 규칙 본문(kubernetes.rego)과 각 규칙이 여전히 발화하는지 증명하는 Rego 테스트(kubernetes_test.rego) |
| [AGENTS.md](./AGENTS.md) | 이 폴더의 에이전트 지시. 정책 규칙이 아니다. |

현재 강제되는 규칙:

| 대상 | 거부 조건 |
| --- | --- |
| `v1/Secret` | 평문 Secret 매니페스트 |
| `Application` | `syncOptions`에 `CreateNamespace=true` |
| `ApplicationSet` | 템플릿 `syncOptions`에 `CreateNamespace=true` |
| `AppProject` | `clusterResourceWhitelist`의 group 또는 kind 와일드카드 |
| `AppProject` | `namespaceResourceWhitelist`의 group 또는 kind 와일드카드 |
| 컨테이너 이미지 | `containers`, `initContainers`, `ephemeralContainers`의 빈/비문자열 `image`, `latest` 태그, 또는 명시적 태그·`@sha256:` digest 미지정 |
| `NetworkPolicy` | 은퇴한 PG HA 포트(`15432`, `15433`) 직접·범위 허용 또는 클러스터 외부 전 포트/프로토콜 전체 개방 |
| `AnalysisTemplate` | 메트릭 `count` 누락 또는 `successCondition`/`failureCondition`의 문자열 리터럴 비교 |

- [GitOps](../gitops/README.md)
- [Infrastructure](../infrastructure/README.md)
- [Scripts](../scripts/README.md)

###### Audience

- Platform maintainers
- Security reviewers
- Quality engineers

##### Interfaces

- [Quality Policy](../docs/00.workspace/04.quality/0001-quality.md)

###### Security Boundary

이 문서에는 secret, credential, 권한 경계만을 다루는 별도 내용이 없으며, 평문 Secret과 와일드카드 AppProject 권한을 거부하는 규칙은 Purpose의 규칙 표에 적혀 있다.

#### Usage

##### Prerequisites

- 규칙 본문은 이 폴더가 소유한다. 같은 판정을 다른 검증기에 중복 구현하지 않는다.
- `scripts/validate-policy-gates.sh`는 Conftest 실행만 소유하고 규칙은 소유하지
  않는다. Conftest를 찾지 못하면 fail closed 한다.
- 규칙을 추가하면 `kubernetes_test.rego`에 발화 사례와 비발화 사례를 함께
  추가한다. 규칙이 조용히 매칭을 멈추는 것은 커버리지 손실이다.
- 정책 위반 예외는 규칙을 끄는 방식이 아니라 매니페스트를 고치는 방식으로 해소한다.
- `infrastructure/vault/policies/`의 Vault 정책은 이 폴더와 다른 소유자다.
  그것은 외부 Vault 서버가 평가하는 HCL 인가 정책이고, 여기의 규칙은
  Conftest가 Kubernetes 매니페스트에 평가하는 Rego다. 시스템, 언어, 평가기,
  변경 이유가 모두 달라 한 폴더로 합치지 않는다. Vault 정책 경로의 계약은
  `scripts/validate-vault-eso-contracts.py`와 QA 실행 레지스트리가 소유한다.

###### Scope

<a id="in-scope"></a>
**In Scope**

- 추적된 Kubernetes/ArgoCD 매니페스트에 대한 deny 규칙
- 평문 Secret, 와일드카드 AppProject 권한, `CreateNamespace=true`, 컨테이너(`containers`·`initContainers`·`ephemeralContainers`)의 빈 이미지·명시적 태그/digest 누락·`latest` 이미지 태그 금지

<a id="out-of-scope"></a>
**Out of Scope**

- 매니페스트 구조·필드 계약 — `k8s-manifests`, `gitops-structure` 검증기 소유
- 비밀값 탐지와 baseline — `scripts/check-secret-handling.sh` 소유
- live 클러스터 admission 제어. 이 규칙은 저장소 정적 검사이며 런타임 admission을 대체하지 않는다

##### Selected Start

- 규칙을 추가할 때는 위반 사례로 실패를 먼저 재현하고, 규칙 추가 후 통과를
  확인한다.
- Conftest는 시스템 경로 또는 `~/.local/bin/conftest`에서 해석된다. 검증 러너가
  경로를 확인해 전달한다.
- binary가 없으면 CI와 같은 release(`v0.69.0`)의 공식 image를 digest로 고정해 Docker로
  실행한다. network 없이, 저장소를 read-only로 mount한다. binary도 Docker daemon도
  없으면 검사는 SKIP이 아니라 FAIL이다.
- 규칙 변경은 GitOps 매니페스트 전체에 영향을 주므로 변경 전 영향 범위를 확인한다.

#### Checks

##### Readiness

| 검증기 | 확인 대상 |
| --- | --- |
| `policy-gates` | 규칙 자체의 Rego 테스트와 추적된 YAML 전체의 Conftest 평가 |
| `repository-quality` | 저장소 전역 품질 규칙 |

실행:

```bash
bash scripts/validate-policy-gates.sh .
"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick
```

PASS는 저장소 정적 증적이다. 클러스터에 실제로 admission 정책이 적용되어 있는지는
증명하지 않는다.

##### Failure Handling

이 문서는 운영 관측과 복구만을 다루는 내용을 따로 두지 않는다. 그런 내용을 두게 되면 여기에 적는다.

###### Runbook Links

이 문서는 runbook이나 운영 가이드 링크를 따로 두지 않는다. 연결할 운영 문서가 생기면 여기에 연결한다.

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
