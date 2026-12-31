---
title: "워크스페이스 작업 시스템 통합 아키텍처"
version: "6.0.1"
type: "workspace/architecture-description"
status: "active"
owner: "platform"
updated: "2026-12-31"
artifact_id: "WS-AD-0001"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# 워크스페이스 작업 시스템 통합 아키텍처

## 내용 계약

### 본문과 규칙

#### 이해관계자와 관심사

이 문서는 `hy-home.k8s` 저장소의 작업 시스템(문서·에이전트·QA·CI/CD·릴리스·환경)과 현재 구현된 로컬 k8s 플랫폼 기준선을 아우르는 최상위 아키텍처 개요다. 세부 서브시스템 구조는 아래 4개 하위 아키텍처 설명서가 각각 정본으로 소유하며, 본 문서는 상위 제어 평면 경계, 증거 등급 분리, `REQ-0003` 추적 허브 역할만 유지하고 정책·결정 본문을 중복 서술하지 않는다.

- **유지보수자(Maintainer)**: 중복 없는 단일 정본 소유권, 복구 가능한 문서 처분, 결정 이력의 일관성을 요구한다.
- **에이전트 운영자·구현자(Operator / Implementer)**: 역할·스킬·승인·중단·인계 경계 안에서 재현 가능하게 변경을 수행한다.
- **검토자·품질 엔지니어(Reviewer / QE)**: 저장소 정적 검사, 제공자 런타임 관측, 호스티드 CI, 라이브 클러스터 관측을 서로 승격하지 않고 분리 판정한다.

**하위 아키텍처 설명서 라우팅**

| 아키텍처 ID | 문서 | 담당 범위 |
| --- | --- | --- |
| `WS-AD-0002` | [문서 거버넌스·계약·수명주기 아키텍처](./0002-document-governance-and-lifecycle-architecture.md) | `docs/` 단계 경계, Stage 99 `registry.json`·공통 양식, 생성기/역링크, work residue ledger, `docs/98.archive/`, `REF-001` 링크 경계 |
| `WS-AD-0003` | [에이전트 거버넌스·제공자·런타임 아키텍처](./0003-agent-governance-provider-and-runtime-architecture.md) | `.agents/` 역할·스킬·지식·프롬프트·평가, Claude/Codex/Antigravity 바인딩·프로젝션·훅 가드, `.workspace-memory/` 런타임 저장소 |
| `WS-AD-0004` | [품질 검증·CI/CD·릴리스·환경 아키텍처](./0004-quality-ci-release-and-environment-architecture.md) | `scripts/qa.py`, 검증 레지스트리, `githooks`/pre-commit, `.github/workflows/`, `scripts/release.py`, `05.environment/` |
| `WS-AD-0005` | [로컬 k3d GitOps 플랫폼 아키텍처](./0005-local-k3d-gitops-platform.md) | 구현된 k3d 클러스터, Argo CD App-of-Apps/ApplicationSet, Traefik·cert-manager·Istio·ESO/OpenBao·Rollouts·Notifications·Alloy·외부 `hy-home.docker` 연계 |

**핵심 결정 및 요구사항 연결**

- **상위 요구사항**: [REQ-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md) (작업 시스템), [REQ-0001](../../../01.requirements/0001-argo-rollouts-progressive-delivery.md)·[REQ-0002](../../../01.requirements/0002-argo-notifications-slack.md)·[REQ-0004](../../../01.requirements/0004-current-local-gitops-platform.md) (구현된 플랫폼, `WS-AD-0005` 담당)
- **작업 시스템 ADR 전체 목록**: [작업 시스템 결정 기록](../02.decisions/README.md) (`WS-ADR-0001`~`0008`, `0010`~`0015`, `0017`~`0019`; `WS-ADR-0009`는 유효 조항 이관 완료 후 처분, `WS-ADR-0016`은 `docs/98.archive/` 보관)

##### Lifecycle Traceability

| Upstream requirement | Quality attribute or boundary | ADR / Spec |
| --- | --- | --- |
| [REQ-0003-FR-0001](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 단일 정본 소유권 평면(문서·역할·정책·검증; `WS-AD-0002`, `WS-AD-0003`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0002](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 얇은 제공자 게이트웨이·프로젝션과 공통 정책 분리 (`WS-AD-0003`) | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |
| [REQ-0003-FR-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 스킬 출처 구분 및 미보유 스킬 실행 불가 경계 (`WS-AD-0003`) | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| [REQ-0003-FR-0004](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 작업 범위·승인 소유자 라우팅 (`WS-AD-0003`, `WS-AD-0004`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0007](../02.decisions/0007-single-main-trunk-branch-strategy.md) |
| [REQ-0003-FR-0005](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Task 지속 증거와 무시되는 임시 체크포인트 분리 (`WS-AD-0003`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0006](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 저장소 양식 정본과 외부 참조 형식 분리 (`WS-AD-0002`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0003](../02.decisions/0003-common-document-contract-v9.md) |
| [REQ-0003-FR-0007](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 최소 권한·시크릿 비노출·GitOps 우선·보호 행위 승인 경계 (`WS-AD-0003`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |
| [REQ-0003-FR-0008](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 레지스트리 승인 제공자 표면 프로젝션 한정 (`WS-AD-0003`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-FR-0009](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 정적 제공자 메타데이터와 인증 런타임 관측 분리 (`WS-AD-0003`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-FR-0010](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 역할·스킬 기계 레지스트리의 권한·중단·인계 소유 (`WS-AD-0003`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0002](../02.decisions/0002-current-corpus-retention-and-validation-ownership.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0015](../02.decisions/0015-registry-schema-version-semver.md) |
| [REQ-0003-FR-0011](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 유한 재시도·무진전 중단·체크포인트·압축·재개 경계 (`WS-AD-0003`, `WS-AD-0004`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-FR-0012](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Stage 99 문서 기계 계약과 정책 분리, 최초 기록 승인 예외 (`WS-AD-0002`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0002](../02.decisions/0002-current-corpus-retention-and-validation-ownership.md), [WS-ADR-0003](../02.decisions/0003-common-document-contract-v9.md), [WS-ADR-0010](../02.decisions/0010-manual-document-disposition-review.md), [WS-ADR-0013](../02.decisions/0013-registry-common-form-model.md) |
| [REQ-0003-FR-0013](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 물리 문서 양식 1:1 프로필 매핑 및 템플릿·검증기 일치 (`WS-AD-0002`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0003](../02.decisions/0003-common-document-contract-v9.md), [WS-ADR-0013](../02.decisions/0013-registry-common-form-model.md), [WS-ADR-0015](../02.decisions/0015-registry-schema-version-semver.md) |
| [REQ-0003-FR-0014](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 단계별 목적 경계 유지 및 병렬 Release 계열 금지 (`WS-AD-0002`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0003](../02.decisions/0003-common-document-contract-v9.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0018](../02.decisions/0018-shared-vocabulary-and-workspace-ownership.md) |
| [REQ-0003-FR-0015](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 처분 전 의미 승계 및 수동 소비자·보존·보류·권한 검토 (`WS-AD-0002`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0002](../02.decisions/0002-current-corpus-retention-and-validation-ownership.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0010](../02.decisions/0010-manual-document-disposition-review.md), [WS-ADR-0011](../02.decisions/0011-package-exit-shape-check.md) |
| [REQ-0003-FR-0016](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 단일 검증 레지스트리 디스패치, 비례 선택, 독립 실패 의미 (`WS-AD-0004`) | [WS-ADR-0002](../02.decisions/0002-current-corpus-retention-and-validation-ownership.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0017](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 로컬 QA, 호스티드 PR 메타데이터, `style-pr` 3대 리프(style·nonstyle·purpose) 분리 (`WS-AD-0004`) | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md), [WS-ADR-0017](../02.decisions/0017-affected-pr-gitops-validation.md) |
| [REQ-0003-FR-0018](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 정확한 인덱스 검증, 논리 커밋, 위험 등급별 검토 및 중복 실행 배제 (`WS-AD-0004`) | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md), [WS-ADR-0007](../02.decisions/0007-single-main-trunk-branch-strategy.md) |
| [REQ-0003-FR-0019](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 패키지 로컬 Plan/Task 실행 소유 및 work residue ledger 분리 (`WS-AD-0002`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0014](../02.decisions/0014-work-residue-ledger-amendment.md) |
| [REQ-0003-FR-0020](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 비현행 문서 처분·Stage 03 종료 형태·Git 복구 증명·Stage 98 메타데이터 경계 (`WS-AD-0002`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0002](../02.decisions/0002-current-corpus-retention-and-validation-ownership.md), [WS-ADR-0008](../02.decisions/0008-unvalidated-archive.md), [WS-ADR-0010](../02.decisions/0010-manual-document-disposition-review.md), [WS-ADR-0011](../02.decisions/0011-package-exit-shape-check.md), [WS-ADR-0019](../02.decisions/0019-package-exit-and-current-namespace-identity.md) |
| [REQ-0003-FR-0021](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 참고·감사·생성 산출물 출처/관측시각/소유자 명시 및 비권위 분리 (`WS-AD-0002`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |
| [REQ-0003-FR-0022](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 임시 체크포인트·공유 메모리 저장소와 Task 지속 증거 분리 (`WS-AD-0003`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0014](../02.decisions/0014-work-residue-ledger-amendment.md) |
| [REQ-0003-FR-0023](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 안정 문서 식별자·단조 증가 규칙·경로 대응 검증 (`WS-AD-0002`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0003](../02.decisions/0003-common-document-contract-v9.md), [WS-ADR-0019](../02.decisions/0019-package-exit-and-current-namespace-identity.md) |
| [REQ-0003-FR-0024](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 소비자 0건 호환 래퍼·스크립트 제거 원칙 (`WS-AD-0004`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0002](../02.decisions/0002-current-corpus-retention-and-validation-ownership.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0025](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 에이전트 위험·신뢰·감독·승인·추적 의무의 현행 소유자 검증 (`WS-AD-0003`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-FR-0026](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 저장소 정적·제공자 런타임·호스티드 CI·라이브 증거 4계층 분리 (`WS-AD-0003`, `WS-AD-0004`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0027](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 수명주기 상태 전이 검증과 일반 본문 의미·링크 검증 분리 (`WS-AD-0002`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md), [WS-ADR-0010](../02.decisions/0010-manual-document-disposition-review.md) |
| [REQ-0003-FR-0028](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 부정 픽스처 직접 테스트 및 필수 도구 부재 fail-closed (`WS-AD-0004`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |
| [REQ-0003-FR-0029](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 단일 SemVer 태그·GitHub Release 프로듀서 및 `CHANGELOG.md` 정본 (`WS-AD-0004`) | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0030](../../../01.requirements/0003-workspace-agent-governance-platform.md) | CI/QA 스크립트·테스트·`.github/` 퇴역 전 커버리지 승계 (`WS-AD-0004`) | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0031](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 스킬 페어 관측(`noSkill`/`withSkill`) 및 단일 집계 정본 (`WS-AD-0003`) | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0032](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 단일 공통 용어집과 로컬 K8s 용어집 분리 (`WS-AD-0002`, `WS-AD-0003`) | [WS-ADR-0012](../02.decisions/0012-repository-vocabulary-in-knowledge-surface.md), [WS-ADR-0018](../02.decisions/0018-shared-vocabulary-and-workspace-ownership.md) |
| [REQ-0003-NFR-0001](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 레지스트리 파생 역할·제공자 수 및 평가 기반 채택 (`WS-AD-0003`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-NFR-0002](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 정확한 입력 기반 로컬 검증과 신뢰 레인 간 재사용 금지 (`WS-AD-0004`) | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-NFR-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 날짜가 명시된 공식 1차 출처 추적 및 로컬 채택 구분 (`WS-AD-0002`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-NFR-0004](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 계약 약화 없는 기준선 결함 수리 및 환경 한계 명시 (`WS-AD-0004`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-IF-0001](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 동일 검토 단위 내 소유자 전환·단방향 링크·소비자 정리 (`WS-AD-0002`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-IF-0002](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 외부 역할 카탈로그의 비권위 출처 경계 (`WS-AD-0003`) | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| N/A — [Acceptance criterion 01](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | 소유자 그래프 무모순 연결 | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 02](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | 단방향 수명주기 추적 및 파생 역링크 | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 03](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | 얇은 게이트웨이와 증거 등급 분리 | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 04](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | 저장소 정적 품질 게이트 통과 | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 05](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | 저장소 템플릿 계약의 단일 양식 권위 | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 06](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | 레지스트리 파생 역할·제공자 정합성 | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| N/A — [Acceptance criterion 07](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | 제공자 런타임 준비 상태의 별도 원격/라이브 관측 경계 | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| N/A — [Acceptance criterion 08](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | 계약·스키마·제공자 메타데이터 정합성 | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 09](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | 유한 실패 처리와 안전한 재개 | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 10](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | 스킬 평가·모델 적합성 증거 및 미측정 갭 보고 | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 11](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | 로컬 선택 검증과 호스티드 결과 분리 및 중복 실행 방지 | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| N/A — [Acceptance criterion 12](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | 낡은 레거시·고아 참조 0건 | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 13](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | `main` 릴리스 준비 PR과 단일 SemVer 태그·Release 프로듀서 | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| N/A — [Acceptance criterion 14](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | 소비자 승계 후 일회성·중복 스크립트/테스트/`.github/` 퇴역 | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |

#### 제어 평면 및 시스템 경계

<a id="system-boundary"></a>

`hy-home.k8s` 워크스페이스는 네 개의 제어 평면과 하나의 구현 플랫폼 계층으로 구성된다. 각 평면은 단 하나의 기계 정본 또는 정책 정본을 가지며, 정적 선언은 결코 제공자 런타임, 호스티드 CI, 라이브 클러스터 관측을 대체하지 않는다.

```mermaid
flowchart TB
  subgraph Entry["진입 게이트웨이"]
    G1["AGENTS.md / CLAUDE.md"]
  end
  subgraph Planes["워크스페이스 제어 평면"]
    P1["문서 거버넌스·수명주기<br/>WS-AD-0002<br/>docs/00.workspace · 99.templates"]
    P2["에이전트·제공자·런타임<br/>WS-AD-0003<br/>.agents · .claude · .codex · .workspace-memory"]
    P3["품질 검증·CI/CD·릴리스·환경<br/>WS-AD-0004<br/>scripts/qa.py · .github · 05.environment"]
  end
  subgraph Platform["구현 플랫폼 기준선"]
    K1["로컬 k3d GitOps 플랫폼<br/>WS-AD-0005<br/>gitops/ · infrastructure/ · policy/"]
  end
  subgraph External["외부·라이브 경계 (별도 승인·관측)"]
    E1["GitHub 호스티드 CI / Releases"]
    E2["제공자 계정·런타임 (Claude / Codex / Antigravity)"]
    E3["k3d 클러스터 · hy-home.docker · Slack"]
  end
  G1 --> P1
  G1 --> P2
  P2 -->|"요청 브리프·권한 가드"| P3
  P1 -->|"프로필·링크·수명주기 계약"| P3
  P3 -->|"정적·렌더·정책 검증"| K1
  P3 -.->|"별도 PR/릴리스 관측"| E1
  P2 -.->|"별도 인증 세션 관측"| E2
  K1 -.->|"별도 운영자 승인·관측"| E3
```

| Architecture ID | Constraint | Affected Components |
| --- | --- | --- |
| WS-ARCH-001 | 하나의 책임과 규칙 ID는 단 하나의 정본만 소유하며, 정책 본문을 게이트웨이·프로젝션·템플릿·타 문서에 복사하지 않는다 (`SDLC-R036`, `AUTHOR-R020`). | `docs/00.workspace/`, `.agents/`, `.claude/`, `.codex/`, `docs/99.templates/` |
| WS-ARCH-002 | 저장소 정적 검증, 제공자 런타임, 호스티드 CI, 라이브 클러스터의 4개 증거 등급은 상호 승격할 수 없다 (`REQ-0003-FR-0026`). | `scripts/qa.py`, `.github/workflows/`, `docs/03.specs/`, `docs/05.operations/` |
| WS-ARCH-003 | 지속 소유 문서(`00.workspace`, `05.operations`, `.agents`)는 임시 설계(`docs/02.architecture`), 변경 패키지(`docs/03.specs`), 아카이브 본문(`docs/98.archive/<file>`)으로 Markdown 링크를 걸지 않는다 (`REF-001`, `DOCLIFE-R020`/`R024`). | `docs/00.workspace/`, `docs/05.operations/`, `.agents/`, `scripts/validate-links-and-owners.py` |
| WS-ARCH-004 | 시크릿 값, 인증 파일, 원문 대화 로그는 Git·문서·체크포인트에 기록하지 않는다 (`SAFE-R014`). | 전체 저장소, `.workspace-memory/`, `scripts/check-secret-handling.sh` |
| WS-ARCH-005 | `docs/00.workspace/02.architecture/01.descriptions/`는 작업 시스템 기준선(`WS-AD-0001`~`0004`)과 구현 완료된 로컬 k8s 플랫폼 기준선(`WS-AD-0005`)을 함께 소유한다. `docs/02.architecture/`는 아직 구현하지 않은 설계와 결정만 가지며, 구현한 결정은 `DOCLIFE-R024`의 Stage 02 transfer에 따라 옮긴다. | `docs/00.workspace/02.architecture/`, `docs/02.architecture/02.decisions/`, `docs/05.operations/01.guides/0005-local-gitops-platform.md` |

#### 구성 요소와 인터페이스

<a id="structure"></a>

| Plane | 정본 소유자 | 하위 상세 AD |
| --- | --- | --- |
| 작업 시스템 정책 (W 계층) | [03.process](../../03.process/README.md), [04.quality](../../04.quality/README.md) | `WS-AD-0002`, `WS-AD-0004` |
| 에이전트 정책·역할·스킬·지식 (A 계층) | [.agents](../../../../.agents/README.md), [역할 레지스트리](../../../../.agents/roles/registry.json), [공통 용어집](../../../../.agents/knowledge/glossary.md) | `WS-AD-0003` |
| 로컬 K8s 용어·환경·유지보수 | [01.project](../../01.project/README.md), [05.environment](../../05.environment/README.md), [06.maintenance](../../06.maintenance/README.md) | `WS-AD-0002`, `WS-AD-0004` |
| 문서 기계 계약·양식 | [Stage 99 레지스트리](../../../99.templates/registry.json), [양식 안내](../../../99.templates/README.md) | `WS-AD-0002` |
| 제공자 바인딩·프로젝션·훅 | `.claude/`, `.codex/`, [Antigravity 제공자 노트](../../../../.agents/providers/antigravity/provider.md), `.agents/hooks.json`, `.agents/agents/` | `WS-AD-0003` |
| 검증 디스패치·CI·릴리스 | [검증 레지스트리](../../../../scripts/validation/registry.json), [scripts README](../../../../scripts/README.md), [.github](../../../../.github/repository-surface.md) | `WS-AD-0004` |
| 변경 계약·증거·잔여 포인터 | Stage 03 변경 패키지 (`docs/03.specs/`) 및 `work-residue-ledger.json` | `WS-AD-0002` |
| 구현 플랫폼 선언·운영 | `gitops/`, `infrastructure/`, `policy/`, [Stage 05 운영](../../../05.operations/README.md) | `WS-AD-0005` |

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| 루트·폴더 에이전트 진입 계약 | `AGENTS.md`, `CLAUDE.md`, 폴더 `AGENTS.md` | Claude, Codex, Antigravity 세션 | [Agent Execution](../../../../.agents/governance/agent-execution.md) (`EXEC-R003`, `EXEC-R004`) | 누락되거나 정책을 복사한 게이트웨이는 `agent-governance` 및 `repository-quality`에서 실패한다. |
| 문서 프로필·링크·수명주기 계약 | [Stage 99 레지스트리](../../../99.templates/registry.json) | 문서 검증기(`validate-markdown-profiles.py`, `validate-links-and-owners.py`, `validate-document-lifecycle.py`) | [문서 작성 정책](../../03.process/0002-document-authoring.md), [문서 수명주기 정책](../../03.process/0003-document-lifecycle.md) | 프로필 불일치, 깨진 링크, `REF-001` 위반, 미커버 요구사항, 불법 상태 전이는 strict 검증에서 fail-closed로 거절된다. |
| 요청 브리프·쓰기 경계 훅 | `scripts/request_brief.py`, `scripts/provider_write_guard.py` | Claude, Codex, Antigravity 도구 호출 | [작업 수명주기](../../../../.agents/workflows/work-lifecycle.md), [후크 인벤토리](../../05.environment/0004-hook-inventory.md) | 브리프 미기록·브랜치/정책 변경(`BRIEF-STALE`)·허용 외 인자 호출은 쓰기 가드가 거절한다. |
| 영향 경로 기반 로컬·PR 검증 디스패치 | [검증 레지스트리](../../../../scripts/validation/registry.json) | `scripts/qa.py`, `scripts/githooks/`, `.github/workflows/ci.yml` | [품질 정책](../../04.quality/0001-quality.md) (`QUAL-R006`, `QUAL-R016`) | 필수 도구 부재, 스냅샷 불일치, 선택 게이트 실패는 `SKIP`으로 숨기지 않고 실패 종료한다. |
| 선언 상태 ↔ 운영·검증 경계 | `gitops/`, `infrastructure/`, `policy/` | `scripts/validation/platform/assurance.py`, Argo CD | [WS-AD-0005](./0005-local-k3d-gitops-platform.md), [POL-0001](../../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md) | 정적 검증 실패는 통합을 차단하며, 정적 PASS만으로 라이브 조정이나 외부 서비스 가용성을 주장하지 않는다. |

#### 실행·수명주기 관점

<a id="runtime-behavior"></a>

<a id="consumer-and-validation-flow"></a>

1. **착수(Intake)**: 에이전트 또는 작업자는 루트 게이트웨이와 대상 폴더 `AGENTS.md`를 읽고, 요청 브리프를 기록한 뒤 [작업 수명주기](../../../../.agents/workflows/work-lifecycle.md)에 따라 역할·스킬·승인 경계와 Stage 03 변경 패키지를 확정한다.
2. **구현 및 정적 검증**: 최소 변경 단위를 적용하고 [검증 레지스트리](../../../../scripts/validation/registry.json)가 선택한 로컬 검증(`scripts/qa.py quick`, 계약 단위 테스트)으로 동작과 문서 정합성을 확인한다.
3. **커밋 및 전달**: `scripts/githooks/`가 정확한 Git 인덱스에 대해 `staged` 검증과 Commitizen 메시지 검사를 수행한다. 원격 `push`, PR 생성, 릴리스 발행, 라이브 클러스터 변경은 별도 운영자 승인이 필요하다([승인 및 안전 정책](../../04.quality/0002-approval-and-safety.md)).
4. **승격 및 종료**: 변경으로 확정된 지속 규칙·아키텍처·운영 사실은 정본 소유자(`00.workspace`, `05.operations`, `.agents`)로 승격하고, 완료된 Stage 03 패키지는 [문서 수명주기 정책](../../03.process/0003-document-lifecycle.md)에 따라 트리를 떠난다.

세부 흐름과 장애 복구 절차는 각 영역의 하위 AD(`WS-AD-0002`~`0005`)와 정책 정본이 소유한다.

#### 품질 속성 및 제약

| Quality attribute | Stimulus | Environment | Response | Measure |
| --- | --- | --- | --- | --- |
| 일관성 (`REQ-0003-FR-0001`, `FR-0010`) | 역할·스킬·프로필·정책·아키텍처가 변경됨 | 단일 정본 평면과 얇은 제공자 프로젝션 | 기계·정책·링크 정본 간 중복·모순 없이 동기화됨 | `agent-governance`, `markdown-profiles`, `links-and-owners`, `knowledge-surface` PASS |
| 검증 가능성 (`REQ-0003-FR-0026`) | 검증 결과가 Task에 기록됨 | 정적·제공자 런타임·호스티드 CI·라이브 4계층 | 증거 등급을 분리 기록하고 미관측 항목에 소유자·재시도 조건을 명시함 | Task `Results` 표의 `Method`/`Input`/`Result` 분리 기록 및 리뷰 확인 |
| 신뢰성 (`REQ-0003-FR-0011`, `FR-0028`) | 검증 명령이 지연·출력 초과·도구 부재를 만남 | `scripts/run-validation-lane.py` 유한 실행기 | 시간·출력 상한 적용, 자식 프로세스 정리, 필수 도구 부재 시 fail-closed | 유한 실행기 및 부정 픽스처 단위 테스트 PASS |
| 보안 (`REQ-0003-FR-0007`) | 권한 확장 또는 외부·라이브 변경 시도 | 제공자 프로젝션, 쓰기 가드, 승인 경계 | 등록된 권한 상한 유지, 시크릿·원문 로그 배제, 보호 행위는 운영자 승인 전 중단 | 권한/경로 거절 단위 테스트, `secret-handling`, 고위험 독립 검토 |
| 복구 가능성 (`REQ-0003-FR-0015`, `FR-0020`) | 현행 문서 삭제 또는 아카이브 이동 요청 | Git 이력과 소유 Task | 소비자·보존·보류·권한 수동 검토와(Stage 03 정상 종료 제외) `commit:path` 바이트 복구 증명 후 처분 | Task 처분 기록, `LIFECYCLE-PACKAGE-EXIT`, `ARCHIVE-METADATA` PASS |
| 비례 비용 (`REQ-0003-FR-0016`, `NFR-0002`) | 일반 문서 편집 또는 동일 스냅샷 후속 단계 | 영향 경로 기반 로컬·PR 디스패치 | 영향 대상 게이트만 1회 실행하고 전면 스윕·동일 리프 반복을 배제 | `validate-affected-surfaces.py` 및 `qa.py` 선택 결과 일치 |

**트레이드오프**: 정본을 5개 기준선 AD와 영역별 정책으로 분리하면 단일 파일 검색보다 탐색 단계가 늘어나지만, 정책 복사·드리프트·자기모순을 방지하고 변경 영향 범위만 비례 검증할 수 있다.

## 관계와 출처

### 관련 문서

- [00.workspace README](../../README.md)
- [02.architecture README](../README.md)
- [WS-AD-0002 문서 거버넌스·계약·수명주기 아키텍처](./0002-document-governance-and-lifecycle-architecture.md)
- [WS-AD-0003 에이전트 거버넌스·제공자·런타임 아키텍처](./0003-agent-governance-provider-and-runtime-architecture.md)
- [WS-AD-0004 품질 검증·CI/CD·릴리스·환경 아키텍처](./0004-quality-ci-release-and-environment-architecture.md)
- [WS-AD-0005 로컬 k3d GitOps 플랫폼 아키텍처](./0005-local-k3d-gitops-platform.md)
- [작업 시스템 결정 기록](../02.decisions/README.md)
- [REQ-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md)

### 외부 근거

- [arc42 Architecture Template Overview](https://arc42.org/overview/) — 아키텍처 관점 점검 기준(필수 레이아웃이 아닌 내용 점검 참고).
- [C4 model](https://c4model.com/) — 상위 시스템 컨텍스트 및 경계 시각화 참고.
