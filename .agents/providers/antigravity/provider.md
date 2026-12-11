---
title: "Antigravity Provider Notes"
version: "0.2.0"
type: "governance/provider"
status: "draft"
owner: "platform"
updated: "2026-12-11"
---

# Antigravity Provider Notes

## 문서 개요

### 목적과 독자

Workers and maintainers use these notes for the `antigravity` execution
surface.

### 책임과 적용 범위

Native loading, the hook adapter and the observation state are scoped by
[Current Contract](#current-contract); common policy owns shared rules.

## 내용 계약

### 입력과 전제

Read the actual client identity, the root `AGENTS.md` and the common
execution policy before applying provider claims.

### 본문과 규칙

#### Overview

Describe Antigravity-native loading and hooks without duplicating shared
execution policy or the agent roster.

#### Authority Boundary

The runtime provider ID is `antigravity`; a Gemini model name is model
metadata, not a provider. Gemini CLI settings such as `.gemini/settings.json`
and `tools.sandbox` are not used. These notes grant no permission beyond
[agent execution](../../governance/agent-execution.md).

#### Governance Context

Antigravity reads the root `AGENTS.md`, which routes it to these notes and to
every folder `AGENTS.md` down to the file it changes, because it loads no
folder `AGENTS.md` below the root by itself.

#### Current Contract

- `.agents/hooks.json` runs `scripts/antigravity_hook.py pre-tool` on
  `PreToolUse` for `write_file`, `edit_file` and `run_command`, and
  `scripts/antigravity_hook.py intake` on `PreInvocation`, each from the
  repository top level found with `git rev-parse`.
- `pre-tool` maps a call onto `scripts/provider_write_guard.py --provider
  antigravity`; it answers `allow` only when the guard admits the change and
  `deny` on any refusal, adapter failure, unknown event, undocumented
  argument, path outside the workspace, command not run in the workspace
  root or command that asks to bypass the terminal sandbox. A relative `Path` is joined to the
  event `cwd`. The guard's user message is returned as the `allow` reason.
- A user input that differs from the session's current request takes a new
  request in `intake` and again in `pre-tool`, so the guard refuses until the
  new brief is shown and recorded.
- `run_command` is only partly checked: the guard sees the obvious write
  targets of a command (`>`, `>>`, `tee`, `sed -i`), not every effect.
- Known limits: a repeated identical prompt reuses its brief; a user input
  that changes within a turn would take a new request each time; two first
  calls racing on a new input can report a stale request ID once; the script
  runs from the checkout that holds the hook process; the guarded tool
  names and their argument allowlists follow the documented tools, so a tool
  Antigravity adds later is unguarded until it is listed.
- `.agents/hooks.json` also runs `scripts/session_capture.py hook --provider
  antigravity` on `SessionStart` and `Stop`; it prints nothing and always
  exits 0, so a failed capture leaves no failure record, and a session stays
  `partial` because Antigravity sends no `SessionEnd`. No Antigravity JSONL transcript exists on the operator host (its
  conversations are kept as `.db` files), so the transcript row schema is
  `UNKNOWN` and only row structure is kept.
- Role projections under `.agents/agents/` and native rules under
  `.agents/rules/` are not added yet; roles follow with A05 and rules with
  A07.

#### Validation and Refresh

The Antigravity CLI `agy` 1.5.27 is installed on the operator host. No native
session has run against this workspace yet, so loading of the hooks, a real
`deny` and `allow`, the brief shown before the first change and the meaning
of the `PreInvocation` event are `NOT_RUN`. How Antigravity treats a crashed,
timed-out or malformed hook, the hook process working directory and shell,
and the `timeout` unit are undocumented and `UNKNOWN`. If a failed hook does
not block the call, a hook that cannot start (for example outside a Git
checkout) leaves writes unguarded; the boundary is not claimed until a native
session observes a refusal. Static tests prove only the adapter's own
behaviour.

#### Related Documents

- [Agent Execution](../../governance/agent-execution.md)
- [Quality Policy](../../../docs/00.workspace/04.quality/quality.md)

## 적용과 확인

### 적용 방법

Follow the provider contract in its supported execution context.

### 확인 기준

Configuration checks and runtime observations are separate evidence.

## 관계와 출처

### 관련 문서

The related documents in the payload link common policy and provider owners.

### 외부 근거

| Source | Use |
| --- | --- |
| [Antigravity hooks](https://antigravity.google/docs/hooks) | Hook layout, matcher, events and decisions |
