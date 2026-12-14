---
title: "00.workspace/02.architecture/02.decisions"
version: "1.1.0"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-15"
---

# 00.workspace/02.architecture/02.decisions

## 문서 개요

### 목적과 독자

이 README는 docs/00.workspace/02.architecture/02.decisions에서 현재 소유 문서를 찾는 작성자와 검토자를 안내한다. 이 컬렉션의 목적은 [Purpose](#purpose)에 기록한다.

### 책임과 적용 범위

platform은 docs/00.workspace/02.architecture/02.decisions의 탐색 경로를 유지한다. 소유 파일은 [Paths](#paths), 진입 방법은 [Usage](#usage)에 연결하며 개별 문서의 계약은 해당 정본이 소유한다.

## 내용 계약

### 입력과 전제

입력과 전제는 아래 역할별 본문의 해당 절에 기록한다.

### 본문과 규칙

#### Responsibility

##### Purpose

> 작업 시스템 ADR collection이다.

문서 계약, 에이전트 거버넌스, QA·CI, Git·릴리스, 문서 처분, 작업 잔여 원장에 관한 결정을 보존한다. 각 ADR의 승인·대체 상태는 해당 문서의 frontmatter가 소유한다.

###### Inputs and Outputs

<a id="in-scope"></a>

**In Scope**

- 일하는 방식에 관한 결정 1건씩의 ADR

<a id="out-of-scope"></a>

**Out of Scope**

- 제품 플랫폼 결정(`docs/02.architecture/02.decisions/`)

##### Excluded Responsibilities

제품 결정과 상세 구현·운영 절차는 이 collection이 소유하지 않는다.

#### Current Contents

##### Paths

| Path | Purpose |
| --- | --- |
| [`./0001-authority-first-sdlc-and-agent-governance-convergence.md`](./0001-authority-first-sdlc-and-agent-governance-convergence.md) | Authority-first SDLC document, agent governance, Archive, template, and script convergence decision |
| [`./0002-current-corpus-retention-and-validation-ownership.md`](./0002-current-corpus-retention-and-validation-ownership.md) | Current corpus retention, package-local execution lineage, and validation routing ownership decision |
| [`./0003-common-document-contract-v9.md`](./0003-common-document-contract-v9.md) | Adopted WORKSPACE-DOCUMENT-CORE 1.1.0 shared contract, local profile adapters and governed router envelope decision |
| [`./0004-common-knowledge-and-prompt-surfaces.md`](./0004-common-knowledge-and-prompt-surfaces.md) | Common knowledge and prompt surface adoption |
| [`./0005-agent-contract-and-resource-ownership.md`](./0005-agent-contract-and-resource-ownership.md) | Agent 계약과 resource 소유 경계의 한정 개정 |
| [`./0006-local-qa-and-semver-release-ownership.md`](./0006-local-qa-and-semver-release-ownership.md) | 로컬 QA 단계별 책임과 단일 SemVer 릴리스 생산자 결정. 호스팅 검사 조항은 ADR-0041이 개정한다. |
| [`./0007-single-main-trunk-branch-strategy.md`](./0007-single-main-trunk-branch-strategy.md) | `main` 하나만 장기 branch로 두고 짧은 feature branch로 통합. 이 결정에 기록된 `independent-review` 필수 체크는 당시 설정이며, 현재 선언은 [main 보호 설정](../../../../.github/rulesets/main-protection.md)이 소유한다. |
| [`./0008-unvalidated-archive.md`](./0008-unvalidated-archive.md) | `docs/98.archive`를 검증하지 않고 Git으로만 복구 |
| [`./0009-governance-decision-current-state-amendment.md`](./0009-governance-decision-current-state-amendment.md) | 거버넌스 결정(WS-ADR-0007, WS-ADR-0008, WS-ADR-0009, WS-ADR-0012와 PROD-ADR-0024, ADR-0048, ADR-0053)의 현행 불일치 조항 개정. 유효 조항은 각 ADR 본문이 직접 기술한다 |
| [`./0010-manual-document-disposition-review.md`](./0010-manual-document-disposition-review.md) | 현재 문서 처분 전 소비자·보존·권한·Git 원문 복구를 수동으로 확인하는 개정안 |
| [`./0011-package-exit-shape-check.md`](./0011-package-exit-shape-check.md) | 끝난 Stage 03 package가 잘못된 모양으로 tree를 떠나는 것을 staged commit에서 막도록 WS-ADR-0010 Decision 6을 좁히는 개정 |
| [`./0012-repository-vocabulary-in-knowledge-surface.md`](./0012-repository-vocabulary-in-knowledge-surface.md) | 공통 knowledge의 포인터 전용 조항을 좁혀 의미만 정의하는 Repository Vocabulary를 허용한다. 공통·로컬 용어의 현행 소유 경계는 ADR-0042가 기록한다. |
| [`./0013-registry-common-form-model.md`](./0013-registry-common-form-model.md) | Stage 99 registry(generation 10 유지)에 선택 키를 더해 역할별 공통 문서 양식, 문서 역할, TemplateDefinition, 공유 계약 승인 필드를 담도록 ADR-0017의 현재 상태 키 목록을 개정 |
| [`./0014-work-residue-ledger-amendment.md`](./0014-work-residue-ledger-amendment.md) | 작업 잔여물(미완료 handoff, conflict, adoption, survey)만 담는 단일 JSON work residue ledger를 허용하도록 WS-ADR-0002, WS-ADR-0004, WS-ADR-0005, ADR-0026의 무원장 조항을 "경쟁하는 progress ledger 금지"로 좁히는 개정 |
| [`./0015-registry-schema-version-semver.md`](./0015-registry-schema-version-semver.md) | Amendment that makes the Stage 99 registry `schema_version` a SemVer string (generation 10 is `10.0.0`, adoption edition is `11.0.0`) and states the four-level bump rule, amending the integer sentences of WS-ADR-0003 and WS-ADR-0013 Decision 1. The current edition is recorded in `docs/99.templates/registry.json`. |
| [`./0016-accepted-decision-retained-form.md`](./0016-accepted-decision-retained-form.md) | Amendment that keeps the seven-H2 form for accepted ADRs in the closed range from the earliest ADR to WS-ADR-0015 as a registered retained form, gives every later ADR the common ADR form in every status, and narrows WS-ADR-0013 Decision 5 for the ADR role |
| [`./0017-affected-pr-gitops-validation.md`](./0017-affected-pr-gitops-validation.md) | PR의 누적 변경에 따라 기존 필수 job `style-pr`에서 style, CI lock, 정적 GitOps identity 검사를 선택해 fail-closed aggregate로 보고하도록 ADR-0026의 호스팅 검사 조항만 개정 (2026-11-18 승인). 선택된 CI lock·GitOps leaf가 실제로 실행된 호스팅 run은 아직 관측되지 않았다. |
| [`./0018-shared-vocabulary-and-workspace-ownership.md`](./0018-shared-vocabulary-and-workspace-ownership.md) | 이전 결정의 W/A·workspace/product·번호 경계를 유지하면서 공통·로컬 용어와 환경 준비의 소유자를 바로잡는 후속안. P03 구현 권한과 이 ADR의 인수는 별도이며 상태는 proposed다. |
| [`./0019-package-exit-and-current-namespace-identity.md`](./0019-package-exit-and-current-namespace-identity.md) | 끝난 Stage 03 package가 Archived Lineage 항목과 `commit:path` 복구 증명 없이 tree를 떠나고, 새 식별자는 현재 namespace와 비교하며, 번호 재시작은 승인된 단일 전환 후보로만 허용하도록 WS-ADR-0010·ADR-0035의 lineage 조항만 개정하는 후속안. 기존 Archived Lineage 표는 선택 이력이며 P17에서 제거한다. 상태는 proposed다. |

##### Owners

| 범위 | ADR |
| --- | --- |
| 문서 계약·양식·Registry | 0033, 0059, 0061, 0062 |
| 거버넌스·에이전트 | 0030, 0036, 0047, 0055, 0058, 0065 |
| 처분·보존 | 0031, 0053, 0056, 0057, 0060, 0068 |
| QA·CI·Git·릴리스 | 0048, 0052, 0063 |

#### Usage

##### Entry Points

1. 새 ADR은 `docs/99.templates/02.templates/00.workspace/ws-architecture-decision.template.md`에서 시작하고 target은 `docs/00.workspace/02.architecture/02.decisions/####-<short-title>.md`다.
2. 수락된 ADR 본문은 다시 쓰지 않고 후속 ADR로 개정한다.

###### Upstream and Downstream

- [Workspace architecture](../README.md)
- [Workspace description](../01.descriptions/README.md)
- Product decisions

###### Policy and Templates

- [Decision form](../../../99.templates/02.templates/00.workspace/ws-architecture-decision.template.md)

##### Checks

ADR 처분은 문서 수명주기 정책의 조건을 따른다. 2026-11-19 경로 전환으로 이 collection에 옮겨진 ADR은 ID와 본문을 그대로 유지한다.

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
