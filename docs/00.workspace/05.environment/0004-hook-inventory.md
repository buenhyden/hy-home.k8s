---
title: "후크 인벤토리 가이드"
version: "2.3.1"
type: "workspace/environment-spec"
status: "active"
owner: "platform"
updated: "2026-12-31"
artifact_id: "WS-ENV-0004"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-12"
---

# 후크 인벤토리 가이드

## 문서 개요

### 목적과 독자

후크를 추가·변경하거나 후크 동작을 진단하는 개발자와 검토자가 대상
독자다. 독자는 현재 checkout과 사용 중인 공급자 client를 알고 있어야 한다.

이 가이드는 공급자 native 후크, Git 후크와 GitHub Actions 자동화를 구분해
각 행의 event·matcher·handler·차단 여부·timeout과 단위·소비자를 보여 주고,
실제 로딩 여부를 확인하는 순서를 안내한다. 주된 학습 목적은 `reference`다.

**Boundaries**

각 공급자의 native 의미와 관측은
[Claude provider note](../../../.claude/provider.md),
[Codex provider note](../../../.codex/provider.md)와
[Antigravity provider note](../../../.agents/providers/antigravity/provider.md)가,
수집 내용은 [Context and Memory](../../../.agents/governance/context-and-memory.md)
CTX-R022가, Git 후크 연결은 [Git Policy](../03.process/0004-git.md)가 소유한다.
이 표는 등록된 설정을 옮겨 적은 것이며 native 로딩이나 차단의 실행 근거가
아니다. 모든 OS·도구 접근을 차단한다고 주장하지 않는다.

## 내용 계약

### 본문과 규칙

#### 지원 OS 및 툴체인 매트릭스

- 현재 checkout의 [`.claude/settings.json`](../../../.claude/settings.json),
  [`.codex/hooks.json`](../../../.codex/hooks.json),
  [`.agents/hooks.json`](../../../.agents/hooks.json), `scripts/githooks/`,
  `.github/workflows/`.
- 공급자 client가 실제로 로드한 구성을 보여 주는 화면이나 기록.

#### AI Agent 샌드박스 및 권한 경계

표를 읽고 등록 파일을 대조하는 일은 읽기 전용이다. 등록을 바꾸는 일은
해당 Task의 범위와 [Approval and Safety Policy](../04.quality/0002-approval-and-safety.md)를
따른다.

#### 러너(Runner) 및 시크릿 경계

차단하는 지점은 도구 실행 전, Git 후크, PR 필수 검사의 세 곳이다. 공급자별 event와 handler는 아래 표를 따른다.

<!-- DIAGRAM:START id="hook-event-flow" type="process"
mermaid:
flowchart LR
  PROMPT["요청 입력"]
  RECEIPT["접수 기록<br/>차단하지 않음"]
  GUARD["쓰기 가드<br/>도구 실행 전<br/>차단 지점 1"]
  EDIT["파일 변경<br/>직후 린트 알림"]
  COMMIT["Git 후크<br/>QA · 메시지<br/>차단 지점 2"]
  PR["PR 필수 검사<br/>두 검사 모두<br/>차단 지점 3"]
  MAIN["main 병합"]
  SESSION["세션 event<br/>subagent 포함"]
  CAPTURE["세션 기록<br/>차단하지 않음"]
  PROMPT ==> RECEIPT
  RECEIPT ==> GUARD
  GUARD ==>|"통과"| EDIT
  EDIT ==> COMMIT
  COMMIT ==>|"통과"| PR
  PR ==>|"통과"| MAIN
  SESSION -.-> CAPTURE
-->

![요청 입력은 접수 기록을 남기고, 도구 실행 전 쓰기 가드, Git 후크, PR 필수 검사의 세 지점에서 차단될 수 있다. 세션과 subagent event는 따로 기록되며 작업을 차단하지 않는다](../02.architecture/03.diagrams/hook-event-flow.svg)

<!-- DIAGRAM:END -->

1. 아래 표에서 공급자와 event의 행을 찾는다. 공급자 handler는 모두 짧은
   동기 명령이며 전체 QA·세션 분석·네트워크 호출을 실행하지 않는다. 세션
   분석은 `scripts/session_analysis.py run`으로 따로 실행한다.

   | Provider | Event (matcher) | Handler | Blocks | Timeout | Consumer |
   | --- | --- | --- | --- | --- | --- |
   | Claude | `PreToolUse` (`Bash\|Write\|Edit\|MultiEdit\|NotebookEdit`) | `.claude/hooks/k8s-pre-edit.sh` → `scripts/provider_write_guard.py` | yes: exit 2, `onFailure: block` | 30 s | write guard, request brief |
   | Claude | `PostToolUse` (`Bash\|Write\|Edit\|MultiEdit`) | `.claude/hooks/edit-feedback.sh` → `scripts/edit_feedback.py` | no | 30 s | linter feedback to the model |
   | Claude | `UserPromptSubmit` | `.claude/hooks/request-intake.sh` → `scripts/request_brief.py intake` | no | 10 s | request receipt |
   | Claude | `SessionStart` (`compact\|resume\|fork`) | `.claude/hooks/session-start.sh` | no | 10 s | reading instruction |
   | Claude | `SessionStart` (`startup\|resume\|clear`) | `.claude/hooks/template-feedback.sh` → `.agents/skills/template-feedback/scripts/template-feedback.py notice` | no | 10 s | weekly report notice to the model |
   | Claude | `SessionStart` (`startup\|resume\|clear\|compact\|fork`), `Stop`, `PreCompact` (`manual\|auto`), `SubagentStart`, `SubagentStop`, `SessionEnd` | `.claude/hooks/session-capture.sh` → `scripts/session_capture.py hook` | no | 10 s | session capture |
   | Codex | `PreToolUse` (`Bash\|apply_patch`) | `.codex/hooks/pre-tool-use.sh` → `scripts/provider_write_guard.py` | yes: exit 2 | 30 s | write guard, request brief |
   | Codex | `PostToolUse` (`apply_patch`) | `.codex/hooks/edit-feedback.sh` → `scripts/edit_feedback.py` | no | 30 s | linter feedback to the model |
   | Codex | `UserPromptSubmit` | `.codex/hooks/request-intake.sh` → `scripts/request_brief.py intake` | no | 10 s | request receipt |
   | Codex | `SessionStart`, `Stop`, `PreCompact` (`manual\|auto`), `SubagentStop` | `.codex/hooks/session-capture.sh` → `scripts/session_capture.py hook` | no | 10 s | session capture |
   | Codex | `SessionEnd` | `.codex/hooks/session-capture.sh` → `scripts/session_capture.py hook` | no | 3 s | session capture |
   | Codex | `SessionStart` | `.codex/hooks/template-feedback.sh` → `.agents/skills/template-feedback/scripts/template-feedback.py notice` | no | 10 s | weekly report notice to the model |
   | Antigravity | `PreToolUse` (`write_file\|edit_file\|run_command`) | `scripts/antigravity_hook.py pre-tool` → `scripts/provider_write_guard.py` | yes: `decision: deny` when the launcher starts | 25 s | write guard, request brief |
   | Antigravity | `PreInvocation` | `scripts/antigravity_hook.py intake` → `scripts/request_brief.py intake` | no | 10 s | request receipt |
   | Antigravity | `SessionStart`, `PostInvocation`, `Stop` | `scripts/session_capture.py hook --provider antigravity` | no | 5 s | session capture |
   | Git | `pre-commit`, `commit-msg`, `pre-push` | `scripts/githooks/<name>` → `chained-hook.sh` | yes: nonzero exit | none | staged QA, commit-message checks; no repository check on `pre-push` |
   | GitHub Actions | `pull_request` (`opened`, `synchronize`, `reopened`, `edited`) | `.github/workflows/pr-metadata.yml` | yes: required check `ci-summary` | job limits | PR branch, title and commit messages |
   | GitHub Actions | `pull_request` (`opened`, `synchronize`, `reopened`) | `.github/workflows/ci.yml` | yes: required check `style-pr` | job limits | selected style and purpose checks |
   | GitHub Actions | `pull_request` (`opened`, `synchronize`) | `.github/workflows/labeler.yml` | no | job limits | PR labels |
   | GitHub Actions | `push` (`main`) | `.github/workflows/cache-warm.yml` | no | job limits | `style-pr` hook cache |
   | GitHub Actions | `schedule`, `workflow_dispatch` | `.github/workflows/upstream-versions.yml` | no | job limits | upstream version issue |

   표에 없는 공통 값은 다음과 같다. 공급자 handler의 입력은 stdin의 JSON
   한 건이며 모두 동기로 실행되고 재시도하지 않는다. 실행 기록은 stdout이
   아니라 capture 저장소와 request receipt에 남는다. 설정 owner는 각 등록
   파일의 provider note다. 등록 수는 Claude 11개, Codex 9개, Antigravity
   5개다.

   로컬 handler 실측 실행 시간(2026-12-30, 격리된 임시 DB·receipt 경로에서
   합성 JSON stdin 5회 반복 중앙값, 모두 종료 코드 0):
   - Claude: `k8s-pre-edit.sh`(읽기 전용 Bash) `91.6 ms`, `request-intake.sh` `112.7 ms`, `session-start.sh` `6.9 ms`, `session-capture.sh`(`Stop`) `131.5 ms`.
   - Codex: `pre-tool-use.sh`(읽기 전용 Bash) `90.7 ms`, `request-intake.sh` `109.9 ms`, `session-capture.sh`(`Stop`) `129.2 ms`.
   - Antigravity: `antigravity_hook.py pre-tool`(읽기 전용 `run_command`) `46.7 ms`, `antigravity_hook.py intake` `50.2 ms`, `session_capture.py hook` (`Stop`) `110.7 ms`.

   위 수치는 각 handler 스크립트의 로컬 실행 지연만 확인한 것이며, 각
   공급자 클라이언트의 native 훅 로딩·실제 도구 차단 여부는 별도 공급자
   관측으로 판정한다.

2. 같은 event에 같은 handler를 두 번 등록하지 않는다. 한 event에 필요한
   검사는 한 adapter가 합성한다. 공급자마다 등록 파일은 하나이며 같은 기능을
   TOML이나 복사본에 다시 등록하지 않는다.
3. Git 후크는 `git config core.hooksPath`가 `scripts/githooks`를 가리킬 때만
   실행된다. 추적되지 않는 `.git/hooks`와 사용자 전역 `core.hooksPath`는
   commit으로 배포되지 않는다. Git 후크는 우회할 수 있으므로 공유 필수
   검사는 원격 CI에서도 실행한다. `core.hooksPath`가 주 checkout의 절대
   경로이면 모든 linked worktree가 주 checkout의 후크 코드를 실행하므로,
   후크를 바꾸는 branch는 병합 전까지 바뀐 후크로 검사되지 않는다.
   상대 경로 `scripts/githooks`로 두면 각 worktree가 자기 후크를 실행한다.
   이 저장소의 로컬 설정은 운영자가 정한다.
4. 사용자 범위 설정(`~/.claude/settings.json`, `~/.codex/hooks.json` 등)에
   등록된 후크도 같은 세션에서 실행될 수 있다. 그 후크는 사용자가 소유하며
   이 표와 저장소 경계에 포함되지 않는다. 같은 event에 여러 범위의 후크가 있으면
   각 client의 우선순위 규칙에 따라 모두 실행될 수 있다.

#### 미지원·미관측 경계

- `AGENT-NATIVE-HOOK`은 등록된 event·matcher·handler·timeout 중 하나가
  계약과 다르다는 뜻이다. Antigravity의 timeout은 초 단위다.
- `edit-feedback.sh`는 호출이 바꾼 Python·셸 파일만 고정 버전의 `ruff`, `ty`,
  `shellcheck`로 검사해 모델에 알린다. 파일을 고치거나 작업을 막지 않으며,
  도구가 실패하거나 설치돼 있지 않거나 검증 환경이 Git 후크의 안전 조건에
  맞지 않으면 내려받지 않고 아무것도 출력하지 않는다. 출력이 없는 것은
  통과 근거가 아니다. Claude의 셸 변경 목록은 client가 최선 노력으로 준다.
  Codex의 셸 변경은 알 수 없고, Antigravity에는 등록하지 않는다.
- capture 실패는 native 작업 실패가 아니다. capture handler는 항상 0으로
  끝나고 Antigravity에는 `{}`만 출력한다.
- Antigravity `Stop`은 한 응답 흐름의 끝이다. 세션 종료나 writer drain으로
  쓰지 않는다.

등록과 표가 다르면 등록을 정본으로 보고 이 표를 같은 변경에서 고친다.
native 관측이 없으면 해당 행의 로딩은 `NOT_RUN`으로 남긴다.

## 적용과 확인

### 확인 기준

표의 각 행이 등록 파일과 일치하고 [`scripts/validate-agent-governance.py`](../../../scripts/validate-agent-governance.py)가
세 공급자의 등록을 통과한다. 등록 일치는 native 로딩·차단의 실행 PASS가
아니다. 실제 로딩과 거절은 공급자별 관측으로 따로 기록한다.

## 관계와 출처

### 관련 문서

| Promoted owner | Audience outcome | Operating surface |
| --- | --- | --- |
| N/A — no promoted owner | 개발자와 검토자가 세 공급자, Git과 GitHub Actions의 후크를 한 표에서 찾고 등록 파일과 대조한다. | 이 checkout의 공급자 후크 등록, Git 후크 연결과 hosted CI |

### 외부 근거

공급자 후크 계약은 각 provider note가 인용하는 공식 문서를 따른다.
