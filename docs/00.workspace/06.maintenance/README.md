---
title: "00.workspace/06.maintenance"
version: "1.0.4"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-22"
---

# 00.workspace/06.maintenance

## 내용 계약

### 본문과 규칙

#### Responsibility

##### Purpose

> 작업 시스템의 반복 유지보수·진단·복구 절차 collection이다.

###### Inputs and Outputs

<a id="in-scope"></a>

**In Scope**

- 참고 자료(Stage 90) 유지보수 Runbook

<a id="out-of-scope"></a>

**Out of Scope**

- 제품 운영 Runbook(`docs/05.operations/03.runbooks/`)

##### Excluded Responsibilities

제품 운영 절차는 Stage 05가 소유한다. 이 stage의 영속 workspace 규칙, 임시 제품 설계와 지속하는 docs05 owner의 관계는 [Workspace README](../README.md#excluded-responsibilities)를 따르며 이 목록은 그 규칙을 복제하지 않는다. 세 번째 지원 제공자 Antigravity의 capability는 별도로 확인하며, Gemini CLI는 대상이 아니다.

#### Current Contents

##### Paths

| Path | Purpose |
| --- | --- |
| [`./0001-reference-maintenance-runbook.md`](./0001-reference-maintenance-runbook.md) | Stage 90 Audit/Data/Research pack 유지보수 |

##### Owners

이 collection은 분류 표를 따로 두지 않는다.

#### Usage

##### Entry Points

1. 새 Runbook은 `docs/99.templates/02.templates/00.workspace/ws-maintenance-guide.template.md`에서 시작한다.

###### Upstream and Downstream

- [Workspace README](../README.md)
- [References README](../../90.references/README.md)

###### Policy and Templates

- [Maintenance guide form](../../99.templates/02.templates/00.workspace/ws-maintenance-guide.template.md)

##### Checks

`WS-MNT` 번호는 제품 Runbook 계열과 따로 0001부터 매긴다.
