---
title: "Design in the Spec Package and Document Lifecycles"
version: "0.1.0"
type: "workspace/architecture-decision"
status: "proposed"
owner: "platform"
updated: "2026-12-31"
artifact_id: "WS-ADR-0020"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-31"
---

# WS-ADR-0020: Design in the Spec Package and Document Lifecycles

## 문서 개요

### 목적과 독자

문서 작성자, 검토자와 운영자가 아직 구현하지 않은 설계를 어디에 두는지, 문서 종류마다 어떤 상태를 쓰는지, 그리고 왜 그렇게 정했는지 확인할 때 읽는다. 선택은 [결정 내용](#decision)에 있다.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

2026-12-31에 확인한 사실은 다음과 같다.

- 구현된 제품 설계와 결정이 현재 문서로 옮겨진 뒤 `docs/02.architecture/`에는 안내문 5개만 남았다. 추적 파일 78개가 그 폴더, 양식이나 식별자를 읽는다.
- 설계와 그것을 만드는 Spec이 다른 폴더에 있어 승인, 갱신과 제거를 두 곳에서 맞춰야 했다.
- Spec 양식은 설계가 필요한지 묻지 않는다. 답이 없으면 필요 없던 것인지 빠뜨린 것인지 알 수 없다.
- 같은 성격의 문서가 서로 다른 상태 이름을 쓴다. 작업환경의 기술서는 `active`, 결정 기록은 `accepted`가 효력이 있는 상태다.

<a id="decision-scope"></a>

##### 결정 범위

구현 전 설계의 자리, 설계가 필요한지 답하는 의무, 비게 되는 stage 번호와 식별자, 문서 언어, 그림의 형식, 문서 종류별 상태, 끝난 package의 검사 예외를 정한다. 소비자는 SDLC·문서 작성·수명주기 정책, Stage 99 registry와 양식, 문서 검증기, 역할과 Skill, 폴더별 안내문이다.

운영 통제, Kubernetes 매니페스트, 정책 코드와 규칙 ID의 부여 방식, 완료된 기록의 문장은 바꾸지 않는다.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| `docs/02.architecture/`를 비운 채 유지 | 바꿀 것이 없다. | 설계와 Spec이 계속 떨어져 있고, 빈 폴더를 위한 양식과 검사를 관리한다. | 버림: 문제를 그대로 둔다. |
| 설계를 `spec.md`에 함께 적음 | 문서가 하나다. | 바꿀 내용과 만드는 방법이 섞여, 구조만 바뀌어도 변경 계약을 다시 승인한다. | 버림: 두 물음의 승인 시점이 다르다. |
| 모든 Spec에 `design.md`를 요구 | 빠뜨릴 수 없다. | 구조를 바꾸지 않는 변경도 빈 문서를 만든다. | 버림: 필요한지 답하게 하는 것으로 충분하다. |
| 필요한 Spec만 같은 package에 `design.md`를 둠 | 한 번의 승인, 갱신과 제거가 둘을 함께 다룬다. | 여러 Spec이 쓰는 설계는 번호로 가리키고 마지막 Spec까지 남겨야 한다. | 선택 |

##### 대안 설명

네 대안 모두 구현된 구조를 `docs/00.workspace/02.architecture/`에 두는 점은 같다. 다른 것은 아직 구현하지 않은 설계의 자리다.

##### 비교와 배제 근거

설계는 그것을 만드는 변경과 함께 생기고 함께 끝난다. 그래서 수명이 같은 package에 두는 대안만 승인과 제거를 한 곳에서 맞춘다.

함께 정한 세 가지에서도 버린 안이 있다.

- **번호:** stage 번호를 다시 매기는 안은 버렸다. 지난 기록의 뜻이 달라지기 때문이다.
- **언어:** 양식과 문서를 번역하는 안은 버렸다. 저장소가 언어 구분을 이미 정했기 때문이다.
- **그림:** 설계마다 SVG를 만드는 안은 버렸다. 설계가 package와 함께 지워지면 그림도 버려지기 때문이다.

#### 선택과 근거

<a id="decision"></a>

##### 결정 내용

1. **설계의 자리.** 아직 구현하지 않은 구조와 그 결정은 그것을 만드는 Spec package의 `design.md`에 둔다. 한 package에 하나이며 필요한 때만 만든다. 구현 Task를 완료하기 전에 계속 유효한 내용을 현재 문서로 옮긴다. 설계 파일은 package를 정리할 때 함께 지우며, 그 뒤에는 Git 이력에서 찾는다. 설계는 Spec과 함께 검토하고 Plan보다 먼저 승인한다. 승인 기록에는 Spec, Plan과 함께 설계의 식별자와 SHA-256을 적는다. 첫 기록부터 `approved`인 설계는 Spec, Plan과 함께 승인받아 기록할 때만 허용한다. 다른 package의 설계는 링크하지 않고 식별자로 가리킨다. 다른 현재 Spec이 쓰는 설계가 있는 package는 지울 수 없으며, 검사가 이를 거절한다.
2. **답할 의무.** 이 물음을 더하는 변경이 병합된 뒤 `draft`를 벗어나는 Spec은 설계가 필요한지 답한다. 필요하면 설계를 가리키고, 필요 없으면 까닭을 적는다. 부품의 경계나 인터페이스의 소유, 의존 방향, 경계에 있는 기술이나 외부 의존, 승인된 품질의 맞바꿈, 새 지시 표면·문서 종류·stage 가운데 하나라도 정하면 설계가 필요하다.
3. **비는 번호.** `docs/02.architecture/`를 없앤다. stage 번호 02와 식별자 `PROD-AD`, `PROD-ADR`은 다시 쓰지 않는다. 지난 기록에 적힌 것은 고치지 않는다.
4. **언어.** 요구사항, Spec, 설계, Plan과 Task는 영어로 쓰고, 다른 종류는 registry의 기본 언어를 따른다. 양식의 작성 안내는 그 양식이 만드는 문서의 언어로만 쓴다.
5. **그림.** 설계의 그림은 Mermaid 코드 블록만 쓴다. `docs/00.workspace/`의 그림은 원본과 SVG를 함께 검사하는 형식만 쓴다.
6. **상태.** 성격이 같은 문서는 같은 상태를 쓴다. 작업환경의 기술서와 결정 기록은 정책과 같은 상태를 쓰고, 이미 `accepted`인 결정 기록은 본문을 바꾸지 않고 `active`로 옮긴다. 요구사항에는 `superseded`와 `retired`를, Spec·설계·Plan과 회고에는 `superseded`를 더한다. 인시던트는 `detected`를 `open`으로 바꾸고 `closed`를 더한다. 참고 기록에서는 `retired`를 뺀다. 평가 기록은 `draft`, `approved`, `active`, `completed`, `cancelled`를 쓴다. 상태와 전이는 registry가 가지고, 수명주기 정책은 그 뜻을 표 하나로 설명한다. 거절된 결정은 따로 남기지 않고, 고른 결정의 "검토한 대안"에 적는다.
7. **끝난 요구사항.** `superseded`나 `retired`가 된 요구사항은 `docs/98.archive/`로 옮긴다. 보관한 요구사항의 `status`는 WS-ADR-0008대로 `deprecated`로 적고, 둘 가운데 무엇이었는지는 `archive_reason`에 적는다. Spec, 설계, Plan과 Task는 지금처럼 package와 함께 Git 이력으로 떠난다.
8. **검사의 예외.** 모든 Task가 끝난 package에서도, 현재 후속 문서가 대체 대상으로 적은 Spec, 설계나 Plan을 `approved`에서 `superseded`로 바꾸는 편집은 허용한다. `status`, `version`, `updated`만 바뀌어야 한다. 그 밖의 편집은 계속 거절한다.

이 결정을 다시 볼 조건은 다음과 같다: 한 설계를 여러 package가 함께 쓰는 일이 잦아져 번호로 가리키는 방식이 불편해질 때, 또는 package보다 오래 사는 설계가 필요해질 때.

##### 권한과 효력

운영자가 2026-12-31에 이 방향을 정하고, 이 내용을 담은 변경 계약과 계획을 승인했다. 이 기록은 `proposed`이며 그 자체로 실행 권한이 아니다. 운영자가 수용하면 `accepted`가 되고, 그 뒤에 정책, 양식과 검사를 고친다. 그때까지는 현재 정책이 효력을 가진다. 준수는 문서 프로필, 링크와 수명주기 검사, 그리고 독립 검토로 확인한다.

**앞선 결정의 개정**

운영자가 승인한 변경 계약은 개정할 결정으로 WS-ADR-0011만 적었다. 다른 결정에 대한 개정은 그 뒤에 찾은 것이며, 이 기록을 수용할 때 함께 승인된다. 아래 조항만 바꾸고, 각 결정의 다른 조항은 그대로 유효하다.

- [WS-ADR-0001](0001-authority-first-sdlc-and-agent-governance-convergence.md)
  - Stage 02를 제품 설계의 자리로 적은 조항.
  - Stage 03 package의 구성을 `spec.md`, `plan.md`와 Task로 한정하고 상설 `design.md`를 두지 않는다는 조항. `tests.md`, `agent-design.md`, `data-model.md`와 단일 `tasks.md`를 두지 않는 것은 그대로다.
  - Spec이 기술적 접근을 가진다는 조항. 설계가 있으면 구조와 구조에 관한 선택은 `design.md`가 가지고, 없으면 지금처럼 Spec이 가진다.
  - 요구사항과 기술서를 한 상태 묶음으로, 결정 기록을 정책과 다른 묶음으로 적은 조항과 registry에 `superseded` 상태가 없다는 조항. 기술서와 결정 기록은 정책과 같은 상태를 쓴다.
- [WS-ADR-0002](0002-current-corpus-retention-and-validation-ownership.md)
  - 제품 결정과 기술서를 Stage 02의 임시 설계로 적은 조항. 끝난 뒤 지속 소유자로 옮긴다는 뜻은 `design.md`에 그대로 적용한다.
  - 문서를 대체할 때 문서마다 보관 기록을 만들지 않고 Git에 맡긴다는 조항. 요구사항은 예외로 `docs/98.archive/`에 옮긴다.
- [WS-ADR-0008](0008-unvalidated-archive.md): 감사, 보안이나 이력에 필요한 문서만 보관한다는 조항. `superseded`나 `retired`가 된 요구사항은 이력에 필요한 것으로 보고 모두 보관한다.
- [WS-ADR-0010](0010-manual-document-disposition-review.md)
  - 결정 7과 "권한과 효력"에서 첫 기록 승인을 Spec과 Plan에만 허용한 조항. 설계가 있으면 설계도 포함한다.
  - 결정 6에서 소비자 확인을 검사가 강제하지 않는다는 조항. 다른 현재 Spec이 식별자로 가리키는 설계가 있는 package의 삭제만 검사가 거절한다. 나머지 소비자, 보존 요구와 권한의 확인은 그대로 사람이 한다.
- [WS-ADR-0011](0011-package-exit-shape-check.md)
  - 결정 1의 R4. 편집을 거절하는 대상에 설계를 더하고, 위 8번의 예외를 둔다.
  - 결정 3에서 변경 하나의 모양만 보고 소비자를 확인하지 않는다는 조항. 8번의 예외에서는 현재 후속 문서의 대체 관계를 읽고, package를 지울 때는 그 설계를 쓰는 다른 현재 Spec이 있는지 읽는다.
- [WS-ADR-0018](0018-shared-vocabulary-and-workspace-ownership.md): 결정 5 가운데 `docs/02.architecture/`가 아직 구현하지 않은 제품 설계와 결정을 가진다는 조항. 결정 6이 보존하는 식별자 계열 가운데 `PROD-`는 새로 부여하지 않는다.
- [WS-ADR-0019](0019-package-exit-and-current-namespace-identity.md): 결정 1 가운데 모든 Task가 끝난 package의 Spec과 Plan 편집을 계속 거절한다는 조항. WS-ADR-0011의 R4와 똑같이 바꾼다. 같은 결정에서 소비자 확인을 사람이 한다는 조항은 WS-ADR-0010의 결정 6과 똑같이 바꾼다.

앞선 결정들이 효력 있는 상태로 적은 `accepted`는, 기록을 옮긴 뒤 `active`로 읽는다. 새 결정 기록은 그때부터 `proposed`가 아니라 `draft`로 시작한다. 본문은 고치지 않는다.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [WS-ADR-0001](0001-authority-first-sdlc-and-agent-governance-convergence.md) | Stage 02의 역할, package의 구성과 `design.md`, Spec의 기술적 접근, 상태 묶음의 조항만 개정 | N/A — 지속 문서는 임시 Spec을 링크하지 않는다 |
| [WS-ADR-0002](0002-current-corpus-retention-and-validation-ownership.md) | 임시 제품 설계의 자리와 대체된 요구사항의 보관 조항만 개정 | N/A — 지속 문서는 임시 Spec을 링크하지 않는다 |
| [WS-ADR-0008](0008-unvalidated-archive.md) | 보관 대상에 대체되거나 끝난 요구사항을 모두 넣음 | N/A — 지속 문서는 임시 Spec을 링크하지 않는다 |
| [WS-ADR-0010](0010-manual-document-disposition-review.md) | 첫 기록 승인에 설계를 포함하고, 쓰이는 설계의 삭제만 검사가 막음 | N/A — 지속 문서는 임시 Spec을 링크하지 않는다 |
| [WS-ADR-0011](0011-package-exit-shape-check.md) | 결정 1의 R4에 설계와 예외 하나를 더하고, 결정 3에 읽는 관계 둘을 더함 | N/A — 지속 문서는 임시 Spec을 링크하지 않는다 |
| [WS-ADR-0018](0018-shared-vocabulary-and-workspace-ownership.md) | 결정 5의 `docs/02.architecture/` 조항과 결정 6의 `PROD-` 신규 부여만 개정 | N/A — 지속 문서는 임시 Spec을 링크하지 않는다 |
| [WS-ADR-0019](0019-package-exit-and-current-namespace-identity.md) | 결정 1의 package 편집 거절에 WS-ADR-0011과 같은 예외를, 소비자 확인에 WS-ADR-0010과 같은 예외를 둠 | N/A — 지속 문서는 임시 Spec을 링크하지 않는다 |

#### 결정의 결과

##### 영향

- **좋아지는 것:** 한 변경의 계약, 설계와 순서를 한 폴더에서 읽고 한 번에 정리한다. 설계를 건너뛴 까닭이 남는다. 성격이 같은 문서는 같은 상태 이름을 쓴다.
- **감수하는 것:** 여러 Spec이 쓰는 설계의 package는 마지막 Spec까지 남는다. 설계를 고치면 설계, Spec과 Plan을 모두 다시 검토하고 승인받는다. 설계는 package와 함께 지우므로, 지금 Stage 02 문서에 요구하는 개별 복구 증명을 하지 않는다. 78개 파일을 옮기는 동안 여러 변경이 이어진다.
- **운영:** 클러스터와 매니페스트에는 영향이 없다. 끝난 설계는 트리가 아니라 Git 이력에서 찾는다.

##### 후속 조치

수용한 뒤 설계의 양식과 검사를 더하고, 남은 소비자를 옮긴 다음 `docs/02.architecture/`를 없앤다. 새 상태를 먼저 더하고 문서를 옮긴 뒤에 옛 상태를 뺀다.

## 적용과 확인

### 적용 방법

새 Spec을 쓰거나, 구현 전 설계의 자리를 정하거나, 문서의 상태를 바꿀 때 적용한다. 앞선 결정 일곱 개는 위의 개정과 함께 읽는다.

### 확인 기준

문서 프로필, 링크와 수명주기 검사가 형식과 관계를 확인한다. 설계가 충분한지, 옮기며 뜻을 잃지 않았는지는 검토가 확인한다.

## 관계와 출처

### 외부 근거

외부 자료는 채택하지 않았다. 운영자의 결정과 인용한 저장소 문서가 근거다.
