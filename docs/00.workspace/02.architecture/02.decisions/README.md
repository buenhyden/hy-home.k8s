---
title: "00.workspace/02.architecture/02.decisions"
version: "2.0.2"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-31"
---

# 00.workspace/02.architecture/02.decisions

## 내용 계약

### 본문과 규칙

#### Responsibility

##### Purpose

> 작업 시스템 ADR collection이다.

문서 계약, 에이전트 거버넌스, QA·CI, Git·릴리스, 문서 처분, 작업 잔여 원장에 관한 결정을 보존한다. 각 ADR의 승인·대체 상태는 해당 문서의 frontmatter가 소유한다.

###### Inputs and Outputs

<a id="in-scope"></a>

**In Scope**

- 일하는 방식에 관한 결정 1건씩의 ADR (`WS-ADR-####`)

<a id="out-of-scope"></a>

**Out of Scope**

- 아직 구현하지 않은 제품 플랫폼 결정(`docs/02.architecture/02.decisions/`, `PROD-ADR-####`)

##### Excluded Responsibilities

제품 결정과 상세 구현·운영 절차는 이 collection이 소유하지 않는다.

#### Current Contents

##### Paths

*(번호 공백 안내: `WS-ADR-0009`는 유효 조항이 대상 7개 ADR에 전부 이관 완료되어 2026-12-30에 수명주기 절차로 처분되었고, `WS-ADR-0016`은 A02B 전환으로 공식 폐기되어 2026-12-15에 `docs/98.archive/`로 보관되었다.)*

| Path | Purpose |
| --- | --- |
| [0001-authority-first-sdlc-and-agent-governance-convergence.md](./0001-authority-first-sdlc-and-agent-governance-convergence.md) | `WS-ADR-0001` — Authority-first SDLC 문서·에이전트 거버넌스·아카이브·템플릿·스크립트 통합 결정 |
| [0002-current-corpus-retention-and-validation-ownership.md](./0002-current-corpus-retention-and-validation-ownership.md) | `WS-ADR-0002` — 현행 코퍼스 보존, 패키지 로컬 실행 추적, 검증 라우팅 소유권 결정 |
| [0003-common-document-contract-v9.md](./0003-common-document-contract-v9.md) | `WS-ADR-0003` — 채택된 `WORKSPACE-DOCUMENT-CORE 1.3.0` 공유 계약, 로컬 프로필 어댑터 및 라우터 봉투 결정 |
| [0004-common-knowledge-and-prompt-surfaces.md](./0004-common-knowledge-and-prompt-surfaces.md) | `WS-ADR-0004` — 공통 knowledge 및 prompt 표면 채택 |
| [0005-agent-contract-and-resource-ownership.md](./0005-agent-contract-and-resource-ownership.md) | `WS-ADR-0005` — 에이전트 계약과 리소스 소유 경계의 한정 개정 |
| [0006-local-qa-and-semver-release-ownership.md](./0006-local-qa-and-semver-release-ownership.md) | `WS-ADR-0006` — 로컬 QA 단계별 책임과 단일 SemVer 릴리스 프로듀서 결정 (호스티드 검증 조항은 [WS-ADR-0017](./0017-affected-pr-gitops-validation.md)이 개정) |
| [0007-single-main-trunk-branch-strategy.md](./0007-single-main-trunk-branch-strategy.md) | `WS-ADR-0007` — `main` 단일 장기 브랜치와 짧은 feature 브랜치 통합 전략 (현재 필수 체크 선언은 [main 보호 설정](../../../../.github/rulesets/main-protection.md) 소유) |
| [0008-unvalidated-archive.md](./0008-unvalidated-archive.md) | `WS-ADR-0008` — `docs/98.archive/` 비본문 검증 경계(`DOCLIFE-R020` `ARCHIVE-METADATA` 및 secret 검사 유지)와 Git 복구 원칙 |
| [0010-manual-document-disposition-review.md](./0010-manual-document-disposition-review.md) | `WS-ADR-0010` — 현행 문서 처분 전 소비자·보존·권한·Git 원문 복구 수동 검토 및 Spec/Plan 최초 기록 승인 예외 |
| [0011-package-exit-shape-check.md](./0011-package-exit-shape-check.md) | `WS-ADR-0011` — Stage 03 패키지 종료 형태를 `staged` 커밋에서 검증(`LIFECYCLE-PACKAGE-EXIT`) |
| [0012-repository-vocabulary-in-knowledge-surface.md](./0012-repository-vocabulary-in-knowledge-surface.md) | `WS-ADR-0012` — 공통 knowledge 내 의미 전용 Repository Vocabulary 허용 (공통·로컬 소유 분할은 [WS-ADR-0018](./0018-shared-vocabulary-and-workspace-ownership.md) 참조) |
| [0013-registry-common-form-model.md](./0013-registry-common-form-model.md) | `WS-ADR-0013` — Stage 99 레지스트리 `common_forms`, `document_role`, `template_definition`, 공유 계약 승인 필드 모델 |
| [0014-work-residue-ledger-amendment.md](./0014-work-residue-ledger-amendment.md) | `WS-ADR-0014` — 작업 잔여물 전용 JSON 원장(`docs/03.specs/work-residue-ledger.json`) 허용 및 경쟁 progress ledger 금지 구분 |
| [0015-registry-schema-version-semver.md](./0015-registry-schema-version-semver.md) | `WS-ADR-0015` — Stage 99 레지스트리 `schema_version`의 SemVer 문자열화 및 4단계 버전 규칙 |
| [0017-affected-pr-gitops-validation.md](./0017-affected-pr-gitops-validation.md) | `WS-ADR-0017` — PR 누적 변경 기준 `style-pr`(`style`·`nonstyle`·`purpose` 리프) fail-closed 집계 검증 (CI lock·GitOps 실행은 PR #542/#558/#577에서 관측됨) |
| [0018-shared-vocabulary-and-workspace-ownership.md](./0018-shared-vocabulary-and-workspace-ownership.md) | `WS-ADR-0018` — 공통·로컬 용어 분할, 환경 준비 소유권, 및 `00.workspace/02.architecture/01.descriptions/`의 작업 시스템·구현 플랫폼 기준선(`WS-AD-0001`~`0005`) 소유 경계 |
| [0019-package-exit-and-current-namespace-identity.md](./0019-package-exit-and-current-namespace-identity.md) | `WS-ADR-0019` — 완료된 Stage 03 패키지의 Archived Lineage·`commit:path` 증명 면제 및 현행 네임스페이스 기반 식별자 검증 |
| [0020-design-in-the-spec-package-and-document-lifecycles.md](./0020-design-in-the-spec-package-and-document-lifecycles.md) | `WS-ADR-0020` — (제안) 구현 전 설계를 Spec package의 `design.md`에 두고 문서 종류별 상태를 통일 |

##### Owners

| 범위 | ADR |
| --- | --- |
| 문서 계약·양식·Registry | [WS-ADR-0003](./0003-common-document-contract-v9.md), [WS-ADR-0013](./0013-registry-common-form-model.md), [WS-ADR-0015](./0015-registry-schema-version-semver.md), [WS-ADR-0020](./0020-design-in-the-spec-package-and-document-lifecycles.md) |
| 거버넌스·에이전트 | [WS-ADR-0001](./0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0004](./0004-common-knowledge-and-prompt-surfaces.md), [WS-ADR-0005](./0005-agent-contract-and-resource-ownership.md), [WS-ADR-0012](./0012-repository-vocabulary-in-knowledge-surface.md), [WS-ADR-0014](./0014-work-residue-ledger-amendment.md), [WS-ADR-0018](./0018-shared-vocabulary-and-workspace-ownership.md) |
| 처분·보존 | [WS-ADR-0002](./0002-current-corpus-retention-and-validation-ownership.md), [WS-ADR-0008](./0008-unvalidated-archive.md), [WS-ADR-0010](./0010-manual-document-disposition-review.md), [WS-ADR-0011](./0011-package-exit-shape-check.md), [WS-ADR-0019](./0019-package-exit-and-current-namespace-identity.md) |
| QA·CI·Git·릴리스 | [WS-ADR-0006](./0006-local-qa-and-semver-release-ownership.md), [WS-ADR-0007](./0007-single-main-trunk-branch-strategy.md), [WS-ADR-0017](./0017-affected-pr-gitops-validation.md) |

#### Usage

##### Entry Points

1. 새 ADR은 [ws-architecture-decision.template.md](../../../99.templates/02.templates/00.workspace/ws-architecture-decision.template.md)에서 시작하고 target은 `docs/00.workspace/02.architecture/02.decisions/####-<short-title>.md`다.
2. 수락된 ADR은 현재 요구와 충돌하는 조항에 한해 운영자가 승인한 개정을 직접 반영하고([AUTHOR-R013](../../03.process/0002-document-authoring.md#requirements)), 그 밖에는 후속 ADR로 개정한다.

###### Upstream and Downstream

- [Workspace architecture](../README.md)
- [Workspace descriptions](../01.descriptions/README.md)
- Product decisions (`docs/02.architecture/02.decisions/`, `PROD-ADR-*`)

###### Policy and Templates

- [Decision form](../../../99.templates/02.templates/00.workspace/ws-architecture-decision.template.md)
- [문서 수명주기 정책](../../03.process/0003-document-lifecycle.md)

##### Checks

ADR 처분은 [문서 수명주기 정책](../../03.process/0003-document-lifecycle.md)의 조건을 따른다. 2026-11-19 경로 전환으로 이 collection에 옮겨진 ADR은 당시 ID와 본문을 유지했고, A02B 번호 재부여(P17, 2026-12-12)로 `WS-ADR-` 번호를 받았다.
