---
title: "후크 인벤토리 가이드"
version: "1.1.0"
type: "operation/guide"
status: "active"
owner: "platform"
updated: "2026-12-12"
artifact_id: "GDE-0006"
---

# 후크 인벤토리 가이드

## 문서 개요

### 목적과 독자

이 가이드는 이 workspace에서 등록된 후크를 한곳에서 찾고 확인할 작업자와 검토자를 위한 안내다. 독자와 결과는 [Audience](#audience) 및 [Outcome](#outcome)에 기록한다.

### 책임과 적용 범위

platform은 이 목록의 범위를 유지한다. 실행 전제는 [Prerequisites](#prerequisites), 확인 흐름은 [Procedure](#procedure)에서 확인한다.

## 내용 계약

### 입력과 전제

입력과 전제는 아래 역할별 본문의 해당 절에 기록한다.

### 본문과 규칙

#### Purpose

##### Audience

후크를 추가·변경하거나 후크 동작을 진단하는 개발자와 검토자가 대상
독자다. 독자는 현재 checkout과 사용 중인 공급자 client를 알고 있어야 한다.

##### Outcome

이 가이드는 공급자 native 후크, Git 후크와 GitHub Actions 자동화를 구분해
각 행의 event·matcher·handler·차단 여부·timeout과 단위·소비자를 보여 주고,
실제 로딩 여부를 확인하는 순서를 안내한다. 주된 학습 목적은 `reference`다.

###### Boundaries

각 공급자의 native 의미와 관측은
[Claude provider note](../../../.claude/provider.md),
[Codex provider note](../../../.codex/provider.md)와
[Antigravity provider note](../../../.agents/providers/antigravity/provider.md)가,
수집 내용은 [Context and Memory](../../../.agents/governance/context-and-memory.md)
CTX-R022가, Git 후크 연결은 [Git Policy](../03.process/git.md)가 소유한다.
이 표는 등록된 설정을 옮겨 적은 것이며 native 로딩이나 차단의 실행 근거가
아니다. 모든 OS·도구 접근을 차단한다고 주장하지 않는다.

#### Prerequisites

##### Environment

- 현재 checkout의 `.claude/settings.json`, `.codex/hooks.json`,
  `.agents/hooks.json`, `scripts/githooks/`, `.github/workflows/`.
- 공급자 client가 실제로 로드한 구성을 보여 주는 화면이나 기록.

##### Authority

표를 읽고 등록 파일을 대조하는 일은 읽기 전용이다. 등록을 바꾸는 일은
해당 Task의 범위와 [Approval and Safety Policy](../04.quality/approval-and-safety.md)를
따른다.

#### Procedure

##### Steps

1. 아래 표에서 공급자와 event의 행을 찾는다. 공급자 handler는 모두 짧은
   동기 명령이며 전체 QA·세션 분석·네트워크 호출을 실행하지 않는다. 세션
   분석은 `scripts/session_analysis.py run`으로 따로 실행한다.

   | Provider | Event (matcher) | Handler | Blocks | Timeout | Consumer |
   | --- | --- | --- | --- | --- | --- |
   | Claude | `PreToolUse` (`Bash\|Write\|Edit\|MultiEdit\|NotebookEdit`) | `.claude/hooks/k8s-pre-edit.sh` → `scripts/provider_write_guard.py` | yes: exit 2, `onFailure: block` | 30 s | write guard, request brief |
   | Claude | `UserPromptSubmit` | `.claude/hooks/request-intake.sh` → `scripts/request_brief.py intake` | no | 10 s | request receipt |
   | Claude | `SessionStart` (`compact\|resume`) | `.claude/hooks/session-start.sh` | no | 10 s | reading instruction |
   | Claude | `SessionStart` (`startup\|resume\|clear\|compact`), `Stop`, `PreCompact`, `SubagentStart`, `SubagentStop`, `SessionEnd` | `.claude/hooks/session-capture.sh` → `scripts/session_capture.py hook` | no | 10 s | session capture |
   | Codex | `PreToolUse` (`Bash\|apply_patch`) | `.codex/hooks/pre-tool-use.sh` → `scripts/provider_write_guard.py` | yes: deny or exit 2 | 30 s | write guard, request brief |
   | Codex | `UserPromptSubmit` | `.codex/hooks/request-intake.sh` | no | 10 s | request receipt |
   | Codex | `SessionStart`, `Stop`, `PreCompact`, `SubagentStop` | `.codex/hooks/session-capture.sh` | no | 10 s | session capture |
   | Codex | `SessionEnd` | `.codex/hooks/session-capture.sh` | no | 3 s | session capture |
   | Antigravity | `PreToolUse` (`write_file\|edit_file\|run_command`) | `scripts/antigravity_hook.py pre-tool` → `scripts/provider_write_guard.py` | yes: `decision: deny` when the launcher starts | 25 s | write guard, request brief |
   | Antigravity | `PreInvocation` | `scripts/antigravity_hook.py intake` | no | 10 s | request receipt |
   | Antigravity | `SessionStart`, `PostInvocation`, `Stop` | `scripts/session_capture.py hook --provider antigravity` | no | 5 s | session capture |
   | Git | `pre-commit`, `commit-msg`, `pre-push` | `scripts/githooks/<name>` → `chained-hook.sh` | yes: nonzero exit | none | staged or pushed QA |
   | GitHub Actions | `push`, `pull_request` | `.github/workflows/ci.yml` | yes: required checks | job limits | hosted QA |
   | GitHub Actions | `pull_request` (`opened`, `synchronize`) | `.github/workflows/labeler.yml` | no | job limits | PR labels |
   | GitHub Actions | `pull_request`, `issues` (`opened`) | `.github/workflows/greetings.yml` | no | job limits | first-contribution greeting |

   표에 없는 공통 값은 다음과 같다. 공급자 handler의 입력은 stdin의 JSON
   한 건이며 모두 동기로 실행되고 재시도하지 않는다. 실행 기록은 stdout이
   아니라 capture 저장소와 request receipt에 남는다. 설정 owner는 각 등록
   파일의 provider note다. 실측 실행 시간은 아직 측정하지 않았다(`NOT_RUN`).
   등록 수는 Claude 9개, Codex 7개, Antigravity 5개다.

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
   각 client의 우선순위 규칙에 따라 모두 실행될 수 있다. `gitdml`이라는 이름의 도구는
   이 host에 설치되어 있지 않다(2026-12-12 확인).

##### Expected Results

표의 각 행이 등록 파일과 일치하고 `scripts/validate-agent-governance.py`가
세 공급자의 등록을 통과한다. 등록 일치는 native 로딩·차단의 실행 PASS가
아니다. 실제 로딩과 거절은 공급자별 관측으로 따로 기록한다.

#### Troubleshooting

##### Symptoms

- `AGENT-NATIVE-HOOK`은 등록된 event·matcher·handler·timeout 중 하나가
  계약과 다르다는 뜻이다. Antigravity의 timeout은 초 단위다.
- capture 실패는 native 작업 실패가 아니다. capture handler는 항상 0으로
  끝나고 Antigravity에는 `{}`만 출력한다.
- Antigravity `Stop`은 한 응답 흐름의 끝이다. 세션 종료나 writer drain으로
  쓰지 않는다.

##### Next Action

등록과 표가 다르면 등록을 정본으로 보고 이 표를 같은 변경에서 고친다.
native 관측이 없으면 해당 행의 로딩은 `NOT_RUN`으로 남긴다.

##### Lifecycle Traceability

| Promoted owner | Audience outcome | Operating surface |
| --- | --- | --- |
| N/A — no promoted owner | A06-HOOKS 요청에 따라 개발자와 검토자가 세 공급자, Git과 GitHub Actions의 후크를 한 표에서 찾고 등록 파일과 대조한다. | 이 checkout의 공급자 후크 등록, Git 후크 연결과 hosted CI |

## 적용과 확인

### 적용 방법

아래 역할별 본문에 기록된 사용 조건과 절차를 적용한다.

### 확인 기준

아래 역할별 본문의 검증·확인 조건과 그 한계에 따른다.

## 관계와 출처

### 관련 문서

관련 문서와 정본 링크는 아래 역할별 본문에서 확인한다.

### 외부 근거

공급자 후크 계약은 각 provider note가 인용하는 공식 문서를 따른다.
