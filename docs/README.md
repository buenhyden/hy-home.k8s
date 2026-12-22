---
title: "docs: 프로젝트 문서 허브"
version: "1.0.1"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-22"
---
# docs: 프로젝트 문서 허브

## 문서 개요

### 목적과 독자

이 README는 docs에서 현재 소유 문서를 찾는 작성자와 검토자를 안내한다. 이 컬렉션의 목적은 [Purpose](#purpose)에 기록한다.

### 책임과 적용 범위

platform은 docs의 탐색 경로를 유지한다. 소유 파일은 [Paths](#paths), 진입 방법은 [Usage](#usage)에 연결하며 개별 문서의 계약은 해당 정본이 소유한다.

## 내용 계약

### 입력과 전제

입력과 전제는 아래 역할별 본문의 해당 절에 기록한다.

### 본문과 규칙

#### Responsibility

##### Purpose

요구사항, 구조적 결정, 변경 계약, 실행 증거와 운영 지식을 연결하는
`hy-home.k8s` 문서 진입점이다. 각 문서는 한 가지 목적의 정본을 가지며
README는 탐색을 돕고 별도의 정책·상태 목록을 만들지 않는다.

###### Inputs and Outputs

- 공통 Agent 거버넌스는 문서 stage 밖의 `.agents/`가 소유한다.
  정책·역할·스킬·SDLC를 관리하며 제공자 차이는 네이티브 영역에 둔다.
- Stage 01: 구현 독립적인 Requirement Package.
- Stage 02: 제품 구조와 선택을 다루는 임시 설계(Architecture Description과
  ADR). 확정된 제품 사실은 Stage 05가 소유한다.
- Stage 03: 변경별 Spec, Plan, 개별 Task와 실행 가능한 interface 계약.
- Stage 05: Guide, Operations Policy, Runbook, Incident와 Postmortem.
- Stage 90: 워크스페이스 Audit, 외부 Research, Data와 기타 참고 자료. 다른
  stage의 규칙이나 실행 권한을 덮어쓰지 않는다.
- Stage 98: 퇴역한 자료를 위한 historical archive. 검증 대상이 아니며
  활성 stage의 문서는 이 stage를 현재 owner처럼 라우팅하지 않는다.
- Stage 99: docs에서 사용하는 문서 profile, 경로, ID, lifecycle, schema와
  복사 가능한 template.

Stage 04는 사용하지 않는다. 모든 변경이 모든 stage의 새 문서를 요구하지는
않지만, 필요한 요구·결정·수용 기준·실행 증거는 서로 추적 가능해야 한다.

##### Excluded Responsibilities

이 README는 탐색을 돕을 뿐 별도의 정책·상태 목록을 만들지 않는다. 공통 Agent 거버넌스는 문서 stage 밖의 `.agents/`가 소유하고, Stage 90 자료는 다른 stage의 규칙이나 실행 권한을 덮어쓰지 않으며, Stage 98은 검증 대상이 아닌 historical archive라 활성 stage의 문서가 현재 owner처럼 라우팅하지 않는다. Stage 04는 사용하지 않으며, 정적 검증은 live cluster 변경 승인이나 실제 provider 실행 증거가 아니다.

#### Current Contents

##### Paths

| Path | Purpose |
| --- | --- |
| [00.workspace](00.workspace/README.md) | 사람과 에이전트 공통 작업 기준(W): 어휘, 작업 시스템 구조, 절차, 품질·승인, 유지보수 |
| [01.requirements](01.requirements/README.md) | 하나의 Package에 기능·비기능·interface 요구와 acceptance 통합 |
| [02.architecture](02.architecture/README.md) | 01.descriptions와 02.decisions |
| [03.specs](03.specs/README.md) | spec.md, plan.md, 01.tasks/tsk-####-slug.md |
| [05.operations](05.operations/README.md) | 운영 설명·통제·절차·사고 기록 |
| [90.references](90.references/README.md) | 출처와 시점이 명확한 Audit·Research·Data 참고 근거 |
| [98.archive](98.archive/README.md) | 검증하지 않는 historical archive. README와 공식 폐기 기록만 보관 |
| [99.templates](99.templates/README.md) | 유일한 문서 registry와 복사 가능한 template |
| [AGENTS.md](AGENTS.md) | `docs/` 전체에 적용되는 AI 에이전트용 지시. 사람은 각 README를 읽는다 |
| [CLAUDE.md](CLAUDE.md) | Claude가 이 폴더의 `AGENTS.md`를 불러오게 하는 한 줄 `@AGENTS.md` import |

`.agents/roles/registry.json`은 문서 registry와 별개로 역할 ID, 권한, handoff,
skill과 provider projection을 소유한다.

##### Owners

분류: 해당 없음 — 이 stage README는 하위 유형을 따로 나누지 않는다.

#### Usage

##### Entry Points

1. [작업 기준 stage](00.workspace/README.md)의 SDLC 흐름(`00.workspace/03.process/0001-sdlc.md`)으로 목적과 소유 stage를 정한다.
2. [Stage 99 안내](99.templates/README.md)와 registry에서 최종 경로의
   profile을 하나로 선택하고 해당 template을 읽는다.
3. profile이 정한 초기 상태·ID·section·relationship을 사용한다. 모든
   문서를 draft로 시작하거나 동일한 heading을 강요하지 않는다.
4. Requirement Package는 장기적 요구를, AD/ADR은 구조와 결정을, Spec은
   변경의 Technical Approach·Acceptance Contract·실패 조건을 소유한다.
   구현 순서·위험·검증·rollback은 Plan, 작업 결과는 개별 Task에 둔다.
5. 경로 또는 내용 변경 시 해당 README와 현재 cross-link를 함께 점검한다.
   ID는 재사용하지 않고 다른 문서에서는 전체 ID로 추적한다.
6. 문서 작성 정책(`00.workspace/03.process/0002-document-authoring.md`)과
   품질·증거 정책(`00.workspace/04.quality/0001-quality.md`)에 따라 검증하고
   현재 Task에 결과·제한·다음 담당자를 기록한다.

정적 검증은 live cluster 변경 승인이나 실제 provider 실행 증거가 아니다.

###### 문서 역할과 언어 계약

사람이 읽는 안내와 요약은 한국어를 우선하고, AI Agent가 실행 기준으로 삼는
정책·프롬프트·도구·검증 계약은 영어를 우선한다. 한 문서가 두 독자를 함께
상대하면 사람용 맥락은 한국어로, `AI Agent Requirements` 같은 에이전트용
요구사항 섹션은 영어로 작성한다.

실행 계약에 가까운 문서는 영어를 기본값으로 둔다. 공통 거버넌스, `spec.md`,
`plan.md`, 개별 Task는 계획·검증·handoff 증적이므로 영어로 작성한다. README와
운영 안내처럼 사람이 먼저 읽는 문서는 한국어로 두되, 그 안에 들어가는 AI Agent
실행 지시나 도구 계약은 영어로 분리한다.

###### Upstream and Downstream

- [Root README](../README.md)
- [Archive](98.archive/README.md)
- [Scripts](../scripts/README.md)

###### Policy and Templates

- [Governance Hub](../.agents/README.md)
- Document Lifecycle (`00.workspace/03.process/0003-document-lifecycle.md`)
- [Templates](99.templates/README.md)

##### Checks

1. 완료된 본문을 새 형식에 맞추려고 다시 쓰지 않는다. 더 이상 현재가 아닌
   문서는 문서 수명주기 정책(`00.workspace/03.process/0003-document-lifecycle.md`)의
   처분 전 확인을 거쳐 해당 stage를 떠난다. Git 이력만 남기는 처분은 확인된
   원본 `commit:path`에서 복구한다. Stage 98은 검증하지 않는 기록 보관소로,
   README와 공식 폐기 기록만 둔다. 현재 문서는 Archive 대신
   현재 owner를 링크한다.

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
