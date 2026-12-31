---
title: "00.workspace/02.architecture"
version: "2.1.0"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-31"
---

# 00.workspace/02.architecture

## 내용 계약

### 본문과 규칙

#### Responsibility

##### Purpose

> 작업 시스템(문서·에이전트·QA·전달 체계)과 현재 구현된 로컬 k3d GitOps 플랫폼의 기준선 구조(AD) 및 작업 시스템 지속 결정(ADR)을 보존하는 architecture 영역이다.

이 영역은 저장소의 작업 시스템(`WS-AD-0001`~`0004`)과 구현 완료된 로컬 k8s 플랫폼 기준선(`WS-AD-0005`)의 아키텍처 설명서, 그리고 작업 시스템의 지속 결정과 Stage 02 transfer 기준에 해당하는 구현된 제품 결정(`WS-ADR-*`)을 소유한다. 제공자별 네이티브 값은 `.claude/`, `.codex/`, `.agents/hooks.json`, `.agents/agents/`, `.agents/providers/antigravity/`가 소유한다. 아직 구현하지 않은 제품 설계와 결정(`PROD-AD-*`, `PROD-ADR-*`)은 Stage 02(`docs/02.architecture/`)가, 확정된 제품 운영 통제와 절차는 [Stage 05](../../05.operations/README.md)가 소유한다.

###### Inputs and Outputs

<a id="in-scope"></a>

**In Scope**

- 워크스페이스 작업 시스템 통합·서브시스템 기준선 AD (`WS-AD-0001`~`0004`)
- 구현 완료된 로컬 k3d GitOps 플랫폼 통합 기준선 AD (`WS-AD-0005`)
- 문서 계약, 에이전트 거버넌스, QA·CI, Git·릴리스, 처분에 관한 작업 시스템 ADR (`WS-ADR-*`)

<a id="out-of-scope"></a>

**Out of Scope**

- 아직 구현하지 않은 제품 설계와 결정 (`docs/02.architecture/`)
- 변경 한정 구현 계약·작업 증거 (`docs/03.specs/`)
- 운영 통제 정책·실행 런북 (`docs/05.operations/`)

##### Excluded Responsibilities

아직 구현하지 않은 제품 설계와 결정은 `docs/02.architecture/`, 변경별 구현 계약과 실행 증거는 `docs/03.specs/`, 운영 정책·런북은 [05.operations/](../../05.operations/)가 소유한다.

#### Current Contents

##### Paths

| Path | Purpose |
| --- | --- |
| [01.descriptions/](./01.descriptions/) | 워크스페이스 작업 시스템(`WS-AD-0001`~`0004`) 및 구현된 로컬 k8s 플랫폼(`WS-AD-0005`) 기준선 Architecture Descriptions |
| [02.decisions/](./02.decisions/) | 작업 시스템 Architecture Decision Records (`WS-ADR-*`) |
| [03.diagrams/](./03.diagrams/) | `docs/00.workspace/` 문서의 그림(SVG). 아래 다이어그램 표가 목록이다 |

**다이어그램**

`docs/00.workspace/`의 그림은 모두 `03.diagrams/`에 있다. 원본은 각 문서의 `DIAGRAM` 주석이고, 관리 규칙은 [`AUTHOR-R024`](../03.process/0002-document-authoring.md#diagrams)가 소유한다.

| id | 보여 주는 것 | type | 절 | 문서 |
| --- | --- | --- | --- | --- |
| `document-disposition-decision` | Document disposition decision | `process` | 상태 전이 및 승인 절차 | `docs/00.workspace/03.process/0003-document-lifecycle.md` |
| `git-change-delivery-flow` | Git change delivery flow | `process` | 상태 전이 및 승인 절차 | `docs/00.workspace/03.process/0004-git.md` |
| `hook-event-flow` | 후크가 차단하는 지점 | `process` | 러너(Runner) 및 시크릿 경계 | `docs/00.workspace/05.environment/0004-hook-inventory.md` |
| `platform-gitops-delivery-loop` | 매니페스트 변경과 배포 루프 | `process` | 실행·수명주기 관점 | `docs/00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md` |
| `platform-resource-topology` | 클러스터 리소스 연결망 | `architecture` | 구성 요소와 인터페이스 | `docs/00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md` |
| `protected-action-approval-flow` | Protected action approval flow | `process` | 단계별 검증 매트릭스 | `docs/00.workspace/04.quality/0002-approval-and-safety.md` |
| `release-publication-flow` | 릴리스 게시 흐름 | `process` | 상태 전이 및 승인 절차 | `docs/00.workspace/03.process/0005-main-release-preparation-runbook.md` |
| `sdlc-request-intake-flow` | Request intake flow | `process` | 규범 규칙 표 | `docs/00.workspace/03.process/0001-sdlc.md` |
| `sdlc-stage-flow` | SDLC stage flow | `process` | 상태 전이 및 승인 절차 | `docs/00.workspace/03.process/0001-sdlc.md` |
| `selective-cluster-run-flow` | 선택형 클러스터 실행 흐름 | `process` | 러너(Runner) 및 시크릿 경계 | `docs/00.workspace/05.environment/0003-selective-execution-environment.md` |

##### Owners

| 질문 | 위치 |
| --- | --- |
| 워크스페이스 작업 시스템 또는 구현된 k8s 플랫폼 기준선 구조는 어디서 보는가 | [01.descriptions/](./01.descriptions/) (`WS-AD-0001`~`0005`) |
| 일하는 방식(문서·에이전트·QA·CI·Git·릴리스·처분)의 지속 결정은 어디에 두는가 | [02.decisions/](./02.decisions/) (`WS-ADR-*`) |
| 개별 제품 플랫폼 기술 결정(k3d·Traefik·Istio·OpenBao·Rollouts 등)은 어디에 두는가 | 구현 전에는 `docs/02.architecture/02.decisions/` (`PROD-ADR-*`), 구현한 뒤에는 [Stage 02 transfer](../03.process/0003-document-lifecycle.md#stage-02-transfer)가 정한 문서 |
| 운영자 진입 지도·통제 정책·실행 런북은 어디에 두는가 | [docs/05.operations/](../../05.operations/) (`GDE-0005`, `POL-*`, `RUN-*`) |

#### Usage

##### Entry Points

1. 기준선 구조 설명은 [01.descriptions/](./01.descriptions/)에, 작업 시스템 결정은 [02.decisions/](./02.decisions/)에 둔다.
2. AD/ADR 형식과 상태는 워크스페이스 프로필(`workspace/architecture-description`, `workspace/architecture-decision`)을 따른다.

###### Upstream and Downstream

- [Workspace README](../README.md)
- Product architecture (`docs/02.architecture/`, 아직 구현하지 않은 설계)
- [05.operations](../../05.operations/README.md)

###### Policy and Templates

- [Description form](../../99.templates/02.templates/00.workspace/ws-architecture-description.template.md)
- [Decision form](../../99.templates/02.templates/00.workspace/ws-architecture-decision.template.md)

##### Checks

ADR·AD 번호는 `WS-AD`/`WS-ADR`와 `PROD-AD`/`PROD-ADR` 계열이 각각 `0001`부터 따로 매기며 재사용하지 않는다. 처분은 [문서 수명주기 정책](../03.process/0003-document-lifecycle.md)을 따른다.
