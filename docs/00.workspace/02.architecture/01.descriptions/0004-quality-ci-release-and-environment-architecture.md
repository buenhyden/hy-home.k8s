---
title: "품질 검증·CI/CD·릴리스·환경 아키텍처"
version: "1.0.1"
type: "workspace/architecture-description"
status: "active"
owner: "platform"
updated: "2026-12-30"
artifact_id: "WS-AD-0004"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-30"
---

# 품질 검증·CI/CD·릴리스·환경 아키텍처

## 내용 계약

### 본문과 규칙

#### 이해관계자와 관심사

이 문서는 `hy-home.k8s` 저장소의 로컬 품질 검증(`scripts/qa.py`, `scripts/validation/registry.json`), Git 훅(`scripts/githooks/`, `.pre-commit-config.yaml`), GitHub Actions 워크플로(`.github/workflows/`), SemVer 릴리스 프로듀서(`scripts/release.py`), 그리고 재현 가능한 실행 환경(`docs/00.workspace/05.environment/`)의 아키텍처를 설명한다. 검증 의무와 판정 규칙은 [품질 정책](../../04.quality/0001-quality.md), [Git 정책](../../03.process/0004-git.md), [포맷팅 및 린트 정책](../../04.quality/0003-formatting-and-linting.md)이 소유한다.

- **개발자·에이전트**: 변경된 파일에 비례한 최소 검증만 1회 실행하고, 커밋 시점 정확한 인덱스 검증으로 회귀를 차단한다.
- **품질 엔지니어(`quality-engineer`)·CI 워크플로 엔지니어(`ci-workflow-engineer`)**: 단일 검증 레지스트리에서 로컬·PR 선택 규칙을 유지하고, 호스티드 CI의 최소 권한·신뢰 경계를 지킨다.
- **릴리스 운영자**: 검토된 `main` 릴리스 준비 PR과 단일 프로듀서(`scripts/release.py`)로 SemVer 태그와 GitHub Release를 재현 가능하게 생성한다.
- **작업 시스템 통합 개요**: [WS-AD-0001](./0001-workspace-agent-governance-platform.md).

##### Lifecycle Traceability

| Upstream requirement | Quality attribute or boundary | ADR / Spec |
| --- | --- | --- |
| [REQ-0003-FR-0016](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 단일 검증 레지스트리, 비례 선택, 독립 실패 의미 유지 | [WS-ADR-0002](../02.decisions/0002-current-corpus-retention-and-validation-ownership.md), [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0017](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 로컬 QA, 호스티드 PR 메타데이터(`ci-summary`), `style-pr` 3대 리프(style·nonstyle·purpose) 분리 | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md), [WS-ADR-0017](../02.decisions/0017-affected-pr-gitops-validation.md) |
| [REQ-0003-FR-0018](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 정확한 인덱스 검증, 논리 커밋, 위험 등급별 검토, 전면 스윕 퇴역 | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md), [WS-ADR-0007](../02.decisions/0007-single-main-trunk-branch-strategy.md) |
| [REQ-0003-FR-0024](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 소비자 0건 호환 래퍼·스크립트 제거 | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0026](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 로컬·호스티드·라이브 신뢰 레인 증거 분리 | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0028](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 부정 픽스처 직접 테스트 및 필수 도구 부재 fail-closed | [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |
| [REQ-0003-FR-0029](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 단일 SemVer 태그·Release 프로듀서와 `CHANGELOG.md` 정본 | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0030](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 일회성·중복 스크립트·테스트·`.github/` 퇴역 시 커버리지 승계 | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-NFR-0002](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 정확한 입력 기반 검증과 신뢰 레인 간 재사용 금지 | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-NFR-0004](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 계약 약화 없는 결함 수리 및 환경 한계 명시 | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |

#### 제어 평면 및 시스템 경계

품질·전달 체계는 **단일 검증 레지스트리(`scripts/validation/registry.json`)** 를 중심으로 로컬 개발(`quick`), 커밋 인덱스(`staged`), 호스티드 PR(`ci-summary`, `style-pr`), 캐시 워밍(`cache-warm.yml`), 새 upstream 버전 알림(`upstream-versions.yml`), 릴리스 준비·발행(`release.py`), 그리고 보조 실행 환경(`05.environment/`)으로 연결된다. GitHub Actions는 저장소 QA/CI 전용이며 라이브 배포 CD 워크플로는 존재하지 않는다(`SAFE-R016`).

```mermaid
flowchart LR
  subgraph Local["로컬 신뢰 레인 (checkout 밖 venv)"]
    VREG["scripts/validation/registry.json<br/>(표면·게이트·레인·argv 단일 정본)"]
    QAQ["scripts/qa.py quick<br/>(작업 트리 영향 게이트 + 계약 테스트)"]
    HOOK["scripts/githooks/chained-hook.sh<br/>→ pre-commit staged-qa + commit-msg"]
    ENV["05.environment/<br/>WS-ENV-0001 venv · WS-ENV-0002 독립검토<br/>WS-ENV-0003 선택형 k3d · WS-ENV-0004 훅"]
  end
  subgraph Hosted["GitHub Actions 호스티드 레인 (검사는 읽기 전용 토큰 · 시크릿 없음)"]
    PRM["pr-metadata.yml (ci-summary)<br/>trusted-base/scripts/validate-pr-metadata.py<br/>+ 브랜치 프리픽스 검증"]
    CI["ci.yml (style-pr)<br/>1) style (trusted-base 설정)<br/>2) nonstyle (13개 보안·문법 훅)<br/>3) purpose (후보 검증기·문서·GitOps)<br/>4) charts (플랫폼 차트 렌더)"]
    WARM["cache-warm.yml<br/>(main/schedule 캐시 준비)"]
    LBL["labeler.yml (PR 라벨 쓰기)"]
    UPV["upstream-versions.yml<br/>(주간 버전 알림 · 이슈 쓰기)"]
  end
  subgraph Rel["릴리스 경계 (운영자 승인)"]
    REL["scripts/release.py + .cz.toml + cliff.toml<br/>→ CHANGELOG.md 준비 PR → SemVer 태그/Release"]
  end
  VREG --> QAQ
  VREG --> HOOK
  VREG --> CI
  ENV -.-> QAQ
  QAQ -->|"논리 커밋"| HOOK
  HOOK -.->|"승인된 push / PR"| PRM
  HOOK -.->|"승인된 push / PR"| CI
  CI -.->|"검토된 main 통합 후"| REL
```

| Architecture ID | Constraint | Affected Components |
| --- | --- | --- |
| QUA-ARCH-001 | `scripts/validation/registry.json`이 영향 경로, 레인, 게이트 ID, 실행 argv, 폴백의 단일 기계 정본이며, 각 검증기는 고유한 실패 진단 코드를 보존한다 (`REQ-0003-FR-0016`). | `scripts/validation/registry.json`, `scripts/qa.py`, `scripts/select-affected-surfaces.py`, `scripts/validate-affected-surfaces.py` |
| QUA-ARCH-002 | 로컬 검증 인터프리터는 checkout 밖의 잠긴 가상환경(`$HOME/.venvs/hyhome-validation/bin/python`)을 사용하며, `chained-hook.sh`는 소유자(`uid`/root)·권한(`022` 금지)·해석된 실행 파일 대상까지 검증한다 (`WS-ENV-0001`). | `scripts/githooks/chained-hook.sh`, `.github/requirements/`, `docs/00.workspace/05.environment/0001-local-validation-environment.md` |
| QUA-ARCH-003 | `pr-metadata.yml`은 `trusted-base/scripts/validate-pr-metadata.py`와 `trusted-base/.cz.toml`을 sparse-checkout해 후보 커밋을 데이터로 검증하며, `ci.yml` `style-pr`은 `style`·`nonstyle`·`purpose`·`charts` 4개 리프를 단일 fail-closed 집계로 판정한다. | `.github/workflows/pr-metadata.yml`, `.github/workflows/ci.yml`, `scripts/validate-pr-metadata.py`, `scripts/validate-selected-style.py`, `scripts/validate-selected-nonstyle.py` |
| QUA-ARCH-004 | `style-pr`은 pip·`pre-commit` 캐시를 `trusted-base/` 해시 키로 재사용하고, 추출된 `kustomize` 바이너리 캐시는 워크플로에 고정된 버전·SHA-256 키로 `sha256sum --check` 검증 후 설치한다. | `.github/workflows/ci.yml`, `.github/workflows/cache-warm.yml` |
| QUA-ARCH-005 | SemVer 릴리스는 검토된 `main` 릴리스 준비 PR과 `scripts/release.py` 단일 프로듀서만 허용하며, `dist/` 또는 `release-assets/` 아래 첨부 자산 경계(최대 32개, 파일당 256 MiB, 합계 512 MiB)를 검증한다. | `scripts/release.py`, `CHANGELOG.md`, `.cz.toml`, `cliff.toml`, [WS-PRC-0005](../../03.process/0005-main-release-preparation-runbook.md) |

#### 구성 요소와 인터페이스

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| 로컬 QA 진입점 (`scripts/qa.py`) | `scripts/validation/registry.json`, `scripts/run-validation-lane.py` | 개발자, 에이전트, `staged-qa` | [품질 정책](../../04.quality/0001-quality.md) (`QUAL-R006`, `QUAL-R026`) | `gates=0`은 PASS가 아니며, 타임아웃·출력 초과·도구 부재 시 fail-closed 종료한다. |
| 커밋 훅 체인 (`scripts/githooks/chained-hook.sh`) | `core.hooksPath=scripts/githooks`, `.pre-commit-config.yaml` | `git commit` (`pre-commit`, `commit-msg`) | [Git 정책](../../03.process/0004-git.md), [WS-ENV-0001](../../05.environment/0001-local-validation-environment.md) | 비정상 venv 권한, 인덱스 `staged-qa` 실패, Commitizen 스키마 위반 시 커밋을 차단한다. |
| 계약 단위 테스트 실행기 (`scripts/run-contract-tests.py`) | `scripts/validation/contract-suites/*.txt`, `tests/` | `qa.py quick`, `ci.yml` `purpose` 리프 | [scripts AGENTS.md](../../../../scripts/AGENTS.md) | 등록된 스위트 회귀 실패 시 즉시 실패하며, 전체 무차별 discovery는 완료 게이트에서 제외한다. |
| 호스티드 PR 검증 (`pr-metadata.yml`, `ci.yml`) | `trusted-base/` 잠금·설정 + 후보 PR 병합 트리 | GitHub `main` 브랜치 보호 필수 체크 (`ci-summary`, `style-pr`) | [WS-ADR-0017](../02.decisions/0017-affected-pr-gitops-validation.md), [main-protection.md](../../../../.github/rulesets/main-protection.md) | 브랜치 프리픽스·커밋 메시지·병합 부모 불일치 또는 선택 리프 실패 시 병합을 차단한다. |
| 선택형 k3d 테스트 클러스터 (`scripts/test_cluster.py`) | 격리 Docker 네트워크, `k3d`, 자원 워치독 | 선택 가능한 5개 로컬 플랫폼 Application 검증 | [WS-ENV-0003](../../05.environment/0003-selective-execution-environment.md) | 원격 차트·외부 CRD 의존 14개 App 및 루트 App은 `catalog`에서 거부(`U`/`X`)하며, 호스트·LAN 접근은 격리 네트워크로 차단한다. |
| 단일 릴리스 프로듀서 (`scripts/release.py`) | `CHANGELOG.md`, `git` 태그·커밋, `dist/`·`release-assets/` | 운영자 승인 릴리스 실행 | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md), [WS-PRC-0005](../../03.process/0005-main-release-preparation-runbook.md) | 태그 이동, 미검증 커밋, 중복 자산명, 용량 초과, 개발 브랜치 발행을 거절한다. |

#### 실행·수명주기 관점

1. **편집 및 `qa.py quick`**: 작업 트리의 미커밋 변경 경로를 `select-affected-surfaces.py`가 분류하고, 해당 목적 게이트와 매핑된 계약 테스트 스위트만 유한 실행기(`run-validation-lane.py`)로 1회 실행한다.
2. **스테이징 및 논리 커밋**: `git commit` 시 `scripts/githooks/pre-commit`이 `staged-qa`(정확한 Git 인덱스의 격리 스냅샷 검증)와 필수 포맷·린트를 실행하고, `commit-msg`가 Commitizen 문법을 확인한다.
3. **PR 호스티드 검증**: PR 생성·갱신 시 `pr-metadata.yml`(`ci-summary`)이 브랜치명·PR 제목·전체 커밋 범위를 검사하고, `ci.yml`(`style-pr`)이 누적 변경 경로에 대해 `style`·`nonstyle`(13개 보안·문법 훅, `zizmor --no-config`, `gitleaks`, `detect-secrets` 등)·`purpose` 리프를 집계한다.
4. **고위험 독립 검토 및 릴리스**: 고위험 변경은 [WS-ENV-0002](../../05.environment/0002-independent-review-environment.md) 기준의 읽기 전용 독립 검토를 거치며, 릴리스는 검토된 `main` 릴리스 준비 PR 병합 후 `scripts/release.py`로 SemVer 태그·GitHub Release를 발행한다(현재 로컬 태그 0건, 실제 원격 발행은 별도 관측 필요).

#### 품질 속성 및 제약

| Quality attribute | Stimulus | Environment | Response | Measure |
| --- | --- | --- | --- | --- |
| 재현성 (`REQ-0003-NFR-0002`) | 동일 입력에 대한 검증 재사용 여부 판정 | 로컬 인덱스 vs 작업 트리 vs 병합 트리 | 입력 바이트·설정·도구·모드·신뢰 레인이 모두 일치할 때만 재사용 허용 | 의존성 식별자·재사용 거절 단위 테스트 PASS |
| 비례 실행 비용 (`REQ-0003-FR-0016`) | 일반 문서 편집 또는 단일 영역 변경 | `scripts/validation/registry.json` | 관련 게이트·스위트만 선택하고 전면 스윕을 실행하지 않음 | `validate-affected-surfaces.py`, `test_gate_load_routes.py` PASS |
| Fail-closed 보안 (`REQ-0003-FR-0028`) | 필수 도구 누락, SHA 미고정 액션, 시크릿 유출, 잘못된 아카이브 메타데이터 | 로컬 `staged` 및 PR `nonstyle`/`purpose` | `SKIP`으로 숨기지 않고 명시적 진단 코드와 비0 종료로 차단 | `validate-github-actions-security.py`, `test_archive_metadata.py`, 부정 픽스처 PASS |
| 환경 격리 (`WS-ENV-0001`~`0003`) | 로컬 검증·독립 검토·테스트 클러스터 실행 | Linux 호스트 | checkout 밖 venv, 읽기 전용 검토, 호스트·LAN 차단 Docker 네트워크 유지 | venv 권한 점검, `test_cluster_environment.py` PASS |

**트레이드오프**: 호스티드 CI의 `ci.yml`과 `pr-metadata.yml` 자체는 PR에서 수정 가능하므로(GitHub App `15368` 구조), 단일 유지보수자 체제에서는 원격 규칙셋과 로컬 검토로 보완하며 다중 유지보수자 전환 시 보호 경계를 재검토한다([main-protection.md](../../../../.github/rulesets/main-protection.md)).

## 관계와 출처

### 관련 문서

- [WS-AD-0001 워크스페이스 작업 시스템 통합 아키텍처](./0001-workspace-agent-governance-platform.md)
- [품질 정책](../../04.quality/0001-quality.md)
- [포맷팅 및 린트 정책](../../04.quality/0003-formatting-and-linting.md)
- [CI/CD QA 참고 가이드](../../04.quality/0004-ci-cd-qa-reference-guide.md)
- [Git 정책](../../03.process/0004-git.md)
- [main 릴리스 준비 런북](../../03.process/0005-main-release-preparation-runbook.md)
- [05.environment README](../../05.environment/README.md)
- [scripts README](../../../../scripts/README.md)
- [GitHub 저장소 표면 안내](../../../../.github/repository-surface.md)

### 외부 근거

- GitHub Actions 보안, Commitizen, Pre-commit 및 SemVer 2.0.0 출처는 [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md)과 [WS-QUA-0004](../../04.quality/0004-ci-cd-qa-reference-guide.md)가 소유한다.
