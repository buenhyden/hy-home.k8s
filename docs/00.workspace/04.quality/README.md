---
title: "00.workspace/04.quality"
version: "1.0.3"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-30"
---

# 00.workspace/04.quality

## 내용 계약

### 본문과 규칙

#### Responsibility

##### Purpose

> 품질·형식·수용·검토와 보호 행위·승인 기준 collection이다.

###### Inputs and Outputs

<a id="in-scope"></a>

**In Scope**

- 품질과 완료 기준, 검토 등급과 재검토 조건
- 형식·lint 기준
- 보호 행위와 승인 의미(W 범위 SAFE 규칙)
- CI/CD QA 안내(WS-QUA-0004)

<a id="out-of-scope"></a>

**Out of Scope**

- 에이전트의 실행 직전 확인·위임·권한 집행(`.agents/governance/approval-and-safety.md`)

##### Excluded Responsibilities

검사 구현은 `scripts/`와 `.github/workflows/`, 에이전트 실행 차이는 `.agents/governance/`가 소유한다.

#### Current Contents

##### Paths

| Path | Purpose |
| --- | --- |
| [0001-quality.md](./0001-quality.md) | WS-QUA-0001: 품질·검증·완료·인계 기준 |
| [0002-approval-and-safety.md](./0002-approval-and-safety.md) | WS-QUA-0002: 보호 행위와 승인(SAFE W 규칙) |
| [0003-formatting-and-linting.md](./0003-formatting-and-linting.md) | WS-QUA-0003: 형식·lint 기준 |
| [0004-ci-cd-qa-reference-guide.md](./0004-ci-cd-qa-reference-guide.md) | WS-QUA-0004: 로컬·호스팅 QA 경계와 증적 해석 안내 |
| [assets/](./assets/) | 본문 도식의 SVG. 원본은 각 문서의 `DIAGRAM` 주석이고 관리 규칙은 `AUTHOR-R024`가 소유한다 |

##### Owners

`SAFE-R011`, `R012`, `R017`~`R019`는 [agent safety execution policy](../../../.agents/governance/approval-and-safety.md)가 소유한다.

#### Usage

##### Entry Points

1. 검사 의무는 [품질 정책](./0001-quality.md)과 [검증 레지스트리](../../../scripts/validation/registry.json)가 소유하며 `WS-QUA-0004`는 그 안내만 한다.

###### Upstream and Downstream

- [Workspace README](../README.md)
- [Process](../03.process/README.md)

###### Policy and Templates

- [Quality standard form](../../99.templates/02.templates/00.workspace/ws-quality-standard.template.md)

##### Checks

정책 변경은 governance 문서 변경으로 선택되는 검사를 따른다.
