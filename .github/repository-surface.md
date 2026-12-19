---
title: "GitHub Configuration Hub"
version: "1.1.2"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-19"
---
# GitHub Configuration Hub

## 문서 개요

### 목적과 독자

이 README는 .github의 사용·연결·검사 위치를 찾는 운영자와 기여자를 안내한다. 현재 역할은 [Service](#service)와 [Usage](#usage)에 기록한다.

### 책임과 적용 범위

platform은 .github의 진입 경로를 유지한다. 이 경로의 파일과 경계는 [Purpose](#purpose), 사용 조건은 [Usage](#usage), 검사는 [Checks](#checks)가 설명한다.

## 내용 계약

### 입력과 전제

입력과 전제는 아래 역할별 본문의 해당 절에 기록한다.

### 본문과 규칙

#### Service

##### Purpose

이 문서는 `hy-home.k8s`의 GitHub 자동화 surface를 안내하는 routing 문서다.
정책의 정본은 아니다. `.github/README.md`는 GitHub가 저장소 프로필 페이지로
해석하므로 이 이름을 사용한다.

- `workflows/` - PR branch·title·새 commit metadata, 선택된 PR style과 유지보수 자동화
- `ISSUE_TEMPLATE/` - 버그·기능 요청 접수 양식
- `PULL_REQUEST_TEMPLATE.md` - PR 검토와 로컬 증거 연결 안내
- `CODEOWNERS` - 경로별 리뷰 소유권
- `dependabot.yml`과 `labeler.yml` - 의존성·경로 label 설정
- `SECURITY.md` - 취약점 신고 안내
- `AGENTS.md` - 이 폴더의 에이전트 지시

##### Interfaces

###### Policy Routing

- branch 전략은 `docs/00.workspace/03.process/0004-git.md`가 소유한다.
  `workflows/ci.yml`의 `ci-summary` job은 PR의 base와 source prefix를
  검사하고, PR title을 신뢰된 base SHA의 `.cz.toml` authored schema로
  검사한다. 같은 job은 PR merge의 부모를 base·head SHA와 대조하고 전체
  `base..head` 새 commit 메시지를 해당 schema와 생성 Merge/Revert 형태로
  검사한다. 생성 예외는 title에는 없다. main push와 manual dispatch의
  branch·title·commit 대상은 `NOT_APPLICABLE`이다. 별도 `style-pr` job은 main 대상 PR에서만
  선택된 style과 변경 영향에 따른 기능·문서·manifest 정적 검사를 집계한다. 과거 hosted full QA `NOT_RUN` 기록은 Task 역사에
  남고 현재 `ci-summary`의 완료 gate가 아니다. metadata·style 성공만으로 기능 검사를 주장하지 않는다. 선택 purpose 결과는
  해당 hosted 입력의 검사이며 로컬 staged QA와 구분한다.
- 로컬 QA 명령과 gate 구성은 `scripts/qa.py`와 validation registry가
  소유한다. 로컬 커밋, PR, main 통합과 인계의 증거 순서는
  [Quality policy](../docs/00.workspace/04.quality/0001-quality.md#delivery-ownership)가
  소유한다. hosted `ci-summary`와 `style-pr` 결과는 각각 별도의 SHA·run
  identity를 가진다. [main 보호 설정 기록](rulesets/main-protection.md)의
  2026-10-15 원격 read-back은 두 job 모두 GitHub Actions App `15368`의
  required check이고 strict가 `true`임을 확인했다. 한때 세 번째 required
  check였던 review App `5341483`의 `independent-review`는 2026-11-03 operator
  요청으로 원격 설정에서 제거되었고 그 App은 2026-12-02 owner가 삭제했다. 두 check가 모두 통과해야 merge한다. 그 관측은 이후 변경의
  실행 결과나 독립적인 workflow-control 보증이 아니다.
- `.github/requirements/ci-validation.txt`와
  `.pre-commit-config.yaml`은 로컬 Python 의존성·hook revision 계약을
  보존한다. `style-pr`은 신뢰된 base의 hash lock에서 Python 도구를
  한 번 설치한다. 어느 검사도 선택되지 않으면 Python 설정과 설치도 비적용이다.
  `scripts/validate-ci-python-contract.py`는 pin 형식, 직접 pin과 lock의
  일치, hash 존재와 workflow 경계를 검사하며 pin 값 사본은 두지 않는다.
- Issue는 요청과 triage priority를 소유한다. 승인된 수용 계약은 Spec,
  실행 결과는 Task에 기록하고 Project는 상태를 표시한다. Issue form은
  접수 단계에 Spec이나 Requirement 링크를 요구하지 않는다.
- 현재 검증 명령과 fixture는 [`scripts/README.md`](../scripts/README.md)와
  [`tests/README.md`](../tests/README.md)를 따른다. 이 hub는 그 개수를
  복사하지 않는다.
- `ci.yml`은 pull request의 형태를 검증한다. 원격 branch protection은
  직접 push 제한을 설정한다. 2026-10-15 인증된 원격 read-back에서
  `enforce_admins: true`를 확인해 관리자도 기존 보호 조건을 만족해야 한다.
  관리자 거부 push 실험은 `NOT_RUN`이며 이후 설정 변경은 미관측이다.
  PR이 required job을 skip/no-op으로 바꾸는 잔여 위험은 HIGH로 유지하고
  소유자가 인수한 기록이 있다. 이 metadata 변경과 정적 검증은 위험의
  기술적 해소나 이후 PR의 일괄 승인을 뜻하지 않는다.
- PR 작성자와 리뷰어 안내는 `PULL_REQUEST_TEMPLATE.md`에 있다.
- 전체 SHA로 Action을 고정하는 규칙은 저장소 품질 gate가 강제한다.

###### Workflow Roles

- `ci.yml`의 `ci-summary`는 main 대상 push·pull request·`workflow_dispatch`
  에서 PR branch·title·새 commit metadata를 처리한다. PR title과 commit
  메시지 문법은 검증된 base SHA에서 펼친 regular `.cz.toml`만 읽는다.
  커밋 객체는 해당 merge SHA에서 도달하는 이력만 가져오고 후보 파일은
  펼치지 않는다. 검사는 정확한 merge/base/head SHA와 비얕은 전체 `base..head` 범위를
  확인하고, 최대 256개 commit과 각 64 KiB commit object에서 실패 폐쇄한다.
  후보 branch의 코드·설정은 실행하지
  않는다. main push/manual에는 PR title 검사를 수행하지 않는다. 별도
  `style-pr`은 main 대상 PR(제목·본문만 바꾸는 `edited` 이벤트 제외)의 merge SHA와 두 부모를 대조한 뒤 NUL 구분
  누적 변경 경로에서 style과 `pull-request` 프로파일의 목적·문서·정적 검사를 선택한다.
  style 설정과 해시 락은 신뢰된 base에서 읽고, 목적 검증기와 영향 회귀는
  읽기 전용 토큰과 시크릿 없는 경계에서 후보 코드로 실행한다.
  마지막 단계는 선택된 검사의 성공과 비적용 검사의 skip을 대조한다.
  GitOps 검사는 선언된 리소스와 식별자 그래프를 확인한다. `style-pr`의
  정적 등록은 GitHub 실행이나 성공 증거가 아니다. 로컬 title·commit 경계 회귀는
  정적 구현 증거이며 현재 후보의 hosted 결과는 실제 SHA/run이 관측되기
  전까지 `NOT_RUN`이다. 배포 workflow는 없다.
- `labeler.yml`과 `greetings.yml`은 저장소 유지보수 자동화다.
  QA 통과나 사람의 리뷰 승인을 대체하지 않는다.
- 과거 hosted verifier, SHA main tag publisher, 임시 changelog artifact와
  stale 자동 종료는 현재 workflow에서 은퇴했다. 당시 인증된 활성화·태그
  기록은 Git history에서 복구한다.
  현재 원격 App·ruleset·보호 설정은 위 날짜의 read-back 범위에서만
  관찰했다. 환경과 이후 변경은 여기서 확인하지 않았다.
- release 준비 PR은 main의 `CHANGELOG.md`를 갱신하고, SemVer tag와
  GitHub Release는 승인된 정확한 main commit의 단일 producer가 맡는다.
  저장소 파일만으로 실제 게시나 원격 설정을 인증하지 않는다.

###### Workflow Responsibility Matrix

| Workflow | Role | Trigger / scope | Required evidence | Boundary |
| --- | --- | --- | --- | --- |
| `ci.yml` | PR metadata, selected style and affected purpose checks. | `ci-summary` runs on main-centered `push`, `pull_request` (`opened`, `synchronize`, `reopened`, `edited`) and `workflow_dispatch`; `style-pr` runs only on PRs targeting `main` excluding metadata-only `edited` events. | `ci-summary` checks the inline PR base/source prefix policy and binds the actual merge SHA/parents; trusted-base `.cz.toml` supplies one-line title and complete new-commit message grammar. Generated Merge/Revert shapes apply only to commits; PR targets are `NOT_APPLICABLE` on main push/manual; `style-pr` binds one cumulative PR plan, caches pip/`pre-commit` environments and `sha256sum`-verified `kustomize` with reviewed-base keys, and records selected style and purpose leaves at its exact merge SHA/run. | No blanket full QA; candidate purpose code has a read-only token and no secrets; No deploy CD; no direct Kubernetes mutation, external Vault mutation, container publish, or commit push. |
| `greetings.yml` | Repository maintenance greeting automation. | Runs on issue or PR intake events. | Posts onboarding guidance only. | Not a QA gate, not a reviewer approval, and not deployment automation. |
| `labeler.yml` | Repository maintenance labeling automation. | Runs on every opened or synchronized pull request; the action matches paths itself. | Applies labels from `.github/labeler.yml`. | Not a QA gate and must not replace CODEOWNERS or human review. |

###### Bot Actors

규칙은 [GIT-R017](../docs/00.workspace/03.process/0004-git.md#requirements)이
소유하고, 이 표는 2026-12-02에 읽은 실제 설정과 현재 저장소 구성을 기록한다. actor 이름만으로
승인, secret, 검사 생략이나 병합을 얻지 않는다.

| Actor | State | Scope | Event and token | May do | Checks and merge |
| --- | --- | --- | --- | --- | --- |
| `dependabot[bot]` | Active | Version updates for the `github-actions` ecosystem, weekly and grouped with a 7-day default / 14-day semver-major cooldown (`dependabot.yml`); security updates for the hashed CI lock and the SHA-pinned Actions (repository setting enabled; earlier lock fixes arrived this way) | Opens pull requests from `dependabot/` branches; workflows run with GitHub's read-only token for Dependabot-triggered events and no secrets (none are defined); whether the labeler and greeting jobs can write on a Dependabot pull request is not observed | Propose a pinned SHA or lock update | `ci-summary` and `style-pr` like any pull request; the owner merges with a merge commit; auto-merge is off |
| `github-actions[bot]` | Active | `greetings.yml` and `labeler.yml` only | Pull request and issue events; read-only default token plus the job's own `pull-requests` or `issues` write; workflows cannot approve reviews | Post a greeting, apply path labels | Opens no pull request, because workflows cannot create or approve pull requests; its comments and labels are not QA or review evidence |
| Renovate | Inactive | Not applicable: its configuration was removed and Dependabot owns the GitHub Actions ecosystem | No branch prefix is admitted, so `ci-summary` fails a `renovate/` pull request | Nothing | The Renovate app is not installed; the owner checked the installed GitHub Apps on 2026-12-02 |

###### Security Boundary

이 문서는 secret, credential, 권한 경계만을 다루는 내용을 따로 두지 않는다. 그런 내용을 두게 되면 여기에 적는다.

#### Usage

##### Prerequisites

이 디렉터리는 PR branch·title·새 commit metadata, 선택된 PR style 검사와 저장소 유지보수
자동화를 제공한다.
로컬 QA와 release 준비는 별도의 현재 소유자가 수행한다. GitHub Actions는
blanket full QA, 배포 CD, live 클러스터·외부 Vault 변경 또는 release
게시자가 아니다.

##### Selected Start

이 문서는 GitHub 자동화 surface를 안내하는 routing 문서이며 로컬 작업 절차를 담지 않는다.

#### Checks

##### Readiness

###### Source Basis

- 현재 workflow 계약은 `.github/workflows/*.yml`과 공통
  [Quality policy](../docs/00.workspace/04.quality/0001-quality.md)가 소유한다.
- 과거 완료 증거는 Git history에 남는다. 완료 Spec을 현재 실행 권위나 읽기 원천으로 사용하지 않는다.
- 외부 도구 계약이 바뀌면 공식 출처를 확인하고 현재 소유자와 소비자를
  함께 갱신한다.

##### Failure Handling

이 문서는 운영 관측과 복구만을 다루는 내용을 따로 두지 않는다. 그런 내용을 두게 되면 여기에 적는다.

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
