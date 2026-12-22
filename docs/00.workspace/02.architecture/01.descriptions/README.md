---
title: "00.workspace/02.architecture/01.descriptions"
version: "1.1.2"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-22"
---

# 00.workspace/02.architecture/01.descriptions

## 내용 계약

### 본문과 규칙

#### Responsibility

##### Purpose

> 작업 시스템 Architecture Description collection이다.

WS-AD-0001은 문서·역할·QA Registry, 도구, CI, 제공자 어댑터의 경계와 흐름, 상태와 신뢰 경계를 설명한다.

###### Inputs and Outputs

<a id="in-scope"></a>

**In Scope**

- 작업 시스템 AD

<a id="out-of-scope"></a>

**Out of Scope**

- 제품 AD(PROD-AD-0001, PROD-AD-0002, PROD-AD-0003)

##### Excluded Responsibilities

제품 AD는 `docs/02.architecture/01.descriptions/`가 소유한다.

#### Current Contents

##### Paths

| Path | Purpose |
| --- | --- |
| [`./0001-workspace-agent-governance-platform.md`](./0001-workspace-agent-governance-platform.md) | 작업 시스템(문서·에이전트·QA·전달) 구조와 신뢰 경계 |

##### Owners

이 collection은 분류 표를 따로 두지 않는다.

#### Usage

##### Entry Points

1. 새 AD는 `docs/99.templates/02.templates/00.workspace/ws-architecture-description.template.md`에서 시작한다.

###### Upstream and Downstream

- [Workspace architecture](../README.md)
- [Workspace decisions](../02.decisions/README.md)

###### Policy and Templates

- [Description form](../../../99.templates/02.templates/00.workspace/ws-architecture-description.template.md)

##### Checks

`WS-AD` 번호는 제품 `PROD-AD`와 따로 0001부터 매긴다.
