---
title: "00.workspace"
version: "2.0.0"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-30"
---
# 00.workspace

## 내용 계약

### 본문과 규칙

#### Responsibility

##### Purpose

> 사람과 에이전트가 함께 따르는 작업 시스템 기준(W 계층)과 현재 구현된 로컬 k3d GitOps 플랫폼 기준선 아키텍처의 정본 stage다.

`00.workspace/`는 이 저장소에서 일하는 방식(로컬 K8s 어휘, 작업 시스템 구조·결정, SDLC·문서·Git 절차, 품질·형식·승인 기준, 검증 환경, 유지보수)과 현재 구현 완료된 로컬 k8s 플랫폼 기준선 아키텍처(`WS-AD-0005`)를 소유한다. 책임 계층의 정의는 [SDLC 정책](./03.process/0001-sdlc.md#responsibility-layers)(`SDLC-R036`)과 `WS-ADR-0018`([02.architecture/](./02.architecture/))이 소유한다.

###### Inputs and Outputs

<a id="in-scope"></a>

**In Scope**

- K8s 로컬 어휘(`TERM-K8S-*`)와 프로젝트 범위 진입점
- 작업 시스템(`WS-AD-0001`~`0004`) 및 구현된 로컬 k3d GitOps 플랫폼(`WS-AD-0005`) 기준선 아키텍처와 작업 시스템 ADR(`WS-ADR-*`)
- SDLC, 문서 작성·수명주기, Git, 릴리스 준비 절차
- 품질·형식·승인 기준 및 CI/CD QA 안내
- 재현 가능한 로컬·독립 검토·선택형 검증 환경과 훅 인벤토리
- 참고 자료 유지보수 런북

<a id="out-of-scope"></a>

**Out of Scope**

- 제품 요구사항(`docs/01.requirements/`), 개별 제품 기술 결정(`docs/02.architecture/02.decisions/`) 및 운영 통제·런북(`docs/05.operations/`)
- 에이전트 실행 정책, 역할, 스킬 및 제공자 네이티브 설정
- 요청별 Spec·Plan·Task 및 실행 증거(`docs/03.specs/`)

##### Excluded Responsibilities

제품 요구는 [01.requirements/](../01.requirements/), 진행 중인 제품 변경의 임시 설계와 개별 제품 결정은 `docs/02.architecture/`, 제품 운영 통제·런북·운영자 소유 지도는 [05.operations/](../05.operations/)가 소유한다. 에이전트 실행 차이(A 계층)는 [.agents/](../../.agents/), 세 지원 제공자(Claude, Codex, Antigravity)의 네이티브 값은 `.claude/`, `.codex/`, `.agents/hooks.json`, `.agents/agents/`, [Antigravity 제공자 노트](../../.agents/providers/antigravity/provider.md)가, 문서 형식·프로필·양식은 [99.templates/](../99.templates/)가 소유한다. Gemini CLI는 대상이 아니다.

#### Current Contents

##### Paths

| Path | Purpose |
| --- | --- |
| [01.project/](./01.project/) | 범위·소유 정본(`SDLC-R036`, `REQ-0003`) 진입점과 K8s 로컬 용어 정본(`WS-PRJ-0001`) |
| [02.architecture/](./02.architecture/) | 워크스페이스(`WS-AD-0001`~`0004`)·구현된 k8s 플랫폼(`WS-AD-0005`) 기준선 AD와 작업 시스템 ADR(`WS-ADR-*`) |
| [03.process/](./03.process/) | SDLC·문서 작성·문서 수명주기·Git 정책과 main 릴리스 준비 런북(`WS-PRC-0005`) |
| [04.quality/](./04.quality/) | 품질·형식·승인 정책과 CI/CD QA 참고 가이드(`WS-QUA-0004`) |
| [05.environment/](./05.environment/) | 로컬 검증 환경(`WS-ENV-0001`), 독립 읽기 전용 검토(`WS-ENV-0002`), 선택형 k3d 검증 환경(`WS-ENV-0003`), 후크 인벤토리(`WS-ENV-0004`) |
| [06.maintenance/](./06.maintenance/) | 참고 자료 유지보수 런북(`WS-MNT-0001`) |
| [AGENTS.md](./AGENTS.md) | 이 stage에 적용되는 AI 에이전트 지시 |
| [CLAUDE.md](./CLAUDE.md) | Claude가 이 stage의 `AGENTS.md`를 불러오게 하는 한 줄 `@AGENTS.md` import |

##### Owners

###### Reader Route

| 찾는 것 | 먼저 볼 위치 | 판단 기준 |
| --- | --- | --- |
| 공통 작업·거버넌스 용어 | [Repository Vocabulary](../../.agents/knowledge/glossary.md) | 공통 의미 정본(`TERM-*`). K8s 로컬 용어는 [01.project/0001-glossary.md](./01.project/0001-glossary.md). |
| 변경 단계와 완료·검증 기준 | [SDLC 정책](./03.process/0001-sdlc.md), [품질 정책](./04.quality/0001-quality.md) | 단계는 SDLC, 완료·검증은 품질 정책, 실행 진입점은 [scripts README](../../scripts/README.md)가 소유한다. |
| 보호 행위와 승인 경계 | [04.quality/](./04.quality/) (`WS-QUA-0002`) | 에이전트 실행 직전 확인은 [agent safety execution](../../.agents/governance/approval-and-safety.md)이 소유한다. |
| 구현된 k8s 플랫폼 구조 | [WS-AD-0005](./02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) | 기준선 C4 도식·경계 정본. 운영자 소유 지도·절차는 [GDE-0005](../05.operations/01.guides/0005-local-gitops-platform.md)와 [05.operations/](../05.operations/). |

#### Usage

##### Entry Points

1. 일하는 방식 자체를 바꿀 때는 해당 정책을 개정하고 규칙 ID를 유지한다.
2. 하나의 규칙 ID는 한 문서만 소유한다. W와 A로 나뉜 `SAFE`·`GIT` 규칙의 소유는 [Stage 99 registry](../99.templates/registry.json)의 `policy_rule_ids`가 나열한다.
3. 새 분류 폴더는 실제 문서가 생길 때만 만든다.

###### Upstream and Downstream

- [Docs README](../README.md)
- [Requirements README](../01.requirements/README.md)
- Specs (`docs/03.specs/`, 열린 변경 패키지 전용)
- [Operations README](../05.operations/README.md)
- [Agents README](../../.agents/README.md)

###### Policy and Templates

- 문서 작성·수명주기 정책: [03.process/](./03.process/)
- [Templates README](../99.templates/README.md)

##### Checks

문서 상태 전이와 처분은 [03.process/](./03.process/)의 문서 수명주기 정책을 따른다.
