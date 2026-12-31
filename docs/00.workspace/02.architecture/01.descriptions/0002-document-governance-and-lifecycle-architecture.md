---
title: "문서 거버넌스·계약·수명주기 아키텍처"
version: "1.0.1"
type: "workspace/architecture-description"
status: "active"
owner: "platform"
updated: "2026-12-31"
artifact_id: "WS-AD-0002"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-30"
---

# 문서 거버넌스·계약·수명주기 아키텍처

## 내용 계약

### 본문과 규칙

#### 이해관계자와 관심사

이 문서는 `hy-home.k8s` 저장소의 문서 체계(`docs/00.workspace/`~`docs/99.templates/`)와 기계 계약(`docs/99.templates/registry.json`), 링크·소유자 경계, 수명주기 상태 전이, 처분·아카이브 메커니즘의 구조를 설명한다. 운영 규칙의 정본은 [SDLC 정책](../../03.process/0001-sdlc.md), [문서 작성 정책](../../03.process/0002-document-authoring.md), [문서 수명주기 정책](../../03.process/0003-document-lifecycle.md)이 소유하며, 이 문서는 그 구조적 경계와 인터페이스를 정의한다.

- **문서 작성자(`doc-writer`)·지식 관리자(`wiki-curator`)**: Stage 99 프로필·템플릿으로 문서를 생성하고 깨진 링크·중복 소유권 없이 인덱스를 유지한다.
- **검토자(`code-reviewer`)·품질 엔지니어(`quality-engineer`)**: 프로필, 단방향 추적성, 수명주기 전이, 처분 조건을 결정론적 검증기로 확인한다.
- **작업 시스템 통합 개요**: [WS-AD-0001](./0001-workspace-agent-governance-platform.md).

##### Lifecycle Traceability

| Upstream requirement | Quality attribute or boundary | ADR / Spec |
| --- | --- | --- |
| [REQ-0003-FR-0006](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 저장소 양식 정본과 외부 형식 분리 | [WS-ADR-0003](../02.decisions/0003-common-document-contract-v9.md) |
| [REQ-0003-FR-0012](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Stage 99 단일 기계 계약 및 최초 기록 승인 예외 | [WS-ADR-0003](../02.decisions/0003-common-document-contract-v9.md), [WS-ADR-0010](../02.decisions/0010-manual-document-disposition-review.md), [WS-ADR-0013](../02.decisions/0013-registry-common-form-model.md) |
| [REQ-0003-FR-0013](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 물리 양식 1:1 프로필 매핑 및 템플릿·검증기 정합 | [WS-ADR-0003](../02.decisions/0003-common-document-contract-v9.md), [WS-ADR-0013](../02.decisions/0013-registry-common-form-model.md), [WS-ADR-0015](../02.decisions/0015-registry-schema-version-semver.md) |
| [REQ-0003-FR-0014](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 단계별 목적 경계 유지 및 병렬 Release 계열 금지 | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0018](../02.decisions/0018-shared-vocabulary-and-workspace-ownership.md), [WS-ADR-0020](../02.decisions/0020-design-in-the-spec-package-and-document-lifecycles.md)(제안) |
| [REQ-0003-FR-0015](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 처분 전 의미 승계 및 수동 소비자·보존·보류·권한 검토 | [WS-ADR-0010](../02.decisions/0010-manual-document-disposition-review.md), [WS-ADR-0011](../02.decisions/0011-package-exit-shape-check.md) |
| [REQ-0003-FR-0019](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 패키지 로컬 Plan/Task 소유와 work residue ledger 분리 | [WS-ADR-0014](../02.decisions/0014-work-residue-ledger-amendment.md) |
| [REQ-0003-FR-0020](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Stage 03 종료 형태, Git 복구 증명 및 Stage 98 메타데이터 경계 | [WS-ADR-0008](../02.decisions/0008-unvalidated-archive.md), [WS-ADR-0010](../02.decisions/0010-manual-document-disposition-review.md), [WS-ADR-0011](../02.decisions/0011-package-exit-shape-check.md), [WS-ADR-0019](../02.decisions/0019-package-exit-and-current-namespace-identity.md) |
| [REQ-0003-FR-0021](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 참고·감사·데이터 산출물의 출처·관측시각·소유자 경계 | [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |
| [REQ-0003-FR-0023](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 안정 식별자·단조 증가 규칙·경로 대응 검증 | [WS-ADR-0003](../02.decisions/0003-common-document-contract-v9.md), [WS-ADR-0019](../02.decisions/0019-package-exit-and-current-namespace-identity.md) |
| [REQ-0003-FR-0027](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 수명주기 상태 전이 검증과 본문 의미·링크 검증 분리 | [WS-ADR-0010](../02.decisions/0010-manual-document-disposition-review.md) |
| [REQ-0003-FR-0032](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 공통 용어집과 K8s 로컬 용어집 분리 | [WS-ADR-0012](../02.decisions/0012-repository-vocabulary-in-knowledge-surface.md), [WS-ADR-0018](../02.decisions/0018-shared-vocabulary-and-workspace-ownership.md) |
| [REQ-0003-NFR-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 공식 1차 출처 추적 및 로컬 채택 구분 | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-IF-0001](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 동일 검토 단위 내 소유자 전환·단방향 링크·소비자 정리 | [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |

#### 제어 평면 및 시스템 경계

문서 시스템은 **Stage 99 기계 계약 평면**, **지속 정본 문서 계층(`00.workspace`, `01.requirements`, `05.operations`, `90.references`)**, **임시 작업 계층(`02.architecture`, `03.specs`)**, **비현행 아카이브(`98.archive`)** 로 구분된다.

```mermaid
flowchart LR
  subgraph S99["Stage 99 기계 계약 (docs/99.templates/)"]
    R["registry.json<br/>(SemVer 22.x · 8개 프로필 계열)"]
    C["01.contracts/<br/>5개 JSON Schema + 3개 계약 JSON"]
    T["02.templates/<br/>표준 마크다운·네이티브 템플릿"]
  end
  subgraph Tools["문서 도구 및 검증기 (scripts/)"]
    GEN["document-generator.py"]
    PROF["validate-markdown-profiles.py"]
    LINK["validate-links-and-owners.py<br/>+ document-backlinks.py"]
    LIFE["validate-document-lifecycle.py"]
    RES["validate-work-residue-ledger.py"]
    ARC["validation/archive_metadata.py"]
  end
  subgraph Docs["문서 트리 (docs/)"]
    D00["00.workspace (W 기준선 + WS-AD)"]
    D01["01.requirements (REQ)"]
    D02["02.architecture (임시 설계 · PROD-ADR)"]
    D03["03.specs (열린 변경 패키지 + residue ledger)"]
    D05["05.operations (가이드·정책·런북·인시던트)"]
    D90["90.references (3계층 참고 팩)"]
    D98["98.archive (공식 폐기 지속 기록)"]
  end
  R --> GEN
  T --> GEN
  C --> PROF
  R --> PROF
  R --> LINK
  R --> LIFE
  GEN --> Docs
  PROF --> Docs
  LINK --> Docs
  LIFE --> Docs
  RES --> D03
  ARC --> D98
```

| Architecture ID | Constraint | Affected Components |
| --- | --- | --- |
| DOC-ARCH-001 | `docs/99.templates/registry.json`이 경로 패턴, 프로필, 공통 양식(`common_forms`), frontmatter 키·방언, 수명주기 도메인, `policy_rule_ids`, `relationship_contract`, `reference_contract`의 단일 기계 정본이다 (`AUTHOR-R021`). | `docs/99.templates/registry.json`, `scripts/document_contracts.py` |
| DOC-ARCH-002 | 모든 추적 링크는 인용하는 하위/현행 문서에 1회만 단방향으로 기록하며, 역링크는 `scripts/document-backlinks.py`로 필요 시 파생한다 (`AUTHOR-R006`, `REQ-0003-IF-0001`). | `docs/**`, `scripts/document-backlinks.py`, `scripts/validate-links-and-owners.py` |
| DOC-ARCH-003 | 지속 문서(`00.workspace`, `05.operations`, `.agents`)는 `docs/02.architecture/`, `docs/03.specs/`, `docs/98.archive/<file>`로 Markdown 링크를 걸 수 없다 (`REF-001`, `LINK-DURABLE-EPHEMERAL`). | `docs/99.templates/01.contracts/reference-contract.json`, `scripts/validate-links-and-owners.py` |
| DOC-ARCH-004 | `docs/98.archive/`는 문서 인벤토리·본문 프로필 검증 대상에서 제외하되, README/AGENTS/CLAUDE 외 아카이브 기록은 `status: "deprecated"`, `archived_at`, `archive_reason`, `superseded_by` 메타데이터를 필수 검증한다 (`DOCLIFE-R020`). | `docs/98.archive/`, `scripts/validation/archive_metadata.py`, `scripts/validation/registry.json` |
| DOC-ARCH-005 | `docs/03.specs/work-residue-ledger.json`은 미종결 인계·충돌·채택·조사 잔여 포인터만 보유하며, 실행 상태·증거·수용 판정은 Task가 단독 소유한다 (`WS-ADR-0014`). | `docs/03.specs/work-residue-ledger.json`, `scripts/work-residue-ledger.py`, `scripts/validate-work-residue-ledger.py` |

#### 구성 요소와 인터페이스

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| 문서 생성 CLI (`document-generator.py`) | `docs/99.templates/registry.json`, `02.templates/` | 작성자 및 에이전트 | [AUTHOR-R002](../../03.process/0002-document-authoring.md#requirements) | 미등록 경로, 중복 프로필, 잘못된 식별자 번호는 생성을 거절한다. |
| Frontmatter YAML 1.2 로더 (`frontmatter_yaml.py`) | 거버넌스 Markdown 파일 | `validate-markdown-profiles.py`, `validate-document-lifecycle.py` | [AUTHOR-R004](../../03.process/0002-document-authoring.md#requirements), `01.contracts/frontmatter.schema.json` | 쌍따옴표 누락(`FM-QUOTE`), 키 순서 위반, 미허용 키(`layer`, `retained_form`)를 fail-closed로 거절한다. |
| 교차 링크·소유자·요구사항 커버리지 검증기 | `validate-links-and-owners.py` | 로컬 QA (`qa.py`), PR `style-pr` | [AUTHOR-R006](../../03.process/0002-document-authoring.md#requirements), `reference-contract.json` | 깨진 상대 경로·앵커, `REF-001` 위반, AD/Spec 미인용 `REQ-*` 멤버(`REQUIREMENT-COVERAGE`)를 실패 처리한다. |
| 수명주기·패키지 종료 형태 검증기 | `document_lifecycle.py`, `validate-document-lifecycle.py` | 로컬 `staged` QA, PR `style-pr` | [DOCLIFE-R001~R024](../../03.process/0003-document-lifecycle.md#requirements), [WS-ADR-0011](../02.decisions/0011-package-exit-shape-check.md) | 불법 상태 전이, 버전 다운그레이드, 규칙 ID 누락/재활성, 잘못된 Stage 03 패키지 종료(`LIFECYCLE-PACKAGE-EXIT`)를 거절한다. |
| 아카이브 메타데이터 검증기 | `scripts/validation/archive_metadata.py` | `repository-quality` (`scripts/validation/repository/quality.py`) | [DOCLIFE-R020](../../03.process/0003-document-lifecycle.md#requirements) | 아카이브 기록의 필수 4개 메타데이터 누락 시 `ARCHIVE-METADATA`로 거절한다. |
| 잔여 작업 원장 계약 | `docs/03.specs/work-residue-ledger.json` | `validate-work-residue-ledger.py`, `work-residue-ledger.py` | [WS-ADR-0014](../02.decisions/0014-work-residue-ledger-amendment.md), `work-residue-ledger.schema.json` | Task `Residue Handoff` 표와의 불일치, `EVD-###` 없는 종결, Markdown/JSON 편측 기록을 거절한다. |

#### 실행·수명주기 관점

```mermaid
stateDiagram-v2
  [*] --> draft : 신규 생성 (0.1.0)
  draft --> in_review : 검토 요청
  in_review --> approved_or_active : 승인/확정 (1.0.0)
  in_review --> draft : 수정 반려
  approved_or_active --> in_review : 범위 변경·상충 발견
  approved_or_active --> disposed : 수동 처분 검토 완료 (DOCLIFE-R014/R015)
  approved_or_active --> archived : 공식 폐기 지속 기록 (DOCLIFE-R020)
  disposed --> [*]
  archived --> [*]
```

- **생성·개정**: 신규 문서는 `0.1.0`/`draft`(또는 프로필 초기 상태)로 시작하고, 첫 안정 승인 시 `1.0.0`으로 올린다(`AUTHOR-R015`). 확정된 ADR의 충돌 조항은 운영자 승인과 Task 기록 하에 인플레이스 개정할 수 있다(`AUTHOR-R013`).
- **최초 기록 승인 예외(`DOCLIFE-R006`)**: 동일 패키지 Spec·Plan이 사전 일괄 검토와 사용자 승인을 거쳐 처음 Git에 기록될 때만 Task `Results`의 SHA-256 영수증으로 `approved` 최초 기록을 허용한다.
- **처분 vs 아카이브(`DOCLIFE-R024`)**: 완료된 Stage 03 패키지는 지속 계약을 정본으로 승격한 뒤 `commit:path` 복구 증명 없이 트리를 떠나며(`WS-ADR-0019`), 그 외 일반 삭제는 도달 가능한 Git 객체 바이트 일치 복구 증명을 요구한다(`DOCLIFE-R015`). 감사·보안·이력상 보존이 필요한 공식 폐기 지속 문서만 `docs/98.archive/` 바로 아래로 이동한다(`DOCLIFE-R019`/`R020`).

#### 품질 속성 및 제약

| Quality attribute | Stimulus | Environment | Response | Measure |
| --- | --- | --- | --- | --- |
| 스키마 정합성 | Stage 99 레지스트리·템플릿·계약 수정 | `docs/99.templates/` + `tests/` | 레지스트리, 스키마, 템플릿, 검증기가 단일 기준선(`22.x`)으로 일치 | `validate-document-contract-registry.py` 및 문서 계약 테스트 PASS |
| 식별자 안정성 | 신규 문서 생성 또는 경로 이동 | Git 인덱스 vs `main` 기준선 | 신규 ID는 계열 최댓값을 초과하며, 이동(`DOCLIFE-R023`)은 ID·규칙 ID를 보존 | `validate-document-lifecycle.py --mode strict` PASS |
| 언어 일관성 | 신규/개정 문서 작성 | 한국어 기본(W/AD/ADR/운영/참고/README), 영어 기본(Stage 01/03·`.agents/governance/`·에이전트 요구) | `AUTHOR-R016` 및 `scripts/document_language.py` 규칙 준수 | `validate-markdown-profiles.py --mode strict` 언어 위반 0건 |
| 처분 안전성 | 현행 문서 삭제 또는 아카이브 이동 | Stage 01~03, 00.workspace, 98.archive | 소비자 승계·보류·권한·복구 증적 없는 삭제를 방지 | Task 처분 기록 + `LIFECYCLE-PACKAGE-EXIT` + `ARCHIVE-METADATA` PASS |

**트레이드오프**: 엄격한 Stage 99 프로필·헤딩·링크 경계는 작성 시 초기 규율을 요구하지만, 문서 구조 드리프트와 고아 참조를 자동 검출해 대규모 정리 비용을 줄인다.

## 관계와 출처

### 관련 문서

- [WS-AD-0001 워크스페이스 작업 시스템 통합 아키텍처](./0001-workspace-agent-governance-platform.md)
- [SDLC 정책](../../03.process/0001-sdlc.md)
- [문서 작성 정책](../../03.process/0002-document-authoring.md)
- [문서 수명주기 정책](../../03.process/0003-document-lifecycle.md)
- [Stage 99 양식 안내](../../../99.templates/README.md)
- [Stage 98 아카이브 인덱스](../../../98.archive/README.md)

### 외부 근거

- ISO 15489-1 (기록관리 폐기·보존 원칙) — [DOCLIFE-R020](../../03.process/0003-document-lifecycle.md#requirements)의 공식 폐기 지속 기록 경계 참고.
