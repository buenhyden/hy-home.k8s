---
title: "Common Agent Governance"
version: "3.1.0"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-12"
---

# Common Agent Governance

## 문서 개요

### 목적과 독자

이 README는 .agents의 사용·연결·검사 위치를 찾는 운영자와 기여자를 안내한다. 현재 역할은 [Service](#service)와 [Usage](#usage)에 기록한다.

### 책임과 적용 범위

platform은 .agents의 진입 경로를 유지한다. 이 경로의 파일과 경계는 [Purpose](#purpose), 사용 조건은 [Usage](#usage), 검사는 [Checks](#checks)가 설명한다.

## 내용 계약

### 입력과 전제

입력과 전제는 아래 역할별 본문의 해당 절에 기록한다.

### 본문과 규칙

#### Service

##### Purpose

이 디렉터리는 이 GitOps 작업 공간의 공통 정책, 역할, skill에 대한 유일한
권한 원본이다. 파일은 명시적인 gateway나 native skill loader를 통해 읽히며,
디렉터리 전체가 자동으로 지침으로 적재되지는 않는다.

| Path | Purpose |
| --- | --- |
| [governance/](governance/) | 규범 lifecycle과 용어(sdlc.md), 실행·승인·안전·품질·Git·문서·서식과 lint·맥락·model 정책(전체 목록이 아님) |
| [roles/](roles/) | 책임 선택과 공통 인계 계약. `roles/registry.json`이 역할 ID, 중립 권한, skill 참조, native binding 경로를 담는다 |
| `skills/<id>/` | 호출 가능한 공통 절차 package. 구성은 registry가 정한다 |
| `agents/<id>.md` | registry 역할마다 하나인 Antigravity native 역할 projection. 공통 역할을 읽게 하는 얇은 adapter이며 native 값은 `providers/antigravity/bindings.json`이 소유한다 |
| [workflows/](workflows/) | 명시적으로 읽는 일반 lifecycle·위임 절차 |
| [knowledge/](knowledge/) | 정규 소유자를 가리키는 수동 관리 포인터. 자체 정책은 없다 |
| [prompts/](prompts/) | 반복 작성 요청의 입력·출력 계약 |
| [evaluations/](evaluations/) | 관측된 짝 실행 agent 평가 근거의 라우터. 역할, skill, QA 관문 권한은 없다 |

- [Repository documentation](../docs/README.md)

###### Skill package

package는 `SKILL.md`와 `agents/` sidecar를 담는다. `agents/openai.yaml`은 Codex의
skill 정책이고, Claude의 명시 호출 정책은 `SKILL.md` frontmatter의
`disable-model-invocation`이다.
절차에 필요할 때만 디렉터리 세 개를 더 둘 수 있다. 단계가 다시 서술하지 않고
가리키는 Markdown은 `references/`, 단계가 실행하는 helper는 `scripts/`, 출력을
만드는 데 쓰는 파일은 `assets/`에 둔다. 어디에 둘지는 자료의 성격으로
판단한다. 단계는 `SKILL.md`에 두고, 나머지는 읽는 사람이 건너뛸 수 있는 곳에
둔다.

package는 닫힌 집합으로 유지한다. 모든 자원은 `SKILL.md`에서 직접 또는 다른
package 자원을 거쳐 도달할 수 있어야 한다. 범위가 정해진 탐색은 중첩
디렉터리를 허용하고 순환을 끊으며, 빈 디렉터리, 고아 파일, symlink, 일반
파일이 아닌 것을 거부한다. reference는 Markdown, script는 Python 또는 shell,
asset은 출력 전용 자원이다.

QA gate 선택은 `scripts/validation/registry.json`만 한다. registry는 등록된
skill의 `scripts/` 아래 검사기를 선택할 수 있지만, 검사기를 가지고 있다는
사실만으로 등록되거나 실행 권한을 얻지는 않는다. 전용 asset에는
`*.template.md` 출력 양식이 포함될 수 있다. 공용 문서 profile과 template의
권한은 여전히 Stage 99에 있으며 package asset이 이를 대신할 수 없다.

##### Interfaces

- Document profiles and templates (`docs/99.templates/README.md`)

###### Security Boundary

이 문서에는 secret, credential, 권한 경계만을 다루는 별도 내용이 없으며, skill이 권한을 주지 않는다는 설명은 Selected Start의 문단에 적혀 있다.

#### Usage

##### Prerequisites

provider별 차이와 native adapter는 [.claude/](../.claude/)와
[.codex/](../.codex/)에 있다. 공통 역할, 권한 등급, skill, 인계의 의미는
여기서 고치고, 구체적인 model, effort, native 권한 매핑은 각 provider의
`bindings.json`이 소유한다. 검증되는 역할 projection은 그 값을 소비할 뿐이며,
공통 registry나 생성기가 native 값의 두 번째 소유자가 되지 않는다.
`knowledge/`와 `prompts/`의 문서 형식은 Stage 99 profile이, prompt 입력의
실행은 [`scripts/prompt-input.py`](../scripts/prompt-input.py)가 소유한다. 이 디렉터리들은 affected-surface 범위와 이름 있는 소비자를
하나 이상 갖춰 도입되므로 읽는 쪽이 없는 디렉터리는 만들지 않는다.
Evaluations는 같은 작업을 skill 없이와 skill을 써서
실제로 짝지어 실행한 근거, 즉 원시 관측, 작업 맥락, 기준, 점수, 집계 결과로
안내한다. 평가는 agent evaluator가, 문서 양식은 Stage 99가 소유한다. 이것은
근거 영역이지 상시 합성 채점기나 저장소 QA 관문이 아니다.
gate 선택은 여전히 `scripts/validation/registry.json`이, 공용 검증 helper는
`scripts/`가 소유한다. rule 디렉터리는 `governance/`와 중복되므로 두지 않고,
쓰이지 않는 script나 rule 뼈대도 도입하지 않는다. 퇴역한 진행 ledger와
`memory/` 디렉터리는 되살리지 않는다. 세션과 provider를 넘어 재사용할
판단 맥락은 `governance/context-and-memory.md`가 정한 공유
workspace memory store에 둔다.

##### Selected Start

이 디렉터리를 사용하는 작업은 [work lifecycle](workflows/work-lifecycle.md),
[agent execution](governance/agent-execution.md), `governance/`의 승인·안전
정책을 따른다. 에이전트용 지침은 루트 게이트웨이와 각 폴더의 AGENTS.md가
소유한다. 책임은 [roles](roles/README.md)에서 고르고, 선택된 역할과 그 역할이
요구하는 skill이 함께 적용된다. 두 provider는 같은 공통 skill
package를 명시 호출용으로 노출한다. skill은 쓰기, 전송, 배포, secret 열람
권한을 주지 않는다. 근거의 의미는 `governance/`의 quality 정책이, 바뀌는 gate
명령과 한도는 실행 registry가 소유한다.

#### Checks

##### Readiness

역할, skill, 권한, native binding, routing 계약의 검증 명령은
`python3 scripts/validate-agent-governance.py --root .`이다. 이것은
schema·projection·중립 상한에 대한 정적 근거이며 native 강제의 근거가 아니다.
실제 변경 범위에는 로컬 affected와 exact-index profile이 쓰인다. 공용 QA
machinery를 바꾸거나 범위가 명시된 감사를 할 때는 자원 사전 점검 뒤 등록된
목적 gate와 이름 있는 동작·보안 회귀가 선택된다. 퇴역한 full/ci
sweep은 완료 명령이 아니다. 역할 projection 생성기는 쓰이지 않는다. native
발견, 호출, 권한, hook 전달은 새 세션에서 따로 얻는 근거다.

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
