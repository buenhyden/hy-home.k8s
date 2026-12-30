---
title: "02.architecture/descriptions (AD)"
version: "2.0.0"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-30"
---

# 02.architecture/descriptions (AD)

## 내용 계약

### 본문과 규칙

#### Responsibility

##### Purpose

> 진행 중인 제품(로컬 k8s GitOps 플랫폼) 변경을 위한 임시 Architecture Description collection이다.

현재 구현 완료된 로컬 k3d GitOps 플랫폼 기준선 아키텍처는 [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)가, 작업 시스템 아키텍처는 [WS-AD-0001~0004](../../00.workspace/02.architecture/01.descriptions/README.md)가 정본으로 소유한다. 이 컬렉션은 진행 중인 대규모 제품 변경의 임시 설계 AD가 필요할 때만 사용하며, 확정된 지속 사실은 `WS-AD-0005`와 [05.operations/](../../05.operations/)로 승격한 뒤 처분한다(`DOCLIFE-R024`).

###### Collection Readers

이 README의 주요 독자:

- Platform Architects
- Platform Engineers
- Documentation Writers

###### Inputs and Outputs

<a id="in-scope"></a>

**In Scope**

- 진행 중인 제품 변경의 임시 시스템 경계·품질 속성·참조 아키텍처 초안 (`PROD-AD-####`)

<a id="out-of-scope"></a>

**Out of Scope**

- 확정된 워크스페이스 및 구현 완료 플랫폼 기준선 아키텍처 (`docs/00.workspace/02.architecture/01.descriptions/`)
- 단일 기술 결정 기록 (`../02.decisions/`)
- 세부 구현 파일 설계 (`docs/03.specs/`)
- 운영 정책 및 명령 절차 (`docs/05.operations/`)

##### Excluded Responsibilities

이 collection은 확정된 기준선 아키텍처, 단일 기술 결정 기록, 세부 구현 파일 설계, 운영 명령 절차를 소유하지 않는다. 확정된 기준선 아키텍처는 [00.workspace/02.architecture/01.descriptions/](../../00.workspace/02.architecture/01.descriptions/), 제품 기술 결정은 [../02.decisions/](../02.decisions/), 변경별 구현 계약은 `docs/03.specs/`, 운영 통제·절차는 [../../05.operations/](../../05.operations/)로 분리한다.

#### Current Contents

##### Paths

이전 임시 제품 AD(`PROD-AD-0001` Argo Rollouts, `PROD-AD-0002` Argo Notifications Slack, `PROD-AD-0003` 로컬 GitOps 플랫폼)는 2026-12-30에 지속 사실과 요구사항 추적성을 [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md)로 통합 승격한 뒤 수명주기 절차(`DOCLIFE-R014`/`R015`/`R024`)로 처분되어 현재 열려 있는 임시 제품 AD는 없다.

| Path | Purpose |
| --- | --- |
| [00.workspace/02.architecture/01.descriptions/](../../00.workspace/02.architecture/01.descriptions/) | 워크스페이스(`WS-AD-0001`~`0004`) 및 구현된 로컬 k3d GitOps 플랫폼(`WS-AD-0005`) 현행 기준선 아키텍처 정본 |
| [GDE-0005](../../05.operations/01.guides/0005-local-gitops-platform.md) | 로컬 GitOps 플랫폼 운영자 진입 및 소유 지도 가이드 |

##### Owners

이 README는 분류 표를 따로 두지 않는다.

#### Usage

##### Entry Points

1. 관련 [01.requirements/](../../01.requirements/) 문서를 먼저 읽어 요구사항 경계를 고정한다.
2. 진행 중인 제품 변경의 임시 AD가 필요할 때만 [product-architecture-description.template.md](../../99.templates/02.templates/02.architecture/product-architecture-description.template.md)에서 시작해 `docs/02.architecture/01.descriptions/####-<system-or-domain>.md`(`PROD-AD-####`)를 작성한다.
3. 주요 제품 기술 결정은 [../02.decisions/](../02.decisions/)에 별도 ADR로 연결한다.
4. 구현 계약은 `docs/03.specs/`에 둔다. AD는 Spec을 되돌려 인용하지 않으며 의미를 Spec에 의존하지 않는다.

###### Relative Link Rules

이 README의 링크 기준 위치는 `docs/02.architecture/01.descriptions/`다.

- 같은 폴더의 AD 문서는 `./`로 시작한다.
- sibling ADR stage는 `../02.decisions/`로 연결한다.
- upstream/downstream docs stage는 `../../00.workspace/`, `../../01.requirements/`, `../../03.specs/`, `../../05.operations/`로 연결한다.
- 새 AD의 실제 Markdown 링크는 최종 AD 파일 위치 기준으로 다시 계산하고, placeholder target은 code literal로 남긴다.

###### Upstream and Downstream

- [Architecture README](../README.md)
- [00.workspace/02.architecture/01.descriptions](../../00.workspace/02.architecture/01.descriptions/README.md)
- [01.requirements](../../01.requirements/README.md)
- [02.architecture/decisions](../02.decisions/README.md)
- `docs/03.specs/`
- [Archive Index](../../98.archive/README.md)

###### Policy and Templates

- [99.templates AD Template](../../99.templates/02.templates/02.architecture/product-architecture-description.template.md)

##### Checks

1. ADR 전체를 대체할 때는 후속 ADR의 `supersedes`와 Traceability가 이전 ID를 유지한다. 확정된 ADR의 충돌 조항 인플레이스 개정은 [AUTHOR-R013](../../00.workspace/03.process/0002-document-authoring.md#requirements)을 따르며, 삭제 전에는 [문서 수명주기 정책](../../00.workspace/03.process/0003-document-lifecycle.md)의 처분 조건을 확인한다.
