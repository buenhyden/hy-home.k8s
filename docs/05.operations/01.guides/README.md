---
title: "05.operations/guides"
version: "1.1.0"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-11"
---
# 05.operations/guides

## 문서 개요

### 목적과 독자

이 README는 docs/05.operations/01.guides에서 현재 소유 문서를 찾는 작성자와 검토자를 안내한다. 이 컬렉션의 목적은 [Purpose](#purpose)에 기록한다.

### 책임과 적용 범위

platform은 docs/05.operations/01.guides의 탐색 경로를 유지한다. 소유 파일은 [Paths](#paths), 진입 방법은 [Usage](#usage)에 연결하며 개별 문서의 계약은 해당 정본이 소유한다.

## 내용 계약

### 입력과 전제

입력과 전제는 아래 역할별 본문의 해당 절에 기록한다.

### 본문과 규칙

#### Responsibility

##### Purpose

> 운영자와 개발자가 k3d/GitOps 작업을 이해하고 재현할 수 있도록 how-to 중심 가이드를 관리한다.

이 경로는 안정 상태의 사용법, 온보딩 흐름, 배경 설명을 제공한다.
정책 통제 기준은 [policies](../02.policies/README.md), 즉시 실행할 복구 절차는 [runbooks](../03.runbooks/README.md), 실제 사고 기록은 [incidents](../04.incidents/README.md)에서 관리한다.

###### Collection Readers

이 README의 주요 독자:

- Developers
- Operators
- Documentation Writers

###### Inputs and Outputs

<a id="in-scope"></a>

**In Scope**

- 온보딩/이해 중심 가이드
- 선행 조건과 점검 명령
- 공통 실패 패턴 및 회피 방법
- Requirement/Policy/Runbook 교차 링크

<a id="out-of-scope"></a>

**Out of Scope**

- 정책 통제 기준 정의
- 실시간 장애 대응 절차
- 사후 사고 분석 보고서

##### Excluded Responsibilities

이 collection은 정책 통제 기준 정의, 실시간 장애 대응 절차, 사후 사고 분석 보고서를 소유하지 않는다. 정책 통제 기준은 policies, 즉시 실행할 복구 절차는 runbooks, 실제 사고 기록은 incidents에서 관리한다.

#### Current Contents

##### Paths

###### 문서 인덱스

| Path | Purpose |
| --- | --- |
| [0014-local-gitops-platform.md](./0014-local-gitops-platform.md) | 현재 C4 context, container, deployment 설명과 정책·런북·소스 소유 지도 |

##### Owners

| 필요 상황                                        | 문서 유형        |
| ------------------------------------------------ | ---------------- |
| 작업 배경과 선행 조건을 이해해야 함              | Guide            |
| 실행 순서보다 개념, 설정 방법, 주의사항이 중요함 | Guide            |
| 실패 상황에서 바로 따라 할 체크리스트가 필요함   | Runbook으로 이동 |
| 허용/금지/예외 기준을 확인해야 함                | Policy로 이동    |

#### Usage

##### Entry Points

1. 현재 플랫폼 구조는 [로컬 GitOps 플랫폼 구조 가이드](./0014-local-gitops-platform.md), 운영 통제와 절차는 관련 Policy/Runbook에서 확인한다.
2. 새 가이드 추가/수정 시 [guide.template.md](../../99.templates/02.templates/05.operations/guide.template.md)를 기반으로 작성한다.
3. 실행 명령은 복붙 가능한 형태로 유지하고, 시크릿 값은 절대 직접 기재하지 않는다.
4. 문서를 추가하거나 제거할 때 이 README의 문서 인덱스를 함께 갱신한다. 상태와 수정일은 각 문서의 frontmatter가 소유한다.
5. 명령 순서, 롤백, 복구가 핵심이면 가이드에 복제하지 말고 [runbooks](../03.runbooks/README.md)에 둔다.
6. 허용/금지/예외 승인 기준은 가이드가 아니라 [policies](../02.policies/README.md)에 둔다.

###### Documentation Standards

이 영역의 가이드는 안정 상태의 사용법과 이해를 돕는 문서로 유지한다.

- 모든 Guide 문서는 [guide.template.md](../../99.templates/02.templates/05.operations/guide.template.md)의 frontmatter와 필수 섹션을 유지한다.
- 기존 Spec, Policy, Runbook이 소유하는 계약을 중복 정의하지 않고 상대 링크로 연결한다.
- 실행 예시는 재현 가능한 형태로 작성하고, 고위험 명령 경계는 [Operations Mutation Boundary](../README.md#operations-mutation-boundary)를 따른다.

###### Traceability Rules

Guide 문서는 가능한 경우 다음 문서와 연결되어야 한다.

- upstream 요구사항: Requirement (제품 구조 설명은 이 collection의 가이드가 소유한다)
- sibling 운영 문서: 관련 Policy, Runbook, Incident 경로
- 하위 실행 증적: Task 또는 validation guide

###### Relative Link Rules

이 README의 링크 기준 위치는 `docs/05.operations/01.guides/`다.

- 같은 폴더의 Guide 문서는 `./`로 시작한다.
- sibling operations folder는 `../02.policies/`, `../03.runbooks/`, `../04.incidents/`로 연결한다.
- 운영 문서는 현재 지속 owner로 의미를 완결하며 `docs/02.architecture/`(임시 제품 설계)와 `docs/03.specs/`에 의미를 의존하지 않는다. upstream 요구는 `../../01.requirements/`로 연결한다.

###### Upstream and Downstream

- [Agent Governance Hub](../../../.agents/README.md)
- [05.operations/policies](../02.policies/README.md)
- [05.operations/runbooks](../03.runbooks/README.md)
- [05.operations/incidents](../04.incidents/README.md)
- [Requirement](../../01.requirements/0004-current-local-gitops-platform.md)

###### Policy and Templates

- [Guide Template](../../99.templates/02.templates/05.operations/guide.template.md)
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
