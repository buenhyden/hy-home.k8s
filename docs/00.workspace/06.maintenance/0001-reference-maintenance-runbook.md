---
title: "Reference Maintenance Runbook"
version: "3.0.1"
type: "workspace/maintenance-guide"
status: "active"
owner: "platform"
updated: "2026-12-15"
artifact_id: "WS-MNT-0001"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-12"
---

# Reference Maintenance Runbook

## 문서 개요

### 목적과 독자

이 문서는 `docs/90.references/`의 Audit, Research, Data 비권위 참고 자료와
작업이 만든 일회성 `.workspace/` 자료를 추가·갱신·정리하는 운영자와 검토자의
유지보수 절차다.

### 책임과 적용 범위

platform이 이 절차를 유지한다. 참고 자료 내용의 사실과 출처는 각 문서가
소유하고, 이 문서는 절차만 소유한다. 공유 SQLite 저장소의 목적·TTL·정기 분석은
[context and memory](../../../.agents/governance/context-and-memory.md)가 소유한다.

## 내용 계약

### 입력과 전제

- **유형**: 저장소 문서 유지보수.
- **실행 경계**: 추적되는 저장소 파일과 로컬 정적 검증.
- **승인 경계**: 외부 publish, provider action, live cluster 변경, credential
  사용, 파괴적 Git 작업은 포함하지 않는다.
- 처분 대상은 보존·hold·권한과 복구 조건을 먼저 확인하고, 검증에는 검토한
  작업 트리와 최종 Git index를 구분해 사용한다.
- 문서 작성 규칙은 [document authoring](../03.process/0002-document-authoring.md),
  처분 규칙은 [document lifecycle](../03.process/0003-document-lifecycle.md)을 따른다.

### 본문과 규칙

#### 대상 자산과 보존 기간(TTL)

대상 자산과 보존 기간은 다음과 같다.

- `docs/90.references/`의 pack(`01.research/`, `02.audits/`, `03.data/`)과
  그 member. 지속 운영에 필요한 내용은 `docs/00.workspace/` 또는
  `docs/05.operations/` owner로 옮긴다. 최종 cutover 직후의 상태(네 README만 남음)는
  [DOCLIFE-R025](../03.process/0003-document-lifecycle.md)가 기록하며, 새 pack은 이 절차로 다시 만들 수 있다.
- 작업이 만든 `.workspace/<request-id>/`와 일회성 QA·도구. 필요한 결론을 현재
  owner로 옮긴 뒤 작업 종료 시 삭제한다.
- 공유 SQLite 저장소. 목적·TTL·정기 분석은 context and memory owner를 따르며,
  provider handler나 DB schema 구현은 이 절차에 복제하지 않는다.

이 절차를 쓰는 시점은 다음과 같다.

- 외부 조사 출처 또는 확인일을 갱신할 때
- 현재 소비자가 특정 출처·버전·적용 범위·한계의 재확인을 요구할 때
- 독립적인 Audit 또는 Data reference를 추가하거나 종료할 때
- Reference category, filename, router, consumer link를 바꿀 때
- 참고 자료가 현재 정책·요구·설계·절차를 중복하는지 재검토할 때

#### 정기 점검 및 분석 절차

1. 자료의 semantic owner를 분류한다.
   - Agent governance는 공통 거버넌스(`.agents/`)에, 사람과 agent가 함께 따르는 workspace 규칙은 `docs/00.workspace/`에 둔다.
   - 현재 요구와 아키텍처는 Stage 01/02에 둔다.
   - 구현 Spec/Plan/Task는 Stage 03에 둔다.
   - 운영 Guide/Policy/Runbook/Incident/Postmortem은 Stage 05에 둔다.
   - 출처 기반 비권위 Audit/Research/Data만 Stage 90에 둔다.
2. pack 경로와 template을 함께 선택한다.
   - Audit은 `02.audits/####-<slug>/`와
     [Audit Pack Template](../../99.templates/02.templates/90.references/audit-pack.template.md)을 사용한다.
   - Data는 `03.data/####-<slug>/`와
     [Data Pack Template](../../99.templates/02.templates/90.references/data-pack.template.md)을 사용한다.
   - Research는 `01.research/####-<slug>/`와
     [Research Pack Template](../../99.templates/02.templates/90.references/research-pack.template.md)을 사용한다.
   - 네 자리 번호는 category 안에서 고유해야 하고 slug는 날짜가 아닌 의미
     기반 kebab-case여야 한다. 관찰일은 본문 metadata에 둔다.
   pack은 router `####-<slug>/README.md`와 member `m####-<slug>.md`로 구성한다.
3. 현재 동작 또는 버전 사실을 매니페스트, 설정, workflow, lock, 코드에서
   확인하고, 어긋난 Stage 01/02 설명은 그 owner에서 바로잡는다. 확인되지 않은
   사실을 Reference의 현재 주장으로 게시하지 않는다. 현재 소비자가 특정
   출처·버전·적용 범위·한계를 요구하면 해당 출처만 날짜를 붙여 재확인한다.
   과거 게시 자료의 빈칸을 일괄 소급 보완할 의무로 삼지 않는다. Reference를
   실행 입력이나 mirror로 만들지 않는다.
4. pack 내부의 새 authored report는 category와 일치하는
   [Audit Reference](../../99.templates/02.templates/90.references/audit.template.md),
   [Data Reference](../../99.templates/02.templates/90.references/data.template.md),
   [Research Reference](../../99.templates/02.templates/90.references/research.template.md)
   template을 사용하고 provenance, observation date, authority boundary,
   freshness trigger를 작성한다. 각 주장에 출처, 관찰일, 검증 상태를 남기고
   공식·1차 출처를 우선한다. 게시된 member는 이후 이름·형식 변경에 맞춰
   고치지 않고 새 member나 날짜가 있는 addendum으로 보완한다.
5. pack router가 member를 정확히 나열하게 하고, category router와
   `docs/90.references/README.md`를 같은 변경에서 갱신한다. pack README는 member
   변경과 함께 stage한다(registry 검사가 staged와 worktree의 pack 집합을 비교한다).
   Stage 90 주장을 요구·결정·정책으로 제시하지 않고, 채택하는 Stage 01/02/05
   owner를 링크한다. 빈 category나 redirect 문서는 만들지 않는다.

| Step | Action | Expected Result | On Failure |
| --- | --- | --- | --- |
| 1 | 자료의 semantic owner를 분류한다. | Reference가 공통 거버넌스나 현재 Stage 01/02/03/05 owner를 대체하지 않는다. | 잘못된 분류는 redirect를 만들지 않고 동일 변경을 revert하거나 canonical owner에 새 수정으로 바로잡는다. |
| 2 | pack 경로와 template을 함께 선택한다. | 모든 pack 경로가 category별 `####-<slug>/` 규칙과 일치하는 template을 사용한다. | profile 또는 경로가 둘 이상에 맞거나 맞는 것이 없으면 생성을 멈추고 Stage 99 Registry와 category router의 owner를 확인한다. 임의의 새 경로나 template으로 우회하지 않는다. |
| 3 | 현재 동작 또는 버전 사실을 직접 구현 소스에서 확인하고 어긋난 Stage 01/02 설명은 그 owner에서 바로잡는다. | 현재 동작과 버전은 Stage 01/02 및 직접 구현 소스와 일치한다. | 직접 소스와 설명이 다르거나 원본을 확인할 수 없으면 현재 주장 게시를 멈추고 소스·설명 owner에게 정정 또는 관측을 넘긴다. 과거 Reference 본문은 현재 구현 근거로 대체하지 않는다. |
| 4 | pack 내부의 새 authored report는 category와 일치하는 template을 사용하고 provenance, observation date, authority boundary, freshness trigger를 작성한다. | 보존 자료의 출처, 확인일, freshness trigger가 명시되어 있다. | 출처·확인일·권위 경계가 누락되면 해당 report 게시를 멈추고 자료 owner가 원출처를 확인해 보완한다. 검증하지 않은 주장은 미관측으로 표시한다. |
| 5 | pack router가 member를 정확히 나열하게 하고 category router와 `docs/90.references/README.md`를 같은 변경에서 갱신한다. | pack, category, Stage router와 구성원 집합이 대조된다(Verification > Expected Results). | validator 실패 시 실패한 owner, router, link만 수정하고 무관한 문서를 일괄 재생성하지 않는다. |

#### 장애 복구 및 롤백 절차

1. 종료 대상의 current consumer를 canonical owner 또는 직접 저장소 소스로
   전환하고, 역사·감사·복구 소비자, 보존 가치, hold, 처분 권한을 확인한다.
   [Document Lifecycle Policy](../03.process/0003-document-lifecycle.md)에
   따라 판단과 승인 범위를 기존 Task에 기록한다. Git-history-only 방식은
   선택일 뿐 정상 작업의 필수 입력이 아니며(최종 cutover가 2026-12-12에 commit·tag 이력을
   초기화했다), 고르면 삭제·이동 전에 현재 처분할 원형과 일치하는 정확한 원문
   `commit:path`의 도달 가능성을 확인하고 임시 위치에 복구해 현재 원형의
   bytes와 비교한다. 미커밋 차이는 오래된 Git 객체로 보호되지 않는다. 해당 Task의
   Results 표나 다른 유형의 기존 관계·처분 기록에 복구 근거를 남긴 뒤 대상만
   처분한다.
   완료된 Stage 03 package의 종료는 이 절차가 아니라
   [Document Lifecycle Policy](../03.process/0003-document-lifecycle.md)의 package
   exit을 따른다. 지속 의무가 현재 owner에 있고 Stage 03 README가 같은 변경에서
   갱신되면 `commit:path` 복구 증거가 필요 없다(WS-ADR-0019).
   하나라도 미해결이면 그 처분만 보류하고 원형은 그대로 둔다. archive 본문은
   검증 대상이 아니며, 현재 문서는 archive 파일 대신 현재 owner를 링크한다.

   작업이 끝나면 작업이 만든 `.workspace/<request-id>/`와 일회성 QA·도구는 필요한 결론을
   현재 owner로 옮긴 뒤 삭제한다. 참고 폴더(`docs/90.references/`)를 초기화하기
   전에 영속 지식을 채택 owner로 먼저 승격한다. 공유 SQLite 저장소는 목적, TTL,
   정기 분석을 [context and memory](../../../.agents/governance/context-and-memory.md)
   owner에 맞춰 유지하며, provider handler나 DB schema 구현은 이 절차에 복제하지 않는다.

   다음 조회 예시는 보존 대상으로 판정된 공개 저장소 문서에만 사용한다.
   `DISPOSITION_COMMIT`은 검토한 전체 커밋 ID, `DISPOSITION_PATH`는 현재
   원형의 저장소 상대 경로, `DISPOSITION_TARGET_REF`는 원문을 보존할
   대상 ref로 같은 셸에서 설정한다. 이 값과 처분 권한·hold를 먼저 검토한다.
   명령은 원형을 바꾸지 않고 임시 디렉터리에만 복구하며 본문을 출력하지 않는다.
   이 작업의 실제 처분이나 복구 실행을 뜻하지 않는다.

   ```bash
   (
     set -eu
     : "${DISPOSITION_COMMIT:?full reviewed commit required}"
     : "${DISPOSITION_PATH:?reviewed repository-relative path required}"
     : "${DISPOSITION_TARGET_REF:?retained target ref required}"
     test -f "$DISPOSITION_PATH"
     test ! -L "$DISPOSITION_PATH"
     git ls-files --error-unmatch -- "$DISPOSITION_PATH" >/dev/null
     git cat-file -e "${DISPOSITION_COMMIT}^{commit}"
     git merge-base --is-ancestor "$DISPOSITION_COMMIT" "$DISPOSITION_TARGET_REF"
     git cat-file -e "${DISPOSITION_COMMIT}:${DISPOSITION_PATH}"
     proof_dir=$(mktemp -d)
     trap 'rm -f -- "$proof_dir/restored"; rmdir -- "$proof_dir"' EXIT
     git cat-file blob "${DISPOSITION_COMMIT}:${DISPOSITION_PATH}" > "$proof_dir/restored"
     cmp -s -- "$DISPOSITION_PATH" "$proof_dir/restored"
   )
   ```

   모든 명령이 종료 코드 0이면 대상 ref에서 커밋과 원문 객체에 도달하고,
   임시 복구 bytes가 현재 원형과 같다. 객체·ref 부재, 접근 오류, 원형과
   복구본의 차이, 미확인 hold 또는 권한은 해당 처분 `DEFER`다. 여기서 확인한
   도달성은 입력한 로컬 ref에 한정되므로 원격 보존은 별도 관측 없이 주장하지
   않는다. Git 객체와 현재 원형의 해시, 검사 대상 ref, 명령 결과를 기존
   Task의 Results 표에 남긴다. 문서 본문은 로그에 복사하지 않는다.

| Step | Action | Expected Result | On Failure |
| --- | --- | --- | --- |
| 6 | 종료 대상의 current consumer를 canonical owner 또는 직접 저장소 소스로 전환하고 소비자, 보존 가치, hold, 처분 권한을 확인한다. | Git-history-only 처분이면 현재 원형과 일치하는 정확한 `commit:path`의 도달성과 임시 복구 bytes 일치를 기록했다. | 하나라도 미해결이면 그 처분만 보류하고 원형은 그대로 둔다. 객체·ref 부재, 접근 오류, 차이, 미확인 hold 또는 권한은 해당 처분 `DEFER`이며, 도달성이나 bytes 일치가 확인되지 않으면 처분하지 않고 문서 소유자에게 넘긴다. |

- 잘못된 분류는 redirect를 만들지 않고, 동일 변경을 revert하거나 canonical
  owner에 새 수정으로 바로잡는다.
- 종료된 본문은 Git에서 정확한 경로와 commit을 확인해 복구하며,
  현재 Stage에 되살리기 전 고유 목적과 consumer를 다시 검토한다.

- validator 실패 시 실패한 owner/router/link만 수정하고 무관한 문서를
  일괄 재생성하지 않는다.

- Git 원문 도달성이나 bytes 일치가 확인되지 않으면 처분하지 않고 문서
  소유자에게 넘긴다. 운영 연락 담당자는
  [Stage 05 운영 담당자](../../05.operations/README.md#owners)를 따른다.
  담당자 지정만으로 문서 처분 승인이나 보호 작업 실행 권한이 생기지 않는다.

#### 중단 조건(Stop Conditions)

Steps 표의 On Failure에 따라 경로·profile 불명확, 직접 출처와 설명의 충돌,
출처·확인일·권위 경계 누락 시 해당 작성·게시를 멈춘다. 처분의 미확인 소비자·hold·
권한·복구 증거는 6단계에 따라 해당 처분만 보류한다.

## 적용과 확인

### 적용 방법

트리거가 생기면 대상 자산을 확인하고, 정기 점검 절차의 단계를 순서대로
적용한다. 처분이 필요하면 장애 복구 및 롤백 절차의 6단계를 따르고, 중단
조건에 해당하면 그 작업만 멈춘다.

### 확인 기준

작업 트리에서 `quick`을 실행하고 선택된 gate와 변경 경로를 확인한다.
문서 검사는 변경한 문서와 그 경로를 참조하는 문서를 대상으로 삼는다.
pack member나 router의 추가·이동·삭제에는 pack, category, Stage router와
구성원 집합도 대조한다. QA가 선택한 Registry validator는 이 topology를
함께 검사한다.

```bash
python3 scripts/qa.py quick
git diff --check
```

검토한 파일만 stage한다. commit을 수행할 때는 활성 `staged-qa` hook이
최종 Git index를 대상으로 `staged` 검사를 한 번 실행한다. 변경 경로와
함께 선택된 검사 결과를 기록한다.

- [ ] Reference가 공통 거버넌스나 현재 Stage 01/02/03/05 owner를 대체하지 않는다.
- [ ] 모든 pack 경로가 category별 `####-<slug>/` 규칙과 일치하는 template을 사용한다.
- [ ] 종료 대상의 현재·역사·감사·복구 소비자, 보존 가치, hold와 처분 권한을 판정하고 현재 의미를 넘겼다.
- [ ] Git-history-only 처분이면 현재 원형과 일치하는 정확한 `commit:path`의 도달성과 임시 복구 bytes 일치를 기록했다. 미충족이면 처분을 보류했다.
- [ ] 보존 자료의 출처·확인일·freshness trigger가 명시되어 있다.
- [ ] 현재 동작과 버전은 Stage 01/02 및 직접 구현 소스와 일치한다.

확인하지 못한 조건은 다음과 같다.

- changed-path 목록과 reviewed diff
- category 및 Stage router
- source metadata와 직접 저장소 소스
- 선택된 gate ID, 입력 snapshot, 도구·종료 코드와 요약
- 종료 전 consumer·보존·hold 판정, disposition 승인 범위, 복구 근거 또는 보류 사유

정적 PASS는 외부 출처의 현재성, hosted CI, provider runtime, live cluster
상태를 증명하지 않는다.

정적 PASS는 외부 출처의 현재성, hosted CI, provider runtime, live cluster
상태를 증명하지 않는다.

## 관계와 출처

### 관련 문서

- [Document Lifecycle Policy](../03.process/0003-document-lifecycle.md)
- [Document Authoring Policy](../03.process/0002-document-authoring.md)
- [Context and Memory](../../../.agents/governance/context-and-memory.md)
- Stage 90 router: `docs/90.references/README.md`

### 외부 근거

Google SRE의 runbook 관행과 ISO 15489-1 기록 관리 원칙을 절차 구성의 참고로
삼는다. 저장소 정책이 우선한다.
