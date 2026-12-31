---
title: "Antigravity Provider Notes"
version: "0.7.5"
type: "governance/provider"
status: "active"
owner: "platform"
updated: "2026-12-31"
---

# Antigravity Provider Notes

## 문서 개요

### 목적과 독자

Workers and maintainers use these notes for the `antigravity` execution
surface.

Describe Antigravity-native loading and hooks without duplicating shared
execution policy or the agent roster.

### 책임과 적용 범위

Native loading, the hook adapter and the observation state are scoped by
[Current Contract](#current-contract); common policy owns shared rules.

## 내용 계약

### 입력과 전제

Read the actual client identity, the root `AGENTS.md` and the common
execution policy before applying provider claims.

### 본문과 규칙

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
  argument, path outside the workspace (except `write_file`/`edit_file` inside
  the session's own `$ANTIGRAVITY_APP_DATA_DIR/brain/<conversationId>/`
  artifact directory with no symlink traversal and matching
  `ANTIGRAVITY_CONVERSATION_ID`), command not run in the workspace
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
  antigravity` on `SessionStart`, `PostInvocation` and `Stop`. It writes `{}`
  to stdout, the only native output, keeps its own output and errors off
  stdout and always exits 0, so a failed capture leaves no failure record.
  `PostInvocation` records one lifecycle row after each invocation; no
  transcript cursor is kept, since no Antigravity transcript is readable here.
  `Stop` ends one response flow, never the session or a writer drain, so a
  session stays `partial` because Antigravity sends no `SessionEnd`.
  `PostToolUse` is not registered: it fires on every tool call and capture
  keeps nothing per call.
- Every handler `timeout` is whole seconds, the documented unit (default 30):
  `pre-tool` 25 with a 20-second internal limit on the guard, `intake` 10 and
  capture 5. The adapter takes the event kind only from its command argument;
  a call without a known kind is a `deny`, and an unreadable intake event
  answers `{}` because intake only observes. A guard or intake launcher started
  outside a Git checkout or without `python3` prints a `deny` or `{}` itself; a
  native kill still leaves stdout empty. The validator checks the hook set,
  events, matcher, timeout range, scripts and capture's JSON output. No Antigravity JSONL transcript exists on the operator host (its
  conversations are kept as `.db` files), so the transcript row schema is
  `UNKNOWN` and only row structure is kept.
- `.agents/agents/<role>.md` holds one projection for each registry role;
  the operator approved all of them, `governance-steward` included. Each
  sets `name`, `description`, `mainAgent: false`, `subagent: true`, the
  class-scoped `tools` and `commandExecutionPolicy` (`off` or `sandbox` for
  non-mutating classes, `sandbox` for `scoped-authoring`) owned by
  [Antigravity bindings](bindings.json), and `skills` listing the exact
  canonical `.agents/skills/<id>/SKILL.md` paths from the registry when the
  role requires skills. Its body lists the common role, the registry, the
  work lifecycle and the role's skill procedures as reads. `model`,
  `mcpServers` and `plugins` are left out. The vendor documents `read_file`,
  `commandExecutionPolicy` (`off`, `auto`, `eager`, `sandbox`) and `skills`
  as paths ([subagents](https://antigravity.google/docs/subagents/),
  [hooks](https://antigravity.google/docs/hooks), read 2026-12-22); adopting
  them in tracked projections establishes static repository configuration
  parity only and does not prove native runtime enforcement until directly
  observed. An omitted `model` means
  `inherit`, so a role runs on the model and thinking level of its parent
  session. The [field](https://antigravity.google/docs/subagents/) takes only
  `inherit`, `flash` or `pro` (read 2026-12-22), never a model name, and has no
  thinking level; `pro` does not promise the newest model.
- [Antigravity bindings](bindings.json) therefore name the model and effort a
  role's parent session must run on, in the same grades as the other providers
  ([MODEL-R001 and MODEL-R002](../../governance/model-selection.md#requirements)):
  Gemini 4 Neon for the lead and top grades, Gemini Helium for the worker grade.
  Join them as `<model>-<effort>` for the CLI:

  | Roles | Session |
  | --- | --- |
  | `supervisor`, `architect` and the `#top` roles | `agy --model gemini-4-neon-high` |
  | `#worker` roles | `agy --model gemini-helium-high` |
  | `doc-writer`, `wiki-curator` | `agy --model gemini-helium-medium` |

  One session has one model, so roles of different grades need separate
  sessions. The binding selects nothing by itself; a session started without
  `--model` uses the label that `/model` saved in the user's settings.
  Observed on 1.6.1 (2026-12-22, print mode): `gemini-helium-high` and
  `gemini-helium-medium` answered, and `gemini-4-neon-high` first stopped at
  the account quota (429); on 1.6.2 later that day it answered too. Role
  inheritance of the session model is not yet observed. Neon needs a
  [paid plan](https://antigravity.google/docs/models/); Helium is on every plan.
- The validator classes
  `run_command` as a read tool for a binding's class ceiling; that is
  advisory, as for Claude's `Bash`, because a shell can write. All seventeen
  `.agents/agents/*.md` projections statically declare class-scoped `tools`,
  `commandExecutionPolicy` and `subagent: true`; however, until native runtime
  enforcement of those fields is directly observed, static parity alone does
  not prove runtime confinement and mutating roles still rely on the role text
  and the write guard. Historically observed on `agy` 1.5.29 (2026-12-12,
  agent-run with the operator's approval): prior to adopting `tools` across all
  seventeen projections, the invocable custom agents were the nine projections
  then marked `subagent: true`, and one `invoke_subagent` turn ran two `self`
  children that overlapped.
- Skills: Antigravity documents `.agents/skills/<name>/SKILL.md` as its
  workspace skill path, so it reads the same eighteen canonical skills as
  the other providers, with no copy and no wrapper of the same name. It may
  pick a skill by relevance as well as by an explicit request. The
  `disable-model-invocation` key is Claude's switch and Codex keeps its own
  sidecar; neither is an Antigravity control, so explicit-only use is this
  repository's policy for Antigravity, not a native guarantee. Which skills
  it discovers and how a personal or plugin skill of the same name ranks were
  open until observed. Observed on `agy` 1.5.29 (2026-12-12): none of the
  seventeen repository skills then registered, all `disable-model-invocation: true`, is in
  the model-visible list, and an explicit `/docs-stage-routing` delivered that
  skill's body verbatim; same-name ranking stays
  `UNKNOWN`.
- Native rules under `.agents/rules/` are not added: the root `AGENTS.md`,
  which Antigravity reads natively, already carries the workspace
  instructions, and a rule file would be a second copy.

#### Validation and Refresh

Observed on `agy` 1.5.29 (2026-12-12, print mode, agent-run with the
operator's approval): the hooks in `.agents/hooks.json`
loaded; `PreInvocation` made a request receipt; a write without a brief was
denied ("tool call denied by pre-tool hook: [FAIL] BRIEF-NOT-SHOWN") and left
no file; after the session recorded its brief an edit was allowed and applied;
capture recorded `SessionStart`, `PostInvocation` and `Stop`. Headless print
mode denies a tool that needs an interactive permission, so the hook decides
only for tools allowed natively. The vendor documents that a workspace hook
fails open: a missing binary, a nonzero exit, a timeout, invalid JSON or an
unknown `decision` is ignored and the tool call proceeds
([hooks](https://antigravity.google/docs/hooks), read 2026-12-22). The adapter
therefore exits 0 with a `deny` on every refusal it can catch, and the launchers
answer a `deny` outside a checkout or without `python3`; a native kill or the
hook's own timeout leaves the write unguarded. Hooks run through `sh` on Linux,
and the hook process working directory stays `UNKNOWN`. Interactive IDE sessions are not separately observed.

## 관계와 출처

### 관련 문서

- [Agent Execution](../../governance/agent-execution.md)
- [Quality Policy](../../../docs/00.workspace/04.quality/0001-quality.md)

### 외부 근거

| Source | Use |
| --- | --- |
| [Antigravity hooks](https://antigravity.google/docs/hooks) | Hook layout, matcher, events and decisions |
| [Antigravity subagents](https://antigravity.google/docs/subagents/) | Custom agent path, field names and parent permission inheritance |
