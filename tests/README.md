---
title: "tests"
version: "1.0.5"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-22"
---

# tests

## 문서 개요

### 목적과 독자

이 README는 tests의 사용·연결·검사 위치를 찾는 운영자와 기여자를 안내한다. 현재 역할은 [Service](#service)와 [Usage](#usage)에 기록한다.

### 책임과 적용 범위

platform은 tests의 진입 경로를 유지한다. 이 경로의 파일과 경계는 [Purpose](#purpose), 사용 조건은 [Usage](#usage), 검사는 [Checks](#checks)가 설명한다.

## 내용 계약

### 입력과 전제

입력과 전제는 아래 역할별 본문의 해당 절에 기록한다.

### 본문과 규칙


#### Service

##### Purpose

`tests/`는 저장소 검증 코드의 독립적인 동작 coverage와 합성 fixture를
소유한다. production validator는 현재 저장소 상태만 검사하고 mutation, 잘못된
입력, timeout, staged index 모호성, 소비자 0개, 실패 진단 같은 경우는 이 폴더의
테스트가 구성한다.

이 폴더의 PASS는 저장소 정적 증거다. hosted CI, provider runtime, credential,
배포, 원격 상태, live cluster 준비 상태를 주장하지 않는다.

- [Scripts](../scripts/README.md)
- Validation ownership ADR (`docs/00.workspace/02.architecture/02.decisions/README.md`)

검증 책임의 현재 owner는 Quality policy와 `scripts/validation/registry.json`이고,
위 결정은 그 근거다. 그 결정을 처음 실행한 완료 Spec과
Task는 2026-12-12 이력 초기화 전에 삭제되어 남아 있지 않으며, 현재 규칙의
근거로 쓰지 않는다.

###### Audience

- Quality engineers
- Platform maintainers
- Validator authors

##### Interfaces

- [Quality policy](../docs/00.workspace/04.quality/0001-quality.md)
- [Work lifecycle](../.agents/workflows/work-lifecycle.md)

###### Configuration Boundary

- 테스트는 `scripts/`의 production module을 import할 수 있다. 반대 방향의
  의존은 금지한다.
- 테스트는 `tests/fixtures/`를 읽을 수 있지만 production module은 읽을 수 없다.
- 임시 Git 저장소와 디렉터리는 버려도 되는 것이어야 하며 credential이나 사용자
  데이터를 담지 않는다.
- 네트워크, provider 인증, hosted CI 변경, live cluster 접근은 기본 테스트
  경계 밖이다.
- 단언의 대상은 동작, 진단 ID, 의미상 소유권이다. 영구적인 파일 수, 줄 수, 현재
  SHA 값, mutation 수를 단언하지 않는다.
- 이 저장소가 등록된 validator를 통과하는지는 그 gate 자신의 결과다. 통과만
  단언하는 테스트는 같은 바이트에 같은 검사를 다른 이름으로 한 번 더 돌리는
  것이므로, 여기가 아니라 gate에 속한다. 실제 corpus를 읽는 테스트가 맞는 경우는
  gate가 하지 않는 일을 할 때다. 의존성을 patch해 실패 경로에 도달하거나, 정확한
  진단 문자열을 고정하거나, validator가 routing되는지 자체를 증명하는 경우다.

###### Security Boundary

이 문서는 secret, credential, 권한 경계만을 다루는 내용을 따로 두지 않는다. 그런 내용을 두게 되면 여기에 적는다.

#### Usage

##### Prerequisites

###### In Scope

- production module의 공개 함수·CLI·진단 동작 회귀
- 임시 저장소와 합성 mutation을 쓰는 실패 경계 검증
- staged index와 작업 트리 권한의 구분
- fixture 소비자 소유권과 고아 fixture 방지
- hook, routing, 문서, Agent governance, GitOps·Kubernetes·Vault/ESO의 실제 저장소 표면에 적용되는 정적 계약

###### Out of Scope

- production runtime 데이터 API
- 고정된 test case 수나 fixture 수 정책
- secret, credential, kubeconfig, provider 토큰, live 진단 정보
- live cluster bootstrap, ArgoCD sync, Vault 변경, 원격 CI 재실행

##### Selected Start

###### Working Procedure

1. 결함은 가장 좁은 독립 테스트에서 재현한다.
2. 한 번 쓰는 mutation에는 임시 데이터를 쓴다. 영구 fixture는 여러 사례가
   오래 유지되는 같은 의미의 입력을 공유할 때만 추가한다.
3. production 변경은 이 트리를 import하거나 읽지 않고 한다.
4. 전용 named suite와 affected·staged 검증을 변경 입력에 맞춰 선택한다.
   global QA 변경이나 명시적 감사도 목적별 필수 gate로 한정한다. 모든
   `test_*.py`는 `scripts/validation/contract-suites/`의 suite 파일 하나나 직접
   gate 하나에 속한다(문서 계약 스위트는 `document`, `document-forms`,
   `document-tasks`, `document-lifecycle`으로 분리되며 `run-contract-tests.py`는
   모듈 2개 이상을 `--workers auto`로 병렬 실행한다). Registry가
   `same-lane`으로 선언한 회귀 게이트만 동일 입력의 결과를 재사용한다. 새 module은 suite 파일과
   Registry route를 함께 추가해야 분류된다.
5. 마지막 독립 소비자가 없어지면 그 fixture도 삭제한다.
6. 실행할 수 없는 hosted·provider·live 검사는 `DEFER`로 보고하며 로컬 PASS로
   보고하지 않는다.

test module은 책임이 바뀌면 추가, 병합, 폐기될 수 있다. module 수와 정확한
method 목록은 관찰 결과일 뿐 거버넌스가 아니다.

#### Checks

##### Readiness

###### Test families

| Family | Distinct behavior |
| --- | --- |
| Validation routing | Affected-path selection, exact index, bounded runner and failure propagation |
| Document contracts | Profile, form, frontmatter, relationship, link, lifecycle and current owner |
| Agent governance | Role/permission/skill consumers and evaluations with a proven ongoing governance contract |
| Repository purpose | GitOps, Kubernetes, the Docker-based test cluster and Vault/ESO interfaces actually present in this repository |
| Supply chain and hooks | GitHub workflow identity/permissions, secret handling, local hook and commit-message boundaries |

###### Folder files

`AGENTS.md`는 이 폴더의 에이전트 지시이며 테스트나 fixture가 아니다.

###### Shared helper modules

| Module | 책임 |
| --- | --- |
| `git_fixture.py` | lifecycle·release 회귀 테스트를 위해 임시 root에 정확한 Git 객체를 만든다 |
| `form_headings.py` | Stage 99 registry form의 제목 트리로 현재 form fixture 본문을 만든다. 등록되지 않은 제목은 `KeyError`로 거부한다 |
| `common_form_tree_support.py` | 분할된 `test_common_form_tree*` 세 모듈이 공유하는 Stage 99 폼 트리 헬퍼와 fixture를 제공한다 |
| `task_execution_contract_support.py` | 분할된 `test_task_execution_contract*` 두 모듈과 `test_native_skill_envelope.py`가 공유하는 Task 실행 계약 헬퍼와 fixture를 제공한다 |
| `task_rows.py` | Task 표의 행을 만드는 공유 헬퍼 |
| `affected_surface_mutations.py` | affected surface 선택을 위한 routing mutation 사례 |
| `gitops_change_set_cases.py` | GitOps diff rendering을 위한 change set 사례 |
| `vault_eso_contract_cases.py` | Vault·ESO 계약과 보안 사례 |

helper module은 공유 입력이나 구성 코드만 담는다. helper를 쓰려고 test module을
import하면 그 module의 테스트가 다시 실행되므로, 둘 이상의 suite가 필요로 하는
helper는 이곳에 둔다.

###### Fixture families

[fixtures/](./fixtures/)에는 GitHub Actions 보안, GitOps change set,
validation surface, Vault·ESO 계약, completion package, link boundary fixture가 있다. 각 fixture는 같은 주제의
validator 테스트가 사용한다.

fixture는 범위가 제한된 예시이며 production registry가 아니다. fixture는
독립적인 테스트가 사용하는 동안에만 남는다. 조합이 필요하면 보통 영구
매트릭스를 늘리지 말고 임시 디렉터리에서 생성한다.

###### Validation

반복 작업 중에는 바뀐 계약의 전용 named suite와 affected 경로를 먼저
선택한다. global QA 계약 변경이나 명시적 한정 감사도 사전 도구·예산
확인 후 목적에 해당하는 named 동작·보안 회귀만 실행한다.
긴 full/ci 일괄 검사와 blanket discovery는 현재 완료 조건이 아니다.

```bash
"$HOME/.venvs/hyhome-validation/bin/python" -m unittest tests.test_validate_affected_surfaces tests.test_run_validation_lane
"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick
git diff --check
```

위 suite는 routing/runner 동작을 수정한 경우의 예시이며 무조건 실행하는
목록은 아니다. 일반 문서 수정에는 profile·관계·링크·상태 검사를 선택한다.
이름만으로 전체 suite를 자동 탐색하지 않고 현재 소비자의 명명된 negative와
경계 사례를 선택한다.

완료 순서와 PASS/FAIL/DEFER/NOT_RUN/NOT_APPLICABLE의 의미는
[Quality policy](../docs/00.workspace/04.quality/0001-quality.md)가 소유한다. 이 README는 현재
테스트 진입점을 나열할 뿐 그 정책을 다시 정의하지 않는다.

##### Failure Handling

이 문서에는 운영 관측과 복구만을 다루는 별도 내용이 없으며, 아래 Operations 항목은 제목만 남는다.

###### Operations

###### Runbook Links

이 문서는 runbook이나 운영 가이드 링크를 따로 두지 않는다. 연결할 운영 문서가 생기면 여기에 연결한다.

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
