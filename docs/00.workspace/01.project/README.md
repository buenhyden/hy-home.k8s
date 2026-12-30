---
title: "00.workspace/01.project"
version: "1.1.3"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-30"
---

# 00.workspace/01.project

## 내용 계약

### 본문과 규칙

#### Responsibility

##### Purpose

> 작업 시스템의 범위, 소유, K8s 로컬 어휘의 진입점이다.

이 폴더는 K8s 환경에 한정된 용어(`TERM-K8S-*`)의 정본을 둔다. 공통 작업·거버넌스 용어는 [공통 용어집](../../../.agents/knowledge/glossary.md)이 소유한다. 작업 시스템의 범위와 책임 계층(W·P·R·C·A·I·T)은 [SDLC 정책](../03.process/0001-sdlc.md#responsibility-layers)(`SDLC-R036`)이, 장기 요구는 [REQ-0003](../../01.requirements/0003-workspace-agent-governance-platform.md)이 소유하며 여기서는 그 정본으로 연결한다.

###### Inputs and Outputs

<a id="in-scope"></a>

**In Scope**

- K8s 로컬 어휘와 각 용어의 구조·운영 owner
- 범위·소유 정의로 가는 경로

<a id="out-of-scope"></a>

**Out of Scope**

- 규칙 본문(각 정책이 소유)
- 제품 요구(Stage 01 제품 요구 문서)

##### Excluded Responsibilities

이 폴더는 규칙을 서술하지 않는다. 규칙은 [03.process/](../03.process/)와 [04.quality/](../04.quality/) 정책이, 에이전트 실행 차이는 [.agents/](../../../.agents/)가 소유한다.

#### Current Contents

##### Paths

| Path | Purpose |
| --- | --- |
| [0001-glossary.md](./0001-glossary.md) | `WS-PRJ-0001` — K8s 로컬 용어의 의미, `TERM-K8S-*` ID, 소유자와 계약 판본 |
| [공통 용어집](../../../.agents/knowledge/glossary.md) | 공유 작업·거버넌스 용어의 의미 정본 |

##### Owners

| 찾는 것 | 정본 |
| --- | --- |
| 책임 계층과 범위 | [SDLC 정책 (`SDLC-R036`)](../03.process/0001-sdlc.md#responsibility-layers) |
| 작업 시스템의 장기 요구 | [REQ-0003](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| K8s 로컬 용어의 뜻 | [0001-glossary.md](./0001-glossary.md) |
| 공통 작업·거버넌스 용어의 뜻 | [공통 용어집](../../../.agents/knowledge/glossary.md) |

#### Usage

##### Entry Points

1. 로컬 용어를 추가·변경할 때는 `TERM-K8S-*` ID를 재발급하지 않고 계약 판본을 갱신한다. 공통 용어 변경은 [공통 용어집](../../../.agents/knowledge/glossary.md)에서 수행한다.
2. 양식은 [ws-glossary.template.md](../../99.templates/02.templates/00.workspace/ws-glossary.template.md)를 따른다.

###### Upstream and Downstream

- [Workspace README](../README.md)
- [Requirements README](../../01.requirements/README.md)

###### Policy and Templates

- [Glossary form](../../99.templates/02.templates/00.workspace/ws-glossary.template.md)

##### Checks

knowledge 검사([validate-knowledge-surface.py](../../../scripts/validate-knowledge-surface.py))가 공통·로컬 glossary의 `TERM` 중복, owner 누락, 정책 본문 복제를 검사한다.
