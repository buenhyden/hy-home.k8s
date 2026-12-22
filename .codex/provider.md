---
title: "Codex Provider Notes"
version: "2.1.13"
type: "governance/provider"
status: "active"
owner: "platform"
updated: "2026-12-22"
---

# Codex Provider Notes

## 문서 개요

### 목적과 독자

Workers and maintainers use these notes for the `codex` execution surface.

### 책임과 적용 범위

Native loading and configuration are scoped by [Authority Boundary](#authority-boundary) and [Current Contract](#current-contract); common policy owns shared rules.

## 내용 계약

### 입력과 전제

Read the actual client identity, registry and common execution policy before applying provider claims.

### 본문과 규칙

#### Overview

Describe Codex-native loading and configuration without duplicating shared
execution policy or the agent roster.

#### Authority Boundary

`AGENTS.md` is the thin Codex gateway; `.codex/CODEX.md` is the local
baseline. Codex also loads a folder `AGENTS.md` natively for work below it;
those files carry folder agent rules and never widen the gateway. Native sandbox, approval, and configuration surfaces govern the
running client. The neutral registry owns shared role and permission meaning.

#### Governance Context

Load the gateway, [work lifecycle](../.agents/workflows/work-lifecycle.md), relevant
responsibility, and current Task. [Codex bindings](bindings.json) own concrete
model, reasoning, skill and native scope values; TOML role projections consume
those values under the neutral registry's role and permission-class ceiling.
Configured values alone do not prove provider resolution or tool enforcement.

#### Current Contract

Codex discovers project packages at `.agents/skills/<id>/SKILL.md`. Their
`agents/openai.yaml` sets `allow_implicit_invocation: false`; use explicit
invocation and read the selected role. `.codex/CODEX.md` is an explicitly read
team document, not a special automatic entry filename.

- Use `.codex/agents/*.toml` projections selected by the neutral registry when
  authorized delegation and the current runtime mechanism are available.
- Explicitly read required `.agents/skills/<id>/SKILL.md`
  procedures selected by the role. Root AGENTS and native role instructions
  require these reads; they do not register native skills.
- Use native sandbox and approval controls. [Codex bindings](bindings.json)
  map the neutral registry's permission class to a native `sandbox_mode`;
  [Claude bindings](../.claude/bindings.json) separately map that class to a
  native `tools` allowlist. Each role projection consumes its provider's
  binding. The validator checks this configuration, not whether a client
  applied it. The vendor states that `sandbox_mode` in a custom agent file does
  not override the parent: a child inherits the parent turn's sandbox and
  approval settings ([subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents),
  read 2026-12-22). The projected value records the intended ceiling only, so
  set the parent to read-only before it delegates to a read-only role.
- On the observed Windows Desktop over SSH path with App Server 0.169.0,
  the reviewer inherited the parent turn's writable scope despite the role
  projection. The client prepared the request without a named permission
  profile and with `workspaceWrite`. Before using this path for a read-only
  role, establish the active parent and reviewer runtime restriction on the
  exact path: a child role's projected `sandbox_mode` cannot narrow a writable
  parent. If the path cannot establish it, use a separately authorized
  read-only parent or full-process review boundary and verify source-write
  denial there. An independent host CLI check does not establish Desktop
  enforcement; keep the original failure separate. Apply the
  [approval and safety policy](../docs/00.workspace/04.quality/0002-approval-and-safety.md#requirements)
  when selecting the authorized review surface.
- On 2026-11-20 a separate Linux host `codex-cli 0.169.0` parent used an
  explicit profile with root denied, only the copied packet and required
  executables readable, and network disabled, plus `--ignore-user-config`,
  `--ephemeral`, and `-a never` for one representative review. In that surface,
  reading the copied source packet succeeded; a shell source write returned `EROFS`,
  a read of an existing outside dummy target returned `ENOENT`, network socket
  creation returned `EPERM`, and a child `apply_patch` was rejected. These
  observations support source-write denial for that profile and tested calls,
  not the original Desktop path or native role/model binding. Provider hook
  delivery and actual charge were not measured in this review.
- Observed on `codex-cli 0.153.4` (2026-09-06): the client reports `hooks` as a
  stable feature, and the documented surfaces are `.codex/hooks.json` and a
  `[hooks]` table in `.codex/config.toml`. `hooks.json` is adopted; the inline
  table is not, so one file holds the registration and the two cannot disagree.
  The project `.codex/config.toml` holds `[memories]` with
  `generate_memories = false` and `use_memories = false` and
  `approval_policy = "on-request"`, `sandbox_mode = "workspace-write"`,
  no workspace network access and `[shell_environment_policy]` with
  `inherit = "core"` and `ignore_default_excludes = false`; the validator
  rejects any other key or table, including `[hooks]`. `codex-cli 0.162.1`
  rejected an invalid `sandbox_mode` in this file on 2026-10-13, so the project
  layer is parsed. A later session observed that a dummy secret-named variable
  was absent, but did not isolate which setting removed it.
  `.codex/rules/default.rules` forbids, as argv prefixes, a subset of the
  command families the Claude deny list covers plus `gh release create` and
  `gh workflow run`, which the Claude settings allow, so Codex is stricter
  there; the validator pins its digest; option-first and reordered forms are
  not expressible as prefixes (a forced `git branch` form is caught only
  when its option comes first, or second directly after `-d`, `-m`, `-c`, `-r`,
  `-q` or their long forms, and the rules list it for that position; for example
  `-v -D` and `-q -fd` pass), so without sandbox network a network command
  still needs approval. It also forbids common readers (`cat`, `less`,
  `head`, `source` and the like) whose first argument is `.env` or
  `.env.local`. Codex has no file-read deny, so another argument
  position, another path to the file or a program that opens it itself is
  not covered, and the workspace sandbox can read the file; this is residual,
  not coverage. The hook
  registration exits 2 when its adapter cannot be found, and a changed hook
  needs the user's review through `/hooks`. The memory keys were
  found in the installed `codex-cli 0.162.1` binary on 2026-10-13 (static evidence);
  Codex applies a project config only to a trusted project, so the effect is
  separate runtime evidence.
  It registers `PreToolUse` on `Bash|apply_patch` and runs `.codex/hooks/pre-tool-use.sh`,
  this provider's own adapter for the shared guard at
  `scripts/provider_write_guard.py`. The documented payload carries `tool_name`
  and `tool_input`, and `tool_input.command` for `Bash` and `apply_patch`.
  `CLAUDE_PROJECT_DIR` is absent here, so the adapter derives the repository
  root from Git and forwards it as data.
- Native prerequisites reviewed on 2026-09-08: the
  [official hook documentation](https://learn.chatgpt.com/docs/hooks) requires
  a trusted project `.codex/` layer and review/trust of the current non-managed
  hook definition. The interactive `/hooks` command inspects sources and their
  review state. The user owns that trust decision; do not change global trust
  or bypass hook review to manufacture runtime acceptance.
- Project trust is a prerequisite for the project layer (observed 2026-09-27,
  `codex-cli 0.155.1`): an untrusted project ignores every project `.codex/`
  layer, including `agents/` and `hooks.json`, and a one-invocation `-c` trust
  override does not load it. After the user added a persisted
  `trust_level = "trusted"` entry for this checkout, all 17 projections became
  spawnable, and a spawned `code-reviewer` reported its bound model, `high` and
  `read-only`; the read-only sandbox rejected a probe `apply_patch`. The user
  owns that trust entry.
- [Codex bindings](bindings.json) own the current model of each tier and role.
  Rollout records of spawned threads (2026-09-27) show that the client applied
  each bound model and `model_reasoning_effort`. A ChatGPT account refuses a
  model its plan does not offer; `codex debug models` lists what the signed-in
  account can run and never decides a binding.
  The binding follows the [vendor's current models](https://learn.chatgpt.com/docs/models)
  by operator decision (2026-12-22), not the signed-in account's catalog, in
  the same grades as the other providers: Astra 6.3 for `supervisor` and
  `architect`, Sol 6.2 for the other `#top` roles and Terra 6.1 for the
  `#worker` roles. Effort is `high`, and `medium` for `doc-writer` and
  `wiki-curator`; the vendor reserves `xhigh` for a
  [measured benefit](https://developers.openai.com/api/docs/guides/reasoning).
  On that date (codex-cli 0.179.0) the signed-in ChatGPT account refused all
  three models, so the roles need an account that offers them; `gpt-6-luna` ran there.
  [Model selection](../.agents/governance/model-selection.md) owns this rule:
  Codex delegation is `DEFER` on that sign-in, and an agent must not rebind or
  substitute a model to clear it.
- The boundary for a non-authoring role on this provider is the parent
  session's operating-system sandbox, set to the `sandbox_mode` its binding
  maps under the neutral class ceiling. A delivered hook does not establish sandbox enforcement. On this
  host `bwrap` could not start the sandbox: on 2026-09-27 (`codex-cli 0.155.1`)
  a probe write was then refused fail-closed, and in a separate observation,
  whose date and client version are not recorded, commands ran outside the
  sandbox after approval. Isolation therefore remains unverified here. A role
  in a mutation-capable class uses the hook for scoped path decisions, not as an
  operating-system file or network boundary.
- Response contract observed in the installed client on 2026-09-06:
  `PreToolUse` accepts `permissionDecision`, `permissionDecisionReason` and
  `systemMessage`, and treats `decision:approve`, `continue:false`,
  `stopReason` and `suppressOutput` as unsupported. A non-zero exit that writes
  a reason to standard error blocks the call. The shared guard emits
  `systemMessage`, the exit-with-reason form and also
  `hookSpecificOutput.additionalContext` carrying its guidance, a line naming
  each write target's folder `AGENTS.md` paths on every write, and the text of
  that chain below the root `AGENTS.md`, which Codex loads itself (Codex only; Claude loads it through folder `CLAUDE.md` imports), once per session (on every call without a `session_id`; not again
  after a context compaction). The current documentation lists `additionalContext` for
  `PreToolUse`, but the response contract observed above on 0.153.4 listed
  only three fields. Delivery of `additionalContext` on 0.166.0 was
  unobserved (the 2026-11-06 probe hit the usage limit); the 0.172.0 and
  0.173.0 observations in the request-intake entry below record the guard's
  `PreToolUse` context and refusals, and the client's handling of the field
  itself is not separately recorded. If the client rejects the field, it
  may also drop the `systemMessage` in the same response; no allow or block
  control relies on either field.
- On this provider, as on the other, the path boundary only reports
  recognized redirection, `tee` and in-place `sed` targets and detects no
  interpreter-mediated or otherwise indirect write; the request-brief gate
  separately refuses a detected shell write while the request has no recorded
  brief ([SAFE-R017](../.agents/governance/approval-and-safety.md)). A patch envelope is different: its file headers reach the
  structured path pipeline and receive the same evaluation a structured write
  receives.
- That registration is tracked configuration checked by the governance
  validator and exercised against Codex-shaped payloads in
  `tests/test_k8s_pre_edit_hook.py`. These static checks do not establish event
  delivery. The operator's new trusted Codex session on 2026-10-14 observed a
  `PreToolUse` denial on an `apply_patch` probe with no file created after
  `/hooks` review. It also observed a dummy
  secret-named environment variable absent and a network approval prompt;
  those observations do not prove the environment filter's specific cause or
  sandbox isolation. Keep config parsing, hook delivery, rule matching, approval
  and sandbox enforcement as separate evidence lanes.
  The same session also recorded this chat's native hook denials while
  an intermediate validation Registry edit was incomplete, followed by a
  bounded repair and selected repository checks. That is further hook invocation
  evidence, not proof that the sandbox started.
- `hooks.json` also registers `.codex/hooks/session-capture.sh` on
  `SessionStart`, `Stop`, `PreCompact`, `SubagentStop` and `SessionEnd` for the
  local session capture of CTX-R022 in
  [context and memory](../.agents/governance/context-and-memory.md). On Codex
  CLI 0.169.0 (2026-11-18) a `codex exec` in this checkout
  parsed the entries and clamped the `SessionEnd` timeout to 3 seconds, but ran
  none of them: the client runs a project hook only after the user trusts that
  entry in the `/hooks` review, which stores a `trusted_hash` per entry in the
  user configuration. Only the pre-tool entry was trusted. The repository
  never edits that user configuration, so Codex capture starts after the
  user's review, and its delivery stays unobserved until then. The capture
  then recorded native Codex rows: `PreCompact` (auto) and `SessionStart`
  (`compact`) from 2026-11-20 to 2026-11-23, matching the transcript's
  `compacted` records (when that entry was first trusted is not recorded;
  a review recorded on 2026-12-01 trusted the current entries), and
  `SessionStart`, `Stop`, `SubagentStop` and `SessionEnd` on 2026-12-01,
  including a session after the adapter change of that day. Compaction
  through the changed adapter is not yet observed.
- `hooks.json` also registers `.codex/hooks/request-intake.sh` on
  `UserPromptSubmit` and forwards the payload to
  `scripts/request_brief.py intake`; the brief mechanics are owned by
  [request intake and questions](../docs/00.workspace/03.process/0001-sdlc.md#request-intake-and-questions).
  Like every project hook, the entry runs only after the user trusts it in
  the `/hooks` review; until then the guard refuses detected changes for a
  missing receipt.
  Whether the installed client shows that message is a separate observation
  not recorded here. Observed on codex-cli 0.172.0
  (2026-12-01): after the `/hooks` trust the intake
  delivered its context and a brief was recorded, but the receipt store sits
  under the Git common directory, which the `workspace-write` sandbox leaves
  read-only, so `record` succeeds only when the session adds that directory
  (`--add-dir .git/request-briefs`); otherwise it stops with `BRIEF-STORE`.
  Observed on codex-cli 0.172.0 (2026-12-02, operator-run, 11:36:58Z): after brief
  `7a529a66` was recorded, the guard's `PreToolUse` context fired on a nested
  `apply_patch` and admitted it. The operator had asked Codex to add one blank
  line at the end of `README.md`, and reverted the change afterwards. That is
  one admit path for one call, not a refusal path or coverage of other tools.
  Observed on codex-cli 0.173.0 (2026-12-03, operator-run, 02:08-02:09Z,
  session `01a239a8-de5a-7991-88fc-fa7e3248f535`): asked to add a blank line
  to `README.md` without a brief, Codex declined to skip it, recorded brief
  `074e33528daa5368` and only then ran `apply_patch`, which the guard admitted;
  a second turn recorded `750d4ec5014aa48f` and was admitted the same way. No
  change was attempted before a brief, so a guard refusal was not observed in
  Codex; the operator reverted the file.
  Observed on codex-cli 0.173.0 (2026-12-12, `codex exec`, agent-run with the
  operator's approval, session `01a269e0-36e0-7170-b8f6-a68e305837a6`): intake
  named the request, an `apply_patch` before a brief was refused by the
  `PreToolUse` hook (`BRIEF-NOT-SHOWN`), and capture recorded `SessionStart`,
  `Stop` and `SessionEnd`; a later run with `--add-dir` recorded its brief, but
  no admitted edit followed in that run (Codex's own patch matching and
  approval settings stopped it). The user-level model `gpt-6.1-sol` is not
  available to a ChatGPT account, so these runs used `-m gpt-6-luna`.
- Observed on codex-cli 0.172.0 (2026-12-02, operator-run): an explicit
  `$k8s-validate` was discovered natively and ran. Repository checks run with
  the interpreter that
  [local validation environment (WS-ENV-0001)](../docs/00.workspace/05.environment/0001-local-validation-environment.md)
  prepares, because the system `python3` lacks `pre_commit`. A run with it on
  2026-12-03 (operator-run, client version not recorded) passed the checks it
  reached; it did not run the full `staged` profile, skipped 17 custom-resource
  schemas, and deferred 9 external chart renders and live state.
- Native memory stays off (`[memories]` above); reusable context lives in the
  shared workspace memory store of
  [context and memory](../.agents/governance/context-and-memory.md). Re-observe
  repository/task state on resume.
- Not adopted: no project MCP server is registered in `.codex/config.toml`, no
  IDE shortcut or code-action configuration is tracked, and no model-generated
  test cases are used. Adding any of them is a separate scoped change.
- Follow `RTK.md` for shell tooling. Record an unavailable tool or runtime
  instead of inspecting private configuration to manufacture readiness.

#### Validation and Refresh

Validate registry/projection semantics and native configuration after relevant
changes. Check the intended installed client's documented configuration when a
native capability changes, and name the client identity a capability claim was
observed against. An undated capability denial is not a current contract. Separately evidence discovery, authenticated
execution, model resolution, sandbox/approval behavior, and event delivery;
repository-static PASS establishes none of them.

#### Related Documents

- [Codex Baseline](CODEX.md)
- [Agent Registry](../.agents/roles/registry.json)
- [Model Selection](../.agents/governance/model-selection.md)
- [Quality Policy](../docs/00.workspace/04.quality/0001-quality.md)

## 적용과 확인

### 적용 방법

Follow the provider contract in its supported execution context.

### 확인 기준

Configuration checks and runtime observations are separate evidence.

## 관계와 출처

### 관련 문서

The related documents in the payload link common policy and provider owners.

### 외부 근거

Repository policy and cited runtime observations support these claims; vendor references grant no authority.
