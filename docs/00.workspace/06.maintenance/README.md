---
title: "00.workspace/06.maintenance"
version: "1.0.3"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-15"
---

# 00.workspace/06.maintenance

## 문서 개요

### 목적과 독자

이 README는 docs/00.workspace/06.maintenance에서 현재 소유 문서를 찾는 작성자와 검토자를 안내한다. 이 컬렉션의 목적은 [Purpose](#purpose)에 기록한다.

### 책임과 적용 범위

platform은 docs/00.workspace/06.maintenance의 탐색 경로를 유지한다. 소유 파일은 [Paths](#paths), 진입 방법은 [Usage](#usage)에 연결하며 개별 문서의 계약은 해당 정본이 소유한다.

## 내용 계약

### 입력과 전제

입력과 전제는 아래 역할별 본문의 해당 절에 기록한다.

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
