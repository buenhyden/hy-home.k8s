---
title: "02.architecture/02.decisions (Product ADR)"
version: "1.3.0"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-31"
---

# 02.architecture/02.decisions (Product ADR)

## 내용 계약

### 본문과 규칙

#### Responsibility

##### Purpose

> 제품(로컬 k8s GitOps 플랫폼) 아키텍처 선택의 맥락, 대안, 결과를 보존하는 ADR collection이다.

이 경로는 아직 구현하지 않은 플랫폼 결정을 기록하는 임시 설계 collection이며 영구 운영 정본이 아니다. 구현한 결정은 [Stage 02 transfer](../../00.workspace/03.process/0003-document-lifecycle.md#stage-02-transfer)에 따라 의미를 옮긴 뒤 이곳을 떠난다.
문서 체계, 에이전트 거버넌스, QA·CI, Git·릴리스처럼 작업 방식 자체에 대한 결정은
[작업 시스템 ADR](../../00.workspace/02.architecture/02.decisions/README.md)이 소유한다.
각 ADR은 하나의 결정, 그 맥락, 대안, 결과를 보존해 이후 운영 정책이 같은 근거를 공유하게 한다.

###### Collection Readers

이 README의 주요 독자:

- Platform Architects
- Platform Engineers
- Operators

###### Inputs and Outputs

<a id="in-scope"></a>

**In Scope**

- 중요한 기술 결정 1건을 다루는 ADR
- 맥락, 결정, 비목표, 대안, 결과
- 관련 Requirement Package/AD/Spec/Plan/Operations 링크

<a id="out-of-scope"></a>

**Out of Scope**

- 상세 구현 설계
- 운영 절차와 장애 대응 단계
- 장문의 제품 배경 설명

##### Excluded Responsibilities

이 collection은 상세 구현 설계, 운영 절차와 장애 대응 단계, 장문의 제품 배경 설명을 소유하지 않는다. 각 ADR은 중요한 기술 결정 1건만 다루며, 각 ADR의 승인·대체 상태는 해당 문서의 frontmatter가 소유한다.

#### Current Contents

##### Paths

지금은 열려 있는 결정이 없다. 구현된 `PROD-ADR-0001`~`PROD-ADR-0025`는 2026-12-31에 의미를 아래 문서로 옮긴 뒤 운영자 승인을 받아 삭제했다. 원문의 커밋과 경로는 삭제한 커밋의 메시지에 있다. 새 ADR을 추가하면 이 표에 경로와 역할을 적는다.

| Path | Purpose |
| --- | --- |
| [운영 정책](../../05.operations/02.policies/README.md) | 통제를 가진 구현된 결정의 이유와 버린 대안 |
| [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md#decisions-in-force) | 통제를 가진 정책이 없는 구현된 결정 |

##### Owners

이 README는 분류 표를 따로 두지 않는다.

#### Usage

##### Entry Points

1. 결정의 상위 요구와 참조 구조를 `01.requirements/`, `../01.descriptions/`에서 확인한다.
2. 새 ADR은 `../../99.templates/02.templates/02.architecture/product-architecture-decision.template.md`에서 시작하고, canonical target pattern은 `docs/02.architecture/02.decisions/####-<short-title>.md`다.
3. `Accepted` ADR의 승인 목표, GitOps manifest의 현재 선언, 관측한 런타임 결과를 구분한다. 목표와 선언이 다르면 현재 구현과 미적용 범위를 표시하고, 런타임 판단은 관측 근거에 연결한다.
4. ADR이 구현 또는 운영 계약을 바꾸면 같은 변경에서 `05.operations/02.policies/`의 지속 owner를 갱신하고, 의미를 Spec이나 ADR에 의존시키지 않는다.
5. 새 ADR 번호는 비교 기준에 있는 같은 종류의 모든 번호보다 커야 하며, 기존 문서의 번호는 바꾸지 않는다([문서 수명주기 정책](../../00.workspace/03.process/0003-document-lifecycle.md)).

###### Relative Link Rules

이 README의 링크 기준 위치는 `docs/02.architecture/02.decisions/`다.

- 같은 폴더의 ADR 문서는 `./`로 시작한다.
- sibling AD stage는 `../01.descriptions/`로 연결한다.
- upstream/downstream docs stage는 `../../01.requirements/`, `../../03.specs/`, `../../05.operations/`로 연결한다. Retired Stage 04 execution route는 current link target으로 사용하지 않는다.
- 새 ADR의 실제 Markdown 링크는 최종 ADR 파일 위치 기준으로 다시 계산하고, placeholder target은 code literal로 남긴다.

###### Upstream and Downstream

- [Architecture README](../README.md)
- [02.architecture/descriptions](../01.descriptions/README.md)
- 03.specs
- [05.operations/policies](../../05.operations/02.policies/README.md)
- [Archive Index](../../98.archive/README.md)

###### Policy and Templates

- [99.templates ADR Template](../../99.templates/02.templates/02.architecture/product-architecture-decision.template.md)

##### Checks

1. 이 log에는 superseded·retired·deprecated 상태의 ADR을 두지 않는다. 결정 전체를 대체할 때는 새 ADR의 `supersedes`와 Traceability에 이전 ID를 적는다. [문서 수명주기 정책](../../00.workspace/03.process/0003-document-lifecycle.md)의 처분 조건을 확인한 뒤 같은 변경에서 삭제한다. 일부 조항만 개정할 때는, 현재 요구와 충돌하는 조항이면 운영자가 승인한 개정을 기존 ADR에 직접 반영하거나([AUTHOR-R013](../../00.workspace/03.process/0002-document-authoring.md#requirements)), 기존 ADR을 보존하고 새 ADR에 개정 범위를 적는다.
2. ADR의 보존·복구와 처분 조건은 [문서 수명주기 정책](../../00.workspace/03.process/0003-document-lifecycle.md)의 DOCLIFE-R014와 DOCLIFE-R015를 따른다. 끝난 Stage 03 package의 종료 조건은 DOCLIFE-R008이 소유한다.
