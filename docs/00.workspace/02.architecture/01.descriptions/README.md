---
title: "00.workspace/02.architecture/01.descriptions"
version: "2.0.0"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-30"
---

# 00.workspace/02.architecture/01.descriptions

## 내용 계약

### 본문과 규칙

#### Responsibility

##### Purpose

> 워크스페이스 작업 시스템(`WS-AD-0001`~`0004`)과 구현된 로컬 k3d GitOps 플랫폼(`WS-AD-0005`)의 기준선 Architecture Description collection이다.

이 컬렉션은 워크스페이스 전체 제어 평면(`WS-AD-0001`), 문서 거버넌스·계약·수명주기(`WS-AD-0002`), 에이전트·제공자·런타임(`WS-AD-0003`), 품질 검증·CI/CD·릴리스·환경(`WS-AD-0004`), 그리고 현재 구현된 로컬 k3d GitOps 플랫폼(`WS-AD-0005`)의 기준선 구조를 정본으로 소유한다.

###### Inputs and Outputs

<a id="in-scope"></a>

**In Scope**

- 워크스페이스 작업 시스템 통합 및 서브시스템별 기준선 AD (`WS-AD-0001`~`0004`)
- 구현 완료된 로컬 k3d GitOps 플랫폼 통합 기준선 AD (`WS-AD-0005`)

<a id="out-of-scope"></a>

**Out of Scope**

- 진행 중인 변경을 위한 임시 제품 설계 AD (`docs/02.architecture/01.descriptions/`)
- 개별 기술 결정 ADR (`../02.decisions/` 및 `docs/02.architecture/02.decisions/`)
- 운영 정책·실행 런북 (`docs/05.operations/`)

##### Excluded Responsibilities

진행 중인 제품 변경의 임시 설계는 `docs/02.architecture/01.descriptions/`, 개별 작업 시스템 결정은 [02.decisions/](../02.decisions/), 제품 플랫폼 결정 이력은 `docs/02.architecture/02.decisions/`, 운영 통제와 실행 절차는 [05.operations/](../../../05.operations/)가 소유한다.

#### Current Contents

##### Paths

| Path | Purpose |
| --- | --- |
| [0001-workspace-agent-governance-platform.md](./0001-workspace-agent-governance-platform.md) | `WS-AD-0001` — 워크스페이스 작업 시스템 통합 개요, 상위 제어 평면, `REQ-0003` 추적 허브 |
| [0002-document-governance-and-lifecycle-architecture.md](./0002-document-governance-and-lifecycle-architecture.md) | `WS-AD-0002` — 문서 거버넌스·Stage 99 기계 계약·링크 경계·수명주기·아카이브 아키텍처 |
| [0003-agent-governance-provider-and-runtime-architecture.md](./0003-agent-governance-provider-and-runtime-architecture.md) | `WS-AD-0003` — 중립 에이전트 거버넌스·3개 제공자(Claude/Codex/Antigravity) 어댑터·훅 가드·공유 런타임 저장소 아키텍처 |
| [0004-quality-ci-release-and-environment-architecture.md](./0004-quality-ci-release-and-environment-architecture.md) | `WS-AD-0004` — 로컬 QA·Git 훅·GitHub Actions CI·SemVer 릴리스·검증 환경 아키텍처 |
| [0005-local-k3d-gitops-platform.md](./0005-local-k3d-gitops-platform.md) | `WS-AD-0005` — 구현된 로컬 k3d GitOps 플랫폼(k8s) 통합 기준선 아키텍처(`REQ-0001`/`0002`/`0004` 추적), 리소스 연결망·배포 루프 도식과 [도식 관리 규칙](./0005-local-k3d-gitops-platform.md#diagram-maintenance) |
| [assets/](./assets/) | AD 본문의 Mermaid 원본에서 만든 SVG. 원본과 갱신 조건은 해당 AD가 소유한다 |

##### Owners

이 collection은 분류 표를 따로 두지 않는다.

#### Usage

##### Entry Points

1. 새 AD는 [ws-architecture-description.template.md](../../../99.templates/02.templates/00.workspace/ws-architecture-description.template.md)에서 시작한다.
2. 신규 AD는 `0.1.0` / `draft`로 작성한 뒤 검토를 거쳐 `1.0.0` / `active`로 승격한다.

###### Upstream and Downstream

- [Workspace architecture](../README.md)
- [Workspace decisions](../02.decisions/README.md)
- [01.requirements](../../../01.requirements/README.md)
- [05.operations](../../../05.operations/README.md)

###### Policy and Templates

- [Description form](../../../99.templates/02.templates/00.workspace/ws-architecture-description.template.md)
- [문서 작성 정책](../../03.process/0002-document-authoring.md)
- [문서 수명주기 정책](../../03.process/0003-document-lifecycle.md)

##### Checks

`WS-AD` 번호는 제품 `PROD-AD`와 따로 `0001`부터 매기며 재사용하지 않는다.
