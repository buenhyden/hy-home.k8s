---
title: "CI/CD 및 QA 검증 경계 가이드"
version: "3.0.11"
type: "workspace/quality-standard"
status: "active"
owner: "platform"
updated: "2026-12-30"
artifact_id: "WS-QUA-0004"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-13"
---

# CI/CD 및 QA 검증 경계 가이드

## 문서 개요

### 목적과 독자

<a id="audience"></a>

- 문서·GitOps·자동화 변경을 작성하거나 검토하는 개발자
- 정적 검증 결과를 운영 증적으로 해석하는 플랫폼 운영자
- 허용된 범위 안에서 검증을 수행하고 handoff를 작성하는 AI Agent

<a id="outcome"></a>

이 가이드는 변경 작성자가 로컬 정적 검증, GitHub Actions PR branch·title metadata와 별도 선택된 style·목적 검사,
승인된 런타임 검증을 서로 다른 증적 등급으로 해석하도록 돕는다.

주된 학습 목적은 `explanation`이다. 독자는 검증 결과가 어떤 증적 등급을
뜻하는지 구분한다.

관련 문서: [Reference Maintenance Runbook](../06.maintenance/0001-reference-maintenance-runbook.md)

**Boundaries**

실행 순서나
복구 절차를 복제하지 않고, 현재 검증 진입점과 증적의 한계를 안내한다. 로컬 QA의
실행과 결과 캐시는 로컬 QA가 소유한다. 호스팅 PR 검사는 branch·title metadata와 선택된
style·목적 검사를 각자의 입력에서 확인하며, 현재 범위는
[Quality Policy](0001-quality.md#requirements)의 QUAL-R006과
[WS-ADR-0017](../02.architecture/02.decisions/0017-affected-pr-gitops-validation.md)이 소유한다.

검증 명령의 구현은 [`scripts/README.md`](../../../scripts/README.md), CI job 구성은
`.github/workflows/`, 실행·복구 절차는 연결된 Runbook이 소유한다.

## 내용 계약

### 본문과 규칙

#### 품질 속성과 위험 등급

<a id="prerequisites"></a>

- 저장소 checkout과 변경 범위에 대한 읽기 권한
- 변경한 표면의 소유 Spec, Policy, Runbook 확인

도구 판본: 해당 없음 — 명령의 구현은 `scripts/README.md`가 소유하므로 이 가이드는 도구 판본을 고정하지 않는다.

- [Quality Policy](0001-quality.md)의 증적 경계 이해
- live cluster나 외부 서비스 검증이 필요하면 별도의 명시적 승인

관련 문서: [Agent Execution Policy](../../../.agents/governance/agent-execution.md)

#### 단계별 검증 매트릭스

<a id="procedure"></a>

**1. 변경 표면을 먼저 분류한다**

`python3 scripts/validate-affected-surfaces.py --root .`는 registry 계약과
추적된 경로의 라우팅을 검사한다. 실제 변경 경로 선택과 실행은 아래 QA
진입점이 소유한다. 라우팅 결과는 실행 권한이나 live 검증 권한을 부여하지 않는다.

**2. 가장 작은 로컬 검증에서 시작한다**

| 변경 상태 | 권장 진입점 | 증적 의미 |
| --- | --- | --- |
| 일반 문서 변경 | 공통 diff·style 검사와 선택된 문서 profile·관계·링크·상태 검사 | 문서 내용·형식과 현재 owner만 로컬에서 확인; 동작 회귀 suite를 추가하지 않음 |
| 구현·validator·QA 계약 변경 | 바뀐 규칙의 focused 회귀와, 작업 트리 입력에 별도 증거가 필요할 때 `python3 scripts/qa.py quick` | 새 동작의 실패·경계 사례를 해당 입력에서 확인 |
| staged 변경 | `git diff --cached --check`, 실제 메시지 검사 및 선택된 `python3 scripts/qa.py staged` | 정확한 Git index snapshot과 commit 문법을 서로 다른 입력으로 확인 |
| global QA 계약 변경 또는 명시적 한정 감사 | 변경 목적에 해당하는 named 동작·보안 회귀와 선택된 affected/staged gate | 사전 도구·예산 확인 후 필요한 보호만 확인; full/ci sweep·blanket unit discovery는 선택하지 않음 |
| hosted CI | GitHub Actions의 PR branch·title result·`ci-summary`와 별도 PR `style-pr` | 해당 PR merge candidate의 SHA/run에서 branch·trusted-base authored title 문법, `base..head` commit 메시지와 선택된 style·affected purpose 검사 결과를 확인; 로컬 QA 실행 증거를 대리하지 않음 |

Python 명령은 [로컬 검증 환경](../05.environment/0001-local-validation-environment.md)의 interpreter로 실행한다.
명령과 옵션의 현재 정의는 [`scripts/README.md`](../../../scripts/README.md)를
따른다. 문서에 고정된 validator 개수나 fixture 개수를 성공 기준으로 삼지
않는다. PR에 선택된 문서 링크·owner 검사는 호스팅 목적 검사에도 포함될 수 있으며, 어느 정적 검사의 PASS도
외부 URL 가용성을 증명하지 않는다.

**3. 호스팅 CI의 소유 경계를 확인한다**

`.github/workflows/`의 `pr-metadata.yml`(`ci-summary`)과 `ci.yml`(`style-pr`)이 job 이름, 의존 관계, 실행 조건의 canonical
source이며, job과 required check의 현재 구성은
[GitHub Configuration Hub](../../../.github/repository-surface.md)가 설명한다.
`main` 보호가 요구하는 check는 `ci-summary`와 PR 전용 `style-pr` 두 개다.
의도한 원격 설정과 읽기 확인
경계는 [main 보호 기록](../../../.github/rulesets/main-protection.md)이 소유한다.
`main` 하나의 trunk와 짧은 feature branch 전략은
[WS-ADR-0007](../02.architecture/02.decisions/0007-single-main-trunk-branch-strategy.md)가
소유한다. 호스팅 workflow는 선택된 목적 검사를 별도 candidate 입력에서 실행하며 로컬 QA의 PASS로 대리하지 않는다.
호스팅 job은 GitHub-hosted ubuntu runner에서 실행되며, 단계별 절차와 runner 준비는 구분한다. `style-pr`은 후보 바이트가 바뀔 수 있는 PR 생성·갱신·재개에서만 실행되고, 제목·본문 수정(`edited`)에는 `ci-summary`만 다시 실행된다. 조건으로 skip된 job을 GitHub가 Success로 보고하므로 두 필수 job에는 실행 조건을 두지 않고 workflow의 이벤트로만 나눈다. 검토된 base의 해시 잠금·설정을 키로 pip·`pre-commit` 캐시를 재사용하고, 추출된 `kustomize` 바이너리 캐시는 고정된 버전·SHA-256 키로 재사용하며 설치 전 `sha256sum --check`로 아카이브를 검증한다. PR 캐시는 그 PR에서만 복원되므로 `cache-warm.yml`이 `main` push에서 훅 환경을 저장해 새 PR이 이어 쓴다. 이어서 `selected-style`·`selected-nonstyle`(13종 보안·구문 훅)과 영향 목적 검사(병렬 분할 Contract Suite 포함)를 실행한다. PR의 선택된 leaf가 실제로 덮는 범위만 그 결과로 읽는다. `main` push에서는 필수 검사를 다시 실행하지 않는다. chart나 `platform` AppProject를 바꾸는 PR에서는 목적 검사 뒤에 체크섬으로 고정한 Helm으로 플랫폼 chart 전체를 렌더링하며, 이 단계만 공개 chart 저장소에 의존하므로 저장소가 두 번 응답하지 않으면 실패한다.
이 문서는 job 목록을 복제하지 않는다. 로컬 성공은 호스팅 환경의
권한·event·required-check 상태까지 증명하지 않는다.

**4. 증적 등급을 구분해 handoff한다**

- 로컬 정적 검증: checkout에 있는 파일과 도구의 계약을 확인한다.
- 호스팅 CI: event와 PR branch·trusted-base title metadata와 `base..head` commit 메시지, 선택된 PR style·목적 검사의
  적용 가능한 결과를 각자의 SHA/run에서만 확인한다. title에는 생성 메시지
  예외가 없고, merge는 merge commit만 쓰며(의도한 저장소 설정은
  [`.github/rulesets/main-protection.md`](../../../.github/rulesets/main-protection.md)가 기록한다) 그 메시지는 별도 로컬
  검증 대상이다. 정적 설정과 로컬 title 회귀가 통과해도 실제 hosted 결과가
  없으면 `NOT_RUN`이다.
- 런타임 검증: 승인된 운영자가 실제 cluster/service 상태를 확인한다.

[REQ-0004의 제품 품질 시나리오](../../01.requirements/0004-current-local-gitops-platform.md#product-quality-measurement-boundary)는
정적 입력의 판정과 운영 환경의 측정 결과를 별도로 요구한다. 소유 Task에는
선택된 시나리오, 환경, 표본, owner, 측정 결과 또는 `NOT_RUN`/`DEFER`를
연결한다. 문서 링크나 manifest 검사의 PASS를 제품 품질·서비스 가용성의
관측값으로 바꾸지 않는다.

handoff 기록 항목은
[Quality Policy](0001-quality.md)의 handoff evidence
contract가 소유한다. 이 문서는 그 항목을 줄여 옮기지 않는다.
브랜치 SHA나 고정된 문서 수를 별도의 운영 진실로 복제하지 않는다.
릴리스는 `CHANGELOG.md`와 `scripts/release.py`가 만들며, 절차는
[Release Preparation Runbook](../03.process/0005-main-release-preparation-runbook.md)이 소유한다.

**5. 규칙별 실행 소유자와 메시지 검증을 구분한다**

| 규칙 | 실행 소유자 | 유지되는 경계 |
| --- | --- | --- |
| 파일 형식·lint | native 도구 설정과 최종 local index의 `python3 scripts/qa.py staged`(pre-commit 단계, `.pre-commit-config.yaml`의 `staged-qa`); 별도 PR `style-pr` job은 다른 merge 입력 | 로컬 커밋 직전에 확인하고 동일 local leaf는 한 번만 실행한다(`qa.py`는 `links-and-owners`와 `markdown-profiles`가 함께 실행될 때 단일 패스로 결합하고, 선언된 순수 Python 정적 gate에는 `change-scoped` 재사용을 적용한다). formatter의 snapshot 변경은 실패로 기록한다. 외부 파일 hook은 manual 단계로만 둔다 |
| 저장소 매니페스트 정책 | `policy/conftest/kubernetes.rego`와 `scripts/validate-policy-gates.sh` | 평문 Secret, 와일드카드 AppProject, `CreateNamespace=true`, 컨테이너(`containers`·`initContainers`·`ephemeralContainers`) 이미지 태그/digest 규칙은 Conftest Rego가 단일 소유하며 `repository-quality`에 중복 구현하지 않는다 |
| GitHub Actions 보안 | `zizmor --no-config` (`validate-selected-nonstyle.py`)와 `scripts/validate-github-actions-security.py` | 서로 다른 규칙을 유지한다. 저장소 validator는 40자 SHA/`@sha256:` 핀·`# vX.Y.Z` 주석·최소 `permissions`·`timeout-minutes`·금지 명령·actor-identity 표현식을 직접 검사한다 |
| secret 검사 | `validate-selected-nonstyle.py`의 `gitleaks`·`detect-secrets`(manual 단계 훅 공유)와 `scripts/check-secret-handling.sh` (`secret-handling`, `gitops/`·`infrastructure/`·`examples/` YAML 매니페스트 검사) | 입력과 위협 모델이 다르므로 이름만으로 합치지 않는다 |
| 커밋 메시지 | `.cz.toml`, Commitizen commit-msg stage와 `scripts/commit-message-exceptions.py`, PR은 `ci-summary`의 commit 범위 검사 | 선택된 파일 검사는 메시지 검증을 대신하지 않는다 |
| Git hook 연결 | `scripts/githooks/`의 `pre-commit`·`commit-msg`·`pre-push` 진입점이 `chained-hook.sh`로 전역 hook과 워크스페이스 hook을 순서대로 실행 | 첫 비정상 종료가 체인을 끝내고 그대로 반환된다. 저장소의 `core.hooksPath` 설정 여부는 로컬 환경 증적이다 |

도구별 규칙 소유와 suppression 기준은
[Formatting and Linting Policy](0003-formatting-and-linting.md),
hook 연결과 커밋 메시지 검증 절차는
[Git policy](../03.process/0004-git.md)가 소유한다.

- 로컬 PASS를 required check 또는 배포 성공으로 표현하지 않는다.
- 문서에 CI job 수나 fixture 수를 고정해 currentness를 대체하지 않는다.
- 실패한 aggregate gate를 더 작은 PASS 몇 개로 상쇄하지 않는다.

**6. 코드 리뷰 경계와 Review-Delta를 분리한다**

- 포맷팅·린트·커밋 문법·시크릿 패턴·정책 규칙은 로컬 `staged-qa`와 호스팅 `ci-summary`·`style-pr`이 자동 강제하므로 수동 리뷰 체크리스트에서 중복 검증하지 않는다.
- 사람과 독립 검토자(`code-reviewer`, `security-auditor`, `gitops-reviewer`)는 설계·인수 기준 일치, 소비자/계약 영향, 약화·삭제된 검사 여부, 권한·보안 경계, 롤백 경로에 집중하고 발견 사항을 `BLOCK` / `FIX` / `NOTE`로 분류한다([QUAL-R015~R021, QUAL-R053](0001-quality.md#requirements)).
- `.github/labeler.yml`은 고위험 경계(workflow·ruleset·CI 잠금, 보안 스캐너 설정, 공급자 권한·훅 설정, 쓰기 가드와 QA 실행기, `policy/`·`secrets/`·Vault 정책, Git·품질·승인 정책) 변경 PR에 `review/high-risk` 라벨을 자동 부착해 고위험 독립 검토 대상을 표시한다.
- 검토 완료 커밋 이후 후속 커밋이 추가되면 `python3 scripts/review_delta.py --reviewed <sha>`로 `EVIDENCE_ONLY`(재검토 면제)와 `REREVIEW`(변경분 재검토 필요)를 먼저 판정한다([QUAL-R054](0001-quality.md#requirements)).

#### 실패 처리 및 예외 기준

- 퇴역 문서의 경로를 redirect 문서로 유지하지 않고 현재 owner로 소비자를
  직접 연결한다.

- 퇴역한 full/ci의 과거 `NOT_RUN`은 해당 입력의 역사로 보존한다. 현재 선택된
  필수 검사가 미실행이면 그 검사에 `NOT_RUN`과 다음 owner를 기록한다.
  `NOT_APPLICABLE`는 검사 대상이 없을 때만 사용한다.
- live cluster, OpenBao, 외부 API 검증은 정적 QA의 기본 범위로 확장하지 않는다.

## 관계와 출처

### 관련 문서

| Promoted owner | Audience outcome | Operating surface |
| --- | --- | --- |
| N/A — no promoted owner | 검증 결과의 범위와 한계를 구분해 handoff한다. | local validators, GitHub Actions, approved runtime evidence |
