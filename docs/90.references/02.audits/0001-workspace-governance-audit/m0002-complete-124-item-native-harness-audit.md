---
title: "Complete 124-Item Native Harness and Zero-Bloat Workspace Audit"
version: "0.1.0"
type: "reference/audit"
status: "draft"
owner: "platform"
updated: "2027-01-01"
artifact_id: "AUD-0001-m0002"
---

# Reference: Complete 124-Item Native Harness and Zero-Bloat Workspace Audit

## 문서 개요

### 목적과 독자

This Stage 90 audit member records the complete, zero-omission, zero-abbreviation 124-item Spoke audit of `hy-home.k8s` (`Host 192.168.0.13`, Linux) against the Antigravity 2027.01 Complete Master Edition governance and native-harness specification. It diagnoses native languages, frameworks, foreign runtime scripts, Zero-Bloat prune targets, conflicts, omissions, and 2027.01.01 model lineup gaps so `Project-Template` (Hub) and `hy-home.k8s` maintainers can classify common standards versus repository-specific native implementations without omission.

### 책임과 적용 범위

This audit member owns only the observed repository state on `2027-01-01` (branch `antigravity/wave1-k8s-fixes`, `HEAD` `6bf72fbeb`), the 1:1 traceability assessment of all 124 specification items, and the structured handoff baseline for `Project-Template`. It never defines active policy, grants approval authority, mutates live clusters, or supersedes canonical owners under `docs/00.workspace/`, `docs/01.requirements/`, `docs/05.operations/`, and `.agents/`.

## 내용 계약

### 입력과 전제

- Repository root: `/home/hyunyoun/data/hy-home.k8s` (`SPOKE mode`, Linux `192.168.0.13`).
- Git baseline: branch `antigravity/wave1-k8s-fixes` at `6bf72fbeb` (containing Wave 1 commits `506261b9a`, `b52958285`, and `6bf72fbeb` on top of `main` `9f61e4805`, working tree clean).
- Detected primary domain stack: Declarative Kubernetes (k3d/k3s) GitOps infrastructure (`158` files under `gitops/`, `infrastructure/`, `policy/`) using **YAML** (Kustomize, Argo CD root Application & ApplicationSet, Istio, cert-manager, External Secrets Operator/OpenBao, Traefik, MetalLB, Alloy/Prometheus/Tempo/Valkey), **Helm** chart pins, **OPA Rego** (`policy/conftest/kubernetes.rego`), and **POSIX Shell** (`6` tracked `.sh` scripts under `scripts/`, `infrastructure/bootstrap-local.sh`, `.claude/hooks/*.sh`, `.codex/hooks/*.sh`).
- Detected foreign / heavy current harness runtimes: **Python 3.14** (`62` scripts under `scripts/`, `107` test modules under `tests/`, external venv `$HOME/.venvs/hyhome-validation`) and **Node 26** (`.nvmrc` / `.node-version`, used solely for `markdownlint-cli2`).
- Live Antigravity model registry check (`agy models` on `192.168.0.13`): confirmed active models `gemini-4-carbon-{low,medium,high}`, `gemini-4-neon-{low,medium,high,xhigh}`, `gemini-helium-{low,medium,high,xhigh}`, `gemini-4-hydrogen-{low,medium,high,xhigh}`, `gemini-pro-orchestrator-{neon,}`, `claude-opus-5-5-*`, and `claude-sonnet-5-5-*`.
- Inter-session transport verified: `herdr` CLI `v0.9.5` running on `/home/hyunyoun/.config/herdr/herdr.sock` with Hub target `project-template` (`pane_id: wT:p1`, session `e3bebe17-d4b0-450f-9c43-9525301e7dc4`, `/home/hyunyoun/data/Project-Template`).
- External staging specifications were read read-only and never copied into this Git repository.

### 본문과 규칙

#### Scope

##### Subject

This audit evaluates `hy-home.k8s` across all 124 items of the 2027.01 Master Specification: Workspace Common (`WC-01` to `WC-03`), AI Agent and Harness Engineering (`AI-01` to `AI-67` plus 4 cumulative extensions), CI/CD (`CI-01` to `CI-06`), QA and Testing (`QA-01` to `QA-04`), Development and SDLC (`SDLC-01` to `SDLC-05`), Policy (`POL-01` to `POL-03` plus ephemeral folder deletion), Documentation (`DOC-01` to `DOC-18`), and Constraints (`CON-01` to `CON-14`, covering all 18 original constraints). It establishes exact current status, gaps, conflicts, foreign runtime exposure, and Zero-Bloat pruning candidates prior to Hub synthesis in `Project-Template`.

###### Reference Type

This document is a dated Spoke repository governance and native-harness audit (`reference/audit`, `AUD-0001-m0002`) complementing `AUD-0001-m0001` and feeding the `herdr` audit-report packet to `Project-Template`.

###### Authority Boundary

This record establishes only static repository inspection on `6bf72fbeb`, local CLI observations (`agy models`, `herdr status`, `herdr agent list`), and prior verified Wave 1 test evidence. It cannot authorize `main` pushes, unmerged worktree deletion (`.worktrees/design-package-spec`), live k3d/Argo CD/OpenBao changes, raw secret inspection, or hosted GitHub Actions execution (`NOT_RUN`).

##### Read Coverage

Coverage includes top-level manifests, `gitops/`, `infrastructure/`, `policy/`, `examples/`, `.agents/`, `.claude/`, `.codex/`, `.github/`, `scripts/`, `tests/`, `docs/` (`00.workspace/`, `01.requirements/`, `02.architecture/`, `03.specs/`, `05.operations/`, `90.references/`, `98.archive/`, `99.templates/`), and local runtime directories (`.workspace/`, `.workspace-memory/`, `.workspace-test/`, `.worktrees/`, `.git/request-briefs/`). Raw secret files (`.env`, `secrets/`) were not read.

###### Criteria and Inspected Surface

| Criterion | In-scope surface |
| --- | --- |
| Native stack & foreign runtime inventory (Sec 0.1-0.2) | `gitops/`, `infrastructure/`, `policy/`, `scripts/` (`62` `.py`, `6` `.sh`), `tests/` (`107` `.py`), `.nvmrc`, `.node-version`, `.python-version`, `.ruff.toml`, `ty.toml`, `.pre-commit-config.yaml` |
| 2027.01.01 model lineup & provider surfaces (Sec 0.3, AI-29-31) | `.claude/{bindings.json,settings.json,settings.local.json,commands/,hooks/,agents/,skills/}`, `.codex/{bindings.json,config.toml,hooks.json,hooks/,agents/,rules/}`, `.agents/providers/antigravity/{bindings.json,provider.md}`, `agy models` output |
| Workspace Common & Runtime Folders (WC-01 to WC-03) | `docs/00.workspace/`, `.agents/`, `.gitattributes`, `.gitignore`, `.workspace/`, `.workspace-memory/` (`sessions.sqlite3` `891 MiB`), `.workspace-test/`, `.git/request-briefs/` (`383` files) |
| AI Agent Harness, Skills, Roles & Guards (AI-01 to AI-67) | `.agents/{governance,roles,skills,prompts,knowledge,config,evaluations,workflows,hooks.json}`, `scripts/{request_brief,workspace_memory,session_capture,provider_write_guard,antigravity_hook,edit_feedback,work_parallel,validate-agent-governance}.py` |
| CI/CD, QA, SDLC & Policy (CI-01-06, QA-01-04, SDLC-01-05, POL-01-03) | `.github/{workflows/*.yml,dependency-policy.json,dependabot.yml}`, `.cz.toml`, `.gitleaks.toml`, `.secrets.baseline`, `scripts/{qa,run-validation-lane,run-contract-tests,check-upstream-versions,validation/registry.json}.py`, `docs/00.workspace/{03.process,04.quality,05.environment}/` |
| Documentation, Templates & `02.architecture` (DOC-01 to DOC-18) | `docs/02.architecture/` (`5` README/gateway files only), `docs/03.specs/`, `docs/98.archive/`, `docs/99.templates/{registry.json,01.contracts/*,02.templates/**}`, `scripts/{document_contracts,document_language,document_lifecycle,document-generator,validate-markdown-profiles}.py` |

###### Sources

- Local repository snapshot: `hy-home.k8s` `antigravity/wave1-k8s-fixes` `6bf72fbeb` (observed `2027-01-01`).
- Prior 66-item baseline and Wave 1 verification record: `AUD-0001-m0001` (`docs/90.references/02.audits/0001-workspace-governance-audit/m0001-workspace-audit-and-wave1-remediation.md`).
- Live host tool probes on `192.168.0.13`: `agy models`, `herdr status`, `herdr agent list` (observed `2027-01-01`).
- Unmerged local worktree inspected read-only: `.worktrees/design-package-spec` (`claude/design-place-decision`, `93a561f5e`).

#### Findings

Across the 124 audited items, `hy-home.k8s` already possesses mature K8s/GitOps static validation, Git hook enforcement, Stage 99 contract automation, and Wave 1 fixes (`506261b9a`, `b52958285`). However, it diverges sharply from the 2027.01 Master Specification in six structural areas: (1) heavy foreign runtime footprint (`62` Python scripts + `107` Python tests + Node 26 for markdownlint) on a declarative YAML/Helm/Rego/POSIX-Shell k3s infrastructure repo; (2) substantial Zero-Bloat overhead (`docs/02.architecture/` empty stub, `20` role files x `4` projections, `24,854`-line template registry monolith, `3,983`-line validation registry monolith, `383` stale `.git/request-briefs/` receipts, `891 MiB` POSIX-only `sessions.sqlite3`, `.claude/commands/` and empty `.claude/worktrees/`, unused `mdx`/`vault-wikilink`/`openapi` contract schemas, `.pytest_cache/`, undocumented `.workspace-test/`); (3) incomplete 2027.01.01 model lineup (`Haiku 5.5`, `GPT-6 Luna`, `gemini-4-carbon`, `gemini-4-hydrogen` absent from bindings; no `harness-routing.json`); (4) direct policy/code conflicts (`scripts/request_brief.py:235` caps per-session question budget instead of allowing unlimited per-request Q&A; `.agents/` uses Korean common-envelope headings; `template-feedback` uses Python and `owner: Ops Manager`; no `doc-hygiene-auditor`, no `GEMINI.md`, no `workspace-profile.yaml` or `harness-manifest.json`); (5) missing harness runtime primitives (`verify:fast` single native entry, bounded `Stop` self-healing loop, 8-field atomic `tasks.md` linter, independent evaluator agent, multi-budget ceilings, OTel GenAI tracing, 15-30 fixed regression eval set); and (6) Stage 00/99 schema drift (`docs/02.architecture/` still present, 7-key vs 8-key Frontmatter, missing `docs/00.workspace/{01.descriptions,02.decisions,03.diagrams}` top-level alignment vs nested `00.workspace/02.architecture/*`).

##### Evidence

###### Domain 1: Workspace Common (WC-01 to WC-03)

| ID | Requirement | Current State in `hy-home.k8s` | Scope | Gap / Conflict / Prune Target |
| --- | --- | --- | --- | --- |
| WC-01 | Clear separation of `docs/00.workspace/` (human SSOT, Korean) vs `.agents/` (AI harness SSOT, English) | Partially separated via `governance-ownership.json`; however `.agents/` retains Korean common-envelope headings (`40` files) and `0004-git.md` duplicates `.agents/governance/git.md` | Common + Local | Remove Korean headings from `.agents/`; collapse duplicate Git policy; keep `docs/00.workspace/` human-Korean only |
| WC-02 | Cross-doc duplication/conflict cleanup, `.gitattributes` (LF), native `.gitignore` | `.gitattributes` and `.gitignore` exist, but `.gitignore` lacks `.workspace-tmp/` and `.workspace-sessions/` isolation; `RTK.md` and `.pytest_cache/` reference unused pytest; `.markdownlint-cli2.yaml` keeps 8 stale suppressions | Common + Local | Deduplicate policy prose, enforce LF in `.gitattributes`, add `.workspace-tmp/` & `.workspace-sessions/` to `.gitignore`, prune `.pytest_cache/` |
| WC-03 | Reorganize `.workspace` into `.workspace-tmp/` (deleted on exit), `.workspace-memory/`, `.workspace-sessions/` | Legacy `.workspace/` still exists; `.workspace-memory/` holds `891 MiB` `sessions.sqlite3` (mixing sessions into memory); `.workspace-sessions/` absent; `.workspace-test/` undocumented | Common | Split session logs/briefs/locks out of `.workspace-memory/` into `.workspace-sessions/`; replace `.workspace/` with ephemeral `.workspace-tmp/` deleted on exit |

###### Domain 2: AI Agent and Harness Engineering (AI-01 to AI-67 + Extensions)

| ID | Requirement | Current State in `hy-home.k8s` | Scope | Gap / Conflict / Prune Target |
| --- | --- | --- | --- | --- |
| AI-01 | Common `workspace-memory` across Codex/Claude/Antigravity covering all 9 targets | `workspace_memory.py` + `sessions.sqlite3` exist (POSIX-only, 5 unmigrated entries in `workspace-runtime-profile.json`); missing promotion gate, `facts/`/`shared/`/`handoffs/`/`captures/`/`diagnostics/` layout, and provider-native bridge | Common | Implement 9-target schema & promotion gate in Hub; migrate 5 entries and cap/split `sessions.sqlite3` |
| AI-02 | Common `workspace-sessions` (physical split, Session RBAC, CWD guard, compaction, locks, persistence) | Sessions live inside `.workspace-memory/sessions.sqlite3` and `.git/request-briefs/` (`383` files); no Session RBAC, no structured compaction, no heartbeat/TTL resource locks | Common | Physically separate `.workspace-sessions/{session-id}/`, add RBAC/locks/compaction/checkpoint resume |
| AI-03 | Common `request-brief` (`RB-YYYYMMDD-SEQ`, 7 sections, unlimited per-request Q&A) | `scripts/request_brief.py` enforces 6 JSON keys (`goal`, `scope`, `keep`, `change`, `questions`, `checks`) in `.git/request-briefs/`; line `235` caps question budget per session | Common | Adopt 7-section `RB-YYYYMMDD-SEQ` markdown schema under `.workspace-sessions/`; remove per-session question cap |
| AI-04 | `.env` security & Sandbox-as-a-Tool check | `.env` ignored, `.gitleaks.toml` + `check-secret-handling.sh` active; Antigravity/Claude/Codex hooks partially gate secrets; no explicit Sandbox-as-a-Tool policy | Common + Local | Add read/write `.env*`/`secrets/` PreToolUse deny with corrective stderr; codify Sandbox-as-a-Tool |
| AI-05 | Separate repo-specific skills from cross-repo common skills | All `18` skills sit flat under `.agents/skills/` without `.agents/local/` separation (`6` K8s/GitOps skills mixed with `12` common skills) | Common + Local | Preserve `6` K8s/GitOps skills in `.agents/local/skills/`; align `12` common skills to Hub catalog |
| AI-06 | Common skills unified `SKILL.md` contract + native-language `scripts/` adapter | `template-feedback` ships Python script; other skills have no `scripts/` adapters | Common | Standardize `SKILL.md` + JSON/MD contracts in Hub; deploy POSIX Shell adapters for `hy-home.k8s` |
| AI-07 | Audit `rule`, `role`, `agents`, `governance`, `knowledge`, `prompts`, `skills`, `config` | `20` files in `.agents/roles/` projected across 4 directories (`68+` files); `14` roles duplicate common envelope; `wiki-curator` misnamed; `network-reviewer`/`observability-reviewer` bind only `risk-report` | Common + Local | Consolidate roles, prune non-K8s roles (`wiki-curator`), remove duplicate prose envelopes |
| AI-08 | System design governance (orchestration, memory tiers, MCP/API, `SKILL.md`) | Partial prose in `WS-AD-0001`/`WS-AD-0003`; lacks MCP deferred loading and memory tier promotion rules | Common | Codify in Hub governance and sync slim reference to `hy-home.k8s` |
| AI-09 | Implementation governance (prompts, skill specs, tool bindings, context routing, native guardrails) | Covered for Python/markdown in `validate-agent-governance.py`; lacks native Shell/K8s guardrail mandate | Common + Local | Align implementation governance to native POSIX Shell + K8s CLI for `hy-home.k8s` |
| AI-10 | Test/Eval governance (Golden Dataset, trajectory verification, red-teaming) | `.agents/evaluations/results.md` has `0` cycles; no Golden Dataset, trajectory checker, or red-team harness | Common + Local | Add Hub eval framework + K8s/ESO/RBAC trajectory & prompt-injection red-team cases |
| AI-11 | Bounded `Stop` self-healing loop (max retries, failure-hash abort, fast unit/verify) | `edit_feedback.py` advises only; no bounded `Stop` hook loop with identical-failure-hash stop | Common + Local | Implement bounded `Stop` loop (max `2` retries, `stop_hook_active` guard, `<=15s` `verify:fast`) |
| AI-12 | Integrated deployment governance (code + prompts + skills + model versions + Canary) | GitOps/Argo CD handles cluster sync; no prompt/skill/model bundle versioning or canary rollout contract | Common + Local | Add `harness-manifest.json` bundle versioning + Argo CD progressive/canary sync policy |
| AI-13 | Deploy hold gate (1st-pass AI security/style review + hook Hold for prod/external/live cluster) | `kubectl`/`vault` mutating commands denied in hooks; no integrated 1st-pass AI review + `Tier 3` Hold flow | Common + Local | Unify `kubectl`/`helm`/`argocd`/`vault` live-cluster mutations under `Tier 3` Hold + 1st-pass AI review |
| AI-14 | Operations & maintenance (tracing, token cost/latency, failure-log-to-eval flywheel) | `work_observe.py` and `work_forecast.py` exist as basic scripts; no OTel GenAI tracing, cost tracking, or auto-eval flywheel | Common | Add OTel GenAI run telemetry & failure-to-Golden-Dataset flywheel in Hub |
| AI-15 | 4 hook categories (Safety, Auto-Format/Lint, Verification Loop, Context/Memory Sync) | Safety (`provider_write_guard.py`, `antigravity_hook.py`) and partial feedback exist; auto-format opt-in, `Stop` verify loop, and memory sync hooks incomplete | Common + Local | Complete all 4 hook categories in POSIX Shell wrapper with native K8s fast checks |
| AI-16 | Global instructions (structure, commands, conventions, immediate review-mistake feedback) | Root `AGENTS.md` is a thin gateway (`74` lines) pointing to `work-lifecycle.md`; lacks direct single `verify:fast` command and review-mistake-to-lint feedback loop | Common + Local | Make root `AGENTS.md` a ~100-line Table of Contents with fixed cache prefix and `verify:fast` |
| AI-17 | Modular skills separating specialized domain knowledge | Good base (`6` K8s skills), but repetitive operational rules still sit inline in long `provider.md` (`15-17 KB`) and `AGENTS.md` files | Common + Local | Extract repetitive workflows into modular skills; slim `provider.md` files |
| AI-18 | Non-negotiable rules enforced in deterministic code (not LLM judgment) | Strong Python validators + Git hooks exist; missing code checks for `tasks.md` 8 fields, Touch Paths, model IDs, foreign runtime drift, and `.workspace-tmp/` residue | Common + Local | Encode all non-negotiables in deterministic POSIX Shell / K8s CLI / Hub validators |
| AI-19 | Continuous Evals (versioned agent config + CI accuracy/trajectory regression) | Agent configs are Git-tracked, but CI runs zero eval or trajectory regression checks | Common | Add 0-token deterministic PR harness eval + Nightly LLM trajectory eval |
| AI-20 | Tiered Model Routing (frontier/architect vs implementer vs fast explorer) | Bindings have only 2 capability tiers (`top`/`worker`) + 2 overrides; missing Tier C fast explorer (`Haiku 5.5`, `GPT-6 Luna`, `gemini-4-hydrogen`) and `harness-routing.json` | Common | Adopt 4-tier `harness-routing.json` + 0-token deterministic-first layer |
| AI-21 | Minimal JIT context injection per `tasks.md` unit | No automated JIT loader from `Context Inputs`; agents manually discover files across deep doc trees | Common | Enforce `Context Inputs` and `Allowed Touch Paths` in atomic `tasks.md` |
| AI-22 | Parallel `git worktree` execution + merge test-hook conflict checks | `scripts/work_parallel.py` exists (`Python`), `.worktrees/` used, but `.claude/worktrees/` duplicates it and `tasks.md` `Depends On` automation is absent | Common | Unify under `.worktrees/`, prune `.claude/worktrees/`, bind to `tasks.md` `Depends On` |
| AI-23 | `max_parallel_agents` concurrency limit | No explicit `max_parallel_agents` ceiling enforced in config or worktree runner | Common | Add `max_parallel_agents` cap in `.agents/config/` and enforce in worktree dispatcher |
| AI-24 | Unified cross-repo naming & comprehensive scope for common agents/skills | Some names align (`code-reviewer`, `security-auditor`), others diverge (`wiki-curator` in K8s repo, missing `independent-evaluator`, `doc-hygiene-auditor`) | Common | Align common role/skill names to Hub canonical registry |
| AI-25 | Ambiguity analysis & clarification Q&A before locking scope | `request_brief.py` enforces brief recording but discourages follow-up Q&A via session question cap | Common | Adopt mandatory ambiguity analysis & clarification loop before implementation |
| AI-26 | External research-backed common AI Agent governance catalog | `WS-AD-0001`/`0003` cite internal ADRs only; lack 2026-2027 external harness engineering sources | Common | Hub (`Project-Template`) conducts external research and publishes common standard |
| AI-27 | Common vs repo-specific dependency boundary | Common `.agents/` files embed K8s-specific paths and repo-specific counts | Common + Local | Decouple common core from `hy-home.k8s` specifics; isolate K8s rules in `.agents/local/` |
| AI-28 | Autonomy scope, allowed/forbidden actions, failure HITL criteria | Split across `0002-approval-and-safety.md` and `.agents/governance/agent-execution.md`; lacks unified `Tier 0~3` table | Common | Consolidate into single `Tier 0~3` x `Draft-Commit` autonomy & HITL matrix |
| AI-29 | Claude Code (`.claude/`) 2027.01.01 native updates | Uses unversioned `fable`/`opus`/`sonnet` (missing `Fable 5.2`, `Opus 5.6`, `Sonnet 5.6`, `Haiku 5.5`), symlinked `.claude/skills/*`, legacy `.claude/commands/` (`4` files), empty `.claude/worktrees/`, no `.claude/rules/` | Common + Local | Update to 2027.01.01 models x `effort`, render skills (cross-OS), add `.claude/rules/`, prune `.claude/commands/` & `.claude/worktrees/` |
| AI-30 | OpenAI Codex (`.codex/`) 2027.01.01 native updates | `bindings.json` has `gpt-6.3-astra`/`gpt-6.2-sol`/`gpt-6.1-terra`, missing `gpt-6-luna`; `config.toml` minimal (`704 B`), lacks full `model_reasoning_effort` profiles & MCP filters | Common + Local | Add `gpt-6-luna` Tier C and update `.codex/config.toml` profiles (account-access `DEFER` noted) |
| AI-31 | Antigravity (Gemini) 2027.01.01 native updates | `bindings.json` has `gemini-4-neon` & `gemini-helium` only (missing live-verified `gemini-4-carbon` and `gemini-4-hydrogen`); no root `GEMINI.md` wrapper; no `.agent/rules/` or `.agent/workflows/` | Common + Local | Bind all 4 live models (`carbon`/`neon`/`helium`/`hydrogen`), add `GEMINI.md`, `.agent/{rules,workflows,skills}/` |
| AI-32 | Modularize prose into `rule`/`agent`/`skill` where superior | Long normative prose in `provider.md` and `docs/00.workspace/` duplicates machine rules | Common + Local | Convert actionable constraints into `.agent/rules/`, `.claude/rules/`, and modular skills |
| AI-33 | `doc-hygiene-auditor` skill via `/skill-creator` propagated to all sessions | Completely missing in `hy-home.k8s` | Common | Receive Hub `doc-hygiene-auditor` contract + POSIX Shell `scripts/` adapter and register across all providers |
| AI-34 | `template-feedback` skill overhaul (skill-internal folders only, native scripts) | Exists (`v1.0.5`) with internal folders, but `status: draft`, `owner: Ops Manager`, and uses Python `scripts/template-feedback.py` | Common | Promote to `active`, fix owner, replace Python script with POSIX Shell native adapter |
| AI-35 | Unlimited per-request clarification Q&A (no per-session cap) | **CONFLICT**: `scripts/request_brief.py:235` explicitly enforces a single session-wide question budget | Common | Remove per-session cap and generate per-request `RB-YYYYMMDD-SEQ` briefs |
| AI-36 | `harness-routing.json` (4 tiers + 0-token + loop escalation) | Missing (`.agents/config/` lacks `harness-routing.json`) | Common | Add `.agents/config/harness-routing.json` with 2027.01.01 models and `escalate_after_consecutive_identical_failures: 2` |
| AI-37 | Zero-Bloat pruning of unnecessary governance/rules/roles/skills/foreign scripts | High bloat observed (see Section 3 Zero-Bloat Prune Targets table) | Common + Local | Execute Zero-Bloat prune list after Hub directive |
| AI-38 | Mandatory pre-implementation clarification on every new/ambiguous request | Partially covered by `request_brief.py`, blocked on follow-up prompts by session cap | Common | Enforce per-request clarification loop in `work-lifecycle` & `request-brief` |
| AI-39 | Re-calibrate harness freedom for new model generations | Legacy verbose guardrails remain in `provider.md` and role files (`68+` files) | Common | Slim hand-holding prose during Hub sync and verify via regression evals |
| AI-40 | Failure transcript audit & bottleneck taxonomy | `session_analysis.py` exists (basic SQLite query); no structured bottleneck taxonomy | Common | Standardize failure taxonomy in `.workspace-memory/diagnostics/` |
| AI-41 | Fixed 15-30 real-failure regression evaluation set | Missing (`0` eval cases) | Common + Local | Build 15-30 fixed eval cases (common governance + K8s/GitOps/ESO failure scenarios) |
| AI-42 | Prune zero-trigger hooks/rules + codify real mistakes as harness patches | No hook-trigger telemetry to identify dead hooks; Wave 1 manually added unit tests for 5 defects | Common | Track hook trigger counts in diagnostics and codify every recurrence as a test/lint rule |
| AI-43 | Run-level telemetry logging (tokens, tools, hook blocks, retries, drop-offs) | `sessions.sqlite3` stores raw captures (`891 MiB`) without structured token/cost/hook-block/retry columns | Common | Add structured run-level telemetry schema and prune raw capture bloat |
| AI-44 | Single-variable harness benchmarking (fixed model, 1 knob at a time) | Missing | Common | Define single-variable benchmark protocol in Hub eval runner |
| AI-45 | Session persistence/resume + Sandbox-as-a-Tool | Partial receipt state in `.git/request-briefs/`; no Git checkpoint resume state in `.workspace-sessions/` | Common | Add `.workspace-sessions/{session-id}/state.json` checkpoint resume |
| AI-46 | Multi-dimensional budget ceilings (`max_steps`, `max_wall_time_sec`, `max_tokens`, `max_cost_usd`) | Missing in runtime hooks and `request-brief` | Common | Enforce 4 budget ceilings in `request-brief` and hooks with graceful checkpoint exit |
| AI-47 | Unified `Tier 0~3` x `Draft-Commit` gate | Split across `SAFE-R004` approvals and hook denials; no unified `Tier 0~3` state machine | Common + Local | Unify `Tier 0~3` x `Draft-Commit` (`Tier 3` Hold for live k3d/Argo CD/OpenBao/prod/push) |
| AI-48 | Deterministic native-code guardrails | Currently implemented in `62` Python scripts instead of POSIX Shell + K8s CLI | Common + Local | Migrate hot-path hooks and K8s checks to POSIX Shell + K8s CLI; decide slim helper scope with Hub |
| AI-49 | `PostToolUse` auto-format + `Stop` verification loop | `edit_feedback.py` is advisory; `PostToolUse` opt-in format and `Stop` verify loop missing | Common + Local | Implement opt-in `PostToolUse` YAML/Shell format + bounded `Stop` `verify:fast` loop |
| AI-50 | Tool consolidation & explicit "when to use / when not to use" | `18` skills exist; some overlap (`docs-stage-conformance` vs `docs-stage-routing`, `risk-report` vs `k8s-security-audit`); MCP tool rules undocumented | Common + Local | Deduplicate overlapping skills and add explicit when-not-to-use guards |
| AI-51 | Corrective `stderr` error messages (exit code `2`) with actionable fixes | `antigravity_hook.py` and `provider_write_guard.py` return terse reason codes (`HOOK-PATH-ROOT`, `BRIEF-MISSING`) without concrete fix commands | Common | Upgrade all `PreToolUse`/`Stop` denials to exit code `2` with concrete corrective alternatives |
| AI-52 | Structured Session Compaction at ~80% context window | Missing | Common | Define structured compaction format preserving constraints, decisions, open bugs, active brief |
| AI-53 | Deferred MCP Tool Loading | No MCP server config or deferred tool-index policy in `hy-home.k8s` | Common | Include standard deferred MCP loading rule in Hub config (inactive unless MCP servers bound) |
| AI-54 | Output token ceiling wrapper -> `.workspace-tmp/{session-id}/` + subagent 1-2k token summaries | `RTK.md` compresses CLI output via `rtk`, but no `.workspace-tmp/` spill wrapper or subagent summary ceiling rule | Common | Add output ceiling spill wrapper to `.workspace-tmp/{session-id}/` (deleted on exit) + subagent 1-2k summary rule |
| AI-55 | Root `AGENTS.md` ~100-line Table of Contents + fixed prompt-cache prefix | Root `AGENTS.md` is `74` lines (good size, static), but lacks direct `verify:fast`, project structure summary, and conventions | Common + Local | Refactor root `AGENTS.md` to ~100-line static TOC without dynamic timestamps/counters |
| AI-56 | Separate ephemeral plans from permanent instructions (delete on exit) | Active plans live in `docs/03.specs/`; no explicit rule deleting ephemeral scratch plans on exit | Common | Enforce ephemeral plan placement in `.workspace-tmp/` and deletion on exit |
| AI-57 | Aggressive pruning of zero-trigger hooks and no-op behavior rules | Never audited; `4` `.claude/commands/`, `2` thin reviewer roles, and duplicate prose rules persist | Common + Local | Remove dead commands, redundant roles, and no-op prose rules |
| AI-58 | Ultra-fast single native command `verify:fast` | Missing (`qa.py quick` runs Python validation lanes and takes tens of seconds) | Common + Local | Add single POSIX Shell `scripts/verify-fast.sh` (`kustomize`, `kubectl --dry-run=client`, `kube-linter`, `conftest`, `shellcheck`, atomic tasks & `.workspace-tmp` check) |
| AI-59 | Separate fast unit/contract tests from slow integration/E2E with low-noise flags | `run-contract-tests.py` + `unittest` lack quiet/short default flags and fast-vs-slow separation | Common + Local | Split fast K8s/Shell smoke tests from slow k3d cluster/full repo tests with `--quiet`/`--tb=short` |
| AI-60 | Root vs subfolder `AGENTS.md`/`CLAUDE.md`/`GEMINI.md` override hierarchy | `12+` folder `AGENTS.md`/`CLAUDE.md` files exist (including empty `docs/02.architecture/`), without `MODE: EXTENDS` header or `GEMINI.md` | Common + Local | Replace single-stack folder `AGENTS.md` sprawl with path-scoped rules; retain subfolder overrides only at distinct module boundaries (`gitops/`, `infrastructure/`, `policy/`) with un-overridable root safety hooks |
| AI-61 | Extract repetitive procedures into modular skills | Commit/review/handoff live in deprecated `.claude/commands/` (`4` files) instead of cross-provider skills | Common | Migrate `.claude/commands/` procedures into unified `.agents/skills/` and delete `.claude/commands/` |
| AI-62 | `PreToolUse` blocking hook (`rm -rf`, `git push --force`, secrets, protected branches, undeclared Touch Paths, `.workspace/` recreation) | Partially implemented (`provider_write_guard.py`, `antigravity_hook.py`); missing undeclared Touch Path check and legacy `.workspace/` recreation block | Common + Local | Add Touch Path enforcement and `.workspace/` recreation block with exit `2` corrective stderr |
| AI-63 | `Stop` self-healing loop (bounded retries, identical failure hash abort) | Missing (same gap as `AI-11`) | Common | Implement bounded `Stop` hook loop (`max_retries=2`, failure-hash dedupe, `stop_hook_active` guard) |
| AI-64 | Parallel `git worktree` lock-free execution bound to `tasks.md` | Partial (`work_parallel.py`), not bound to `Allowed Touch Paths` or `Depends On` | Common | Bind worktree allocation directly to `tasks.md` `Depends On` and `Allowed Touch Paths` |
| AI-65 | Independent evaluator agent (`independent-evaluator.md`, `Neon` `thinking: high`) blocking anti-tampering | Missing (`code-reviewer` exists but lacks anti-tampering gate for `.skip`, weakened assertions, lint ignores, foreign runtime drift) | Common | Add `independent-evaluator` role/agent in Hub and sync to `hy-home.k8s` |
| AI-66 | OpenTelemetry GenAI loop-level tracing & cost hotspot analysis | Missing (cluster has Alloy/Tempo for K8s apps, not for local AI harness runs) | Common | Add lightweight local OTel GenAI JSONL/OTLP run exporter in Hub |
| AI-67 | Codify every agent mistake into native test/custom lint/eval scenario | Ad-hoc (Wave 1 added unit tests manually, no codified workflow) | Common | Institutionalize mistake-to-test/lint/eval step in `request-brief` section 7 & PR checklist |
| AI-EXT-01 | Request -> Harness continuous codification loop (`skill`/`rule`/`role`/`hook`/`governance`) | Missing | Common | Add Section 7 continuous codification review to every `request-brief` |
| AI-EXT-02 | `Project-Template` multi-axis `workspace-profile.yaml` & `harness-manifest.json` (incl. Plugin/Blender/Video/Media/Automation) | Missing in `hy-home.k8s` (`role_purpose: k8s-gitops`, `language_pack: posix-shell`) | Common + Local | Declare `workspace-profile.yaml` + `harness-manifest.json` for `hy-home.k8s` (`k8s-gitops` / `posix-shell`) |
| AI-EXT-03 | Hub-only `template-governance-hub` issue skill (registered in Hub only, never executed on Spoke packets) | Not applicable to Spoke (`hy-home.k8s` must NOT install Hub-only `template-governance-hub`) | Hub-Only (Prune/Omit in Spoke) | Keep strictly out of `hy-home.k8s` via `workspace-profile.yaml` |
| AI-EXT-04 | 7 Harness Safeguards (Anti-Tampering, Cache Prefix Pinning, Untrusted Input Boundary, Checkpoint Rollback, Loop Escalation, Output Token Ceiling, Manifest Drift Check) | Only partial write-path & branch guards exist; 6 of 7 safeguards missing | Common | Implement all 7 safeguards in Hub common core and deploy native adapters to `hy-home.k8s` |

###### Domain 3: CI/CD (CI-01 to CI-06)

| ID | Requirement | Current State in `hy-home.k8s` | Scope | Gap / Conflict / Prune Target |
| --- | --- | --- | --- | --- |
| CI-01 | AI-Native CI/CD architecture (native K8s/Shell + doc/tasks/harness/model checks + immutable bundle promotion) | `.github/workflows/ci.yml` validates K8s/docs/Python; lacks `tasks.md` atomicity, `harness-manifest.json` drift, foreign-runtime check, 2027.01.01 model ID check, and bundle promotion | Common + Local | Add 0-token harness/model/Zero-Bloat checks to `ci.yml`; keep K8s/GitOps/ESO/Conftest lanes |
| CI-02 | Unified QA, TEST, script interface (`verify:fast`, `test:unit`, `test:contract`, `build`) | Custom Python entrypoints (`qa.py`, `run-validation-lane.py`, `run-contract-tests.py`) | Common + Local | Expose unified `verify:fast`, `test:unit`, `test:contract`, `build` targets via POSIX Shell / `justfile` or `Makefile` |
| CI-03 | Unified Commit governance (Conventional Commits + spec/task traceability) | `.cz.toml` + `commit-msg` hooks enforce Conventional Commits; no spec/task ID trailer check | Common | Add optional/Tier-2+ spec/task reference validation in `commit-msg` hook |
| CI-04 | Tiered Execution & Affected DAG filtering (`docs-only`, `harness-only`, K8s/infra) | `scripts/validation/registry.json` (`3,983` lines) routes by regex; `ci.yml` still runs broad jobs on doc/harness edits | Common + Local | Replace `3,983`-line regex monolith with clean path/DAG routing (`docs-only`, `harness-only`, `k8s-manifest`, `infra-script`) |
| CI-05 | Multi-layer hash caching & duplicate execution prevention | `cache-warm.yml` fixed in Wave 1 (`506261b9a`); lacks Reusable Workflow factoring and local-to-CI cache parity | Common + Local | Align cache keys with Hub Reusable Workflows and prevent duplicate lint/test runs across pre-commit and CI |
| CI-06 | Speed/cost/security optimization (`cancel-in-progress`, sharding, 0-token PR vs Nightly LLM eval, SHA pinning, least-privilege, canary rollback) | Actions are SHA-pinned (`validate-github-actions-security.py` PASS); `concurrency` and Nightly LLM eval lane missing | Common + Local | Add `cancel-in-progress: true`, fail-fast sharding, Nightly LLM eval cron, and Argo CD canary rollback guidance |

###### Domain 4: QA & TEST (QA-01 to QA-04)

| ID | Requirement | Current State in `hy-home.k8s` | Scope | Gap / Conflict / Prune Target |
| --- | --- | --- | --- | --- |
| QA-01 | Research-backed risk-weighted + PR diff test coverage & boundary/property tests | `107` Python unittest files exist with no coverage threshold, no PR diff coverage, and no shell/K8s policy coverage matrix | Common + Local | Define K8s policy/manifest + Shell hook risk-weighted coverage & PR diff check; eliminate bloated non-native test duplication |
| QA-02 | Duplicate QA/TEST prevention (Test Impact Analysis, suite tags, hash cache) | `qa.py quick` maps changed files via static regex; no suite tags (`fast/unit/contract` vs `integration/slow`) or result hash cache | Common | Tag fast vs slow suites and add impact-based execution with cached pass stamps |
| QA-03 | 5-trigger differential execution (local `commit`, local `push`, remote `PR`, `Main`/release, `Nightly Cron`) | Local `commit` (`staged-qa`) and remote `PR` (`ci.yml`) exist; local `push`, `Main`/release gate, and `Nightly Cron` eval/hygiene scan missing | Common + Local | Implement full 5-trigger matrix (light commit -> affected push -> PR 0-token harness + K8s dry-run -> main release smoke -> nightly Golden Eval & doc hygiene) |
| QA-04 | Domain-specific K8s QA, deterministic fixtures, flaky quarantine, low-noise output, temp cleanup | Strong K8s tools (`kustomize`, `kube-linter`, `conftest`, `validate-vault-eso-contracts.py`, `validate-k3d-cluster-config.py`); lacks quiet defaults, flaky quarantine, and auto temp cleanup | Common + Local | Preserve all K8s validators as native `hy-home.k8s` overlay; add quiet summary output and temp failure artifact deletion |

###### Domain 5: Development and SDLC (SDLC-01 to SDLC-05)

| ID | Requirement | Current State in `hy-home.k8s` | Scope | Gap / Conflict / Prune Target |
| --- | --- | --- | --- | --- |
| SDLC-01 | Unified branch & parallel `git worktree` governance | `WS-ADR-0007` (`main`-only) preserved; branch prefix drift partially fixed in Wave 1 (`antigravity/`); `.worktrees/design-package-spec` (`93a561f5e`) unmerged; `.claude/worktrees/` duplicate | Common + Local | Parameterize `main`-only (`github-flow`) overlay; unify worktree lifecycle under `.worktrees/` and retire `.claude/worktrees/` |
| SDLC-02 | External-research-backed SDD + native TDD + code review design | `0001-sdlc.md` defines Stage 01-05 flow but lacks external references and native Shell/K8s TDD patterns | Common + Local | Adopt Hub research-backed SDD + TDD + review standard with K8s manifest/Rego/Shell TDD examples |
| SDLC-03 | Unified document/code/test review & independent evaluation governance | Review roles exist (`code-reviewer`, `gitops-reviewer`, `security-auditor`), but no unified review rubric or independent evaluator anti-tampering gate | Common | Standardize unified review checklist + `independent-evaluator` Tier 2+ gate |
| SDLC-04 | Bottleneck-free adaptive 2-Track SDLC (`Tier 0~3` Fast-track vs SDD + fast `verify:fast`) | Heavy ceremony required even for small fixes (full spec + multi-validator Python stack) | Common | Implement `Tier 0~1` Fast-track vs `Tier 2~3` full SDD + sub-15s native `verify:fast` |
| SDLC-05 | Complete `docs/` SDLC structure & AI Agent guide | `docs/` stages exist, but `docs/02.architecture/` is an obsolete empty stub and `docs/00.workspace/` mixes nested folders | Common + Local | Remove `docs/02.architecture/` upon Wave 2/Hub approval and publish streamlined SDLC navigation |

###### Domain 6: Policy (POL-01 to POL-03 + Temp Folder Deletion)

| ID | Requirement | Current State in `hy-home.k8s` | Scope | Gap / Conflict / Prune Target |
| --- | --- | --- | --- | --- |
| POL-01 | Unified Secret & security governance (commit/hook dual scan, log masking, `.env.example` key sync) | `.gitleaks.toml`, `.secrets.baseline`, `check-secret-handling.sh`, `validate-vault-eso-contracts.py` active; no automated `.env.example` key sync check or capture log masking | Common + Local | Keep ESO/OpenBao K8s checks as overlay; add `.env.example` key-sync validator and capture secret masking |
| POL-02 | Version update cooldown with `High`/`Critical` (`CVSS >= 7.0`/KEV) 0-day immediate bypass | **Wave 1 fixed locally (`506261b9a`)** in `.github/dependency-policy.json`, `dependency_release_age.py`, `check-upstream-versions.py`, `0004-git.md` | Common + Local | Upstream Wave 1 R1 logic to `Project-Template` for multi-ecosystem reuse; keep `upstream-versions.yml` Helm/OCI overlay |
| POL-03 | Unified file naming conventions + mandatory deletion of temp files AND temp folders on exit | Stage 99 naming rules exist (`document-generator.py` A02B fixed in `506261b9a`); no hook enforcing deletion of `.workspace-tmp/` folder itself on exit | Common | Codify native K8s/YAML/Shell + template file naming rules and enforce `.workspace-tmp/` folder deletion in `Stop`/pre-commit hooks |

###### Domain 7: Documentation Architecture (DOC-01 to DOC-18)

| ID | Requirement | Current State in `hy-home.k8s` | Scope | Gap / Conflict / Prune Target |
| --- | --- | --- | --- | --- |
| DOC-01 | `docs/99.templates` unified governance | Governed by `24,854`-line `docs/99.templates/registry.json` monolith (over-engineered, hard to maintain) | Common | Replace monolith with slim Hub template governance contract |
| DOC-02 | `docs/99.templates` standardized common format (zero duplicate-purpose sections) | `3` templates contain duplicate tables; `14` role/template envelopes repeat identical sections | Common | Deduplicate all templates so every section has a single distinct purpose |
| DOC-03 | Unified Document Lifecycle (`draft -> review -> approved -> active -> deprecated -> archived`) | Current lifecycle uses different vocabulary (`draft`, `active`, `superseded`, `retired`) | Common | Align to 6-state canonical lifecycle machine in Hub and migrate existing docs |
| DOC-04 | Unified Document Status transitions & enforcement | `validate-document-lifecycle.py` enforces legacy states; `docs/00.workspace/` and `90.references/` still carry `draft` indefinitely | Common | Enforce canonical 6-state transitions and review stale `draft` statuses |
| DOC-05 | Atomic `tasks.md` 8-field execution engine | Current `tasks.md` template lacks the 8 mandatory fields (`Status`, `Risk Tier`, `Depends On`, `Design Ref`, `Context Inputs`, `Allowed Touch Paths`, `Deterministic Verify Command`, `Done Criteria`) | Common | Upgrade `tasks.md` template + add native linter blocking missing fields and `**/*` wildcards |
| DOC-06 | `docs/00.workspace/` content completeness & refinement | Rich content exists (`01.project`..`06.maintenance`), but duplicates `.agents/` and keeps outdated architecture stubs | Common + Local | Trim duplicated AI rules, keep K8s workspace architecture/decisions/runbooks complete and current |
| DOC-07 | Unified Document Archive policy (`docs/98.archive/`) | Frozen archive policy (`4` fields + secret scan, lint/link exempt) confirmed (`R2`) | Common | Preserve `docs/98.archive/` frozen audit contract and link from Hub lifecycle policy |
| DOC-08 | Unified Language policy (Korean default for humans with technical English terms; English default for AI surfaces) | **CONFLICT**: `registry.json` currently enforces `english-first` on Stage 01/03/90 (`reference/audit` requires pure English!) while `.agents/` has Korean common headings | Common | Flip human docs (`00.workspace/`, `01`, `03`, `05`, `90`) to Korean default and `.agents/` to pure English in Wave 2 |
| DOC-09 | Unified Markdown authoring conventions | `.markdownlint-cli2.yaml` requires Node 26 and holds 8 stale terminal-doc suppressions | Common | Prune stale suppressions and align authoring conventions with Hub (evaluate lightweight native lint alternative) |
| DOC-10 | Unified 8-key YAML Frontmatter (`doc_id`, `title`, `doc_type`, `status`, `version`, `last_updated`, `owners`, `related_docs`) & per-heading required content | **GAP**: Current docs use 7 legacy keys (`title`, `version`, `type`, `status`, `owner`, `updated`, `artifact_id`) without `doc_id`/`doc_type`/`last_updated`/`owners`/`related_docs` | Common | Migrate schema and all existing documents to 8-key Frontmatter in coordinated Wave 2 cutover |
| DOC-11 | Unified ephemeral/one-off file, script, and temp folder governance | Partially stated in `work-lifecycle.md`; `.workspace/` and `.workspace-test/` still persist | Common | Enforce zero-residual `.workspace-tmp/` deletion policy in governance and hooks |
| DOC-12 | Template-based file naming rules & generator enforcement | `document-generator.py` fixed for A02B in `506261b9a`; slug rules still vary across stages | Common | Standardize file naming table across all templates and generator |
| DOC-13 | Template document reference & link rules (and updating all existing documents) | `relation_kinds` vocabulary conflicts across contracts; `reference-contract.json` carries unused `mdx` and `vault-wikilink` parsers | Common | Unify `relation_kinds`, prune `mdx`/`vault-wikilink` parsers, update all existing links |
| DOC-14 | Mandatory content rules for `docs/00.workspace/` subfolders (`01.descriptions`, `02.decisions`, `03.diagrams`) | Currently nested one level deeper under `docs/00.workspace/02.architecture/{01.descriptions,02.decisions,03.diagrams}` | Common | Align folder layout (`00.workspace/{01.descriptions,02.decisions,03.diagrams}` vs `00.workspace/02.architecture/*`) with Hub standard |
| DOC-15 | Standardized common format across all SDLC templates | `docs/99.templates/02.templates/` mixes Korean/English envelopes and inconsistent section layouts | Common | Adopt Hub research-backed common SDLC template format |
| DOC-16 | Whole `docs/` tree structural audit (missing/weak/duplicate/conflicting/unnecessary folders) | `docs/02.architecture/` is an empty obsolete stage; `docs/00.workspace/02.architecture/` duplicates naming | Common + Local | Abolish `docs/02.architecture/`, rationalize `docs/00.workspace/` subfolders |
| DOC-17 | Confirmed abolition of `docs/02.architecture/` and migration to `docs/03.specs/<pkg>/design.md` | `docs/02.architecture/` holds `5` empty README/gateway files; `WS-ADR-0020` in unmerged `.worktrees/design-package-spec` (`93a561f5e`) already drafts this decision | Common + Local | Coordinate with operator on `93a561f5e`, remove `docs/02.architecture/`, standardize `spec.md`/`design.md`/`plan.md`/`tasks.md` inline `description` & `decision` rules |
| DOC-18 | Unified diagram asset paths & standardized diagram section placement | `docs/00.workspace/02.architecture/03.diagrams/` exists; no standardized per-spec diagram path or mandatory diagram section rule | Common | Unify global diagram path (`00.workspace/03.diagrams/`) and local spec diagram section placement |

###### Domain 8: Constraints Compliance Audit (CON-01 to CON-14 / Original 18 Constraints)

| ID | Constraint Summary | Current Status in `hy-home.k8s` | Action Required |
| --- | --- | --- | --- |
| CON-01 | 100% native language implementation across code, hooks, `verify:fast`, linters, skill `scripts/`, tests, CI | **FAIL**: `62` Python scripts + `107` Python tests + Node 26 markdownlint on a YAML/Helm/Rego/POSIX-Shell k3s repo | Migrate hot-path hooks, `verify:fast`, and skill `scripts/` to POSIX Shell + K8s CLI; coordinate with Hub on slimming/retiring Python & Node dependencies |
| CON-02 | Maximize skill `scripts/`/`references/`/`assets/`/`examples/`; `template-feedback` uses skill-internal folders ONLY | **PARTIAL**: `template-feedback` uses internal folders only, but script is Python; other 17 skills underuse internal folders | Convert `template-feedback` script to POSIX Shell; equip `doc-hygiene-auditor` and K8s skills with native internal scripts/references |
| CON-03 | Clear split between common standard vs repo-specific, and vendor-neutral vs provider-specific | **PARTIAL**: Flat `.agents/skills/` and `.agents/roles/` mix common and K8s-specific items | Isolate K8s-specific overlays in `.agents/local/`; cleanly separate `.agents/` core from `.claude/`/`.codex/`/`.agent/` |
| CON-04 | Complete Zero-Bloat removal of unnecessary governance/rules/roles/skills/foreign scripts | **FAIL**: Significant bloat identified (`15` concrete prune targets listed below) | Execute full Zero-Bloat prune after Hub directive |
| CON-05 | All existing files and documents updated to match revised formats | **PENDING**: Wave 1 fixed 6 drift items; 8-key Frontmatter, D2-A language, and `02.architecture` removal await Wave 2 | Batch-migrate existing docs in Stage 3 after Hub standard freezes |
| CON-06 | Korean default for human docs (technical English allowed); English default for AI docs | **FAIL**: Current validator forces `english-first` on Stage 01/03/90 and Korean envelope on `.agents/` | Flip rules and migrate documents in Wave 2 |
| CON-07 | Zero duplicate-purpose sections in templates (English section headings allowed) | **FAIL**: `3` templates have duplicate tables; `14` roles repeat common envelope | Deduplicate all templates in Hub sync |
| CON-08 | Delete ephemeral/one-off files AND temporary folders (`.workspace-tmp/`) on exit | **PARTIAL**: Legacy `.workspace/` and `.workspace-test/` remain; no automated folder-deletion gate | Delete `.workspace-tmp/` after `herdr` send; add exit-hook check and retire `.workspace/`/`.workspace-test/` |
| CON-09 | Seamless end-to-end AI Agent usability of workspace governance | **PARTIAL**: Blocked by heavy Python ceremony, conflicting language/brief rules, and missing `verify:fast` | Streamline into ~100-line `AGENTS.md`, `verify:fast`, and atomic 8-field `tasks.md` |
| CON-10 | External research required before designing common/template standards | **PENDING (HUB)**: Spoke audit documents repository facts; `Project-Template` Hub leads external research for common/template design | Provide Spoke findings to Hub; apply research-backed Hub designs + K8s external references in Stage 3 |
| CON-11 | Unlimited per-request clarification Q&A before acting on ambiguity | **FAIL**: Blocked by `scripts/request_brief.py:235` session question cap | Remove cap in Wave 2 `request-brief` overhaul |
| CON-12 | Duplicate-free, trigger-optimized CI/CD & QA + 2027.01.01 model lineup only | **FAIL**: Missing 5-trigger QA matrix, `Haiku 5.5`, `GPT-6 Luna`, `gemini-4-carbon`, `gemini-4-hydrogen` | Adopt 5-trigger QA/CI matrix and 2027.01.01 4-tier `harness-routing.json` |
| CON-13 | `template-governance-hub` skill registered in `Project-Template` only (never run during Spoke packet triage) | **PASS (N/A for Spoke)**: Absent from `hy-home.k8s` | Keep excluded from `hy-home.k8s` profile |
| CON-14 | Zero omissions, zero conflicts, zero abbreviations | **PASS (for Audit `m0002`)**: All 124 items audited 1:1 with concrete file evidence | Maintain 1:1 verification checklist through Stage 3 completion |

##### Conflicts and Gaps

| Finding ID | Requirement | Evidence | Classification | Action | Owner | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| AUD-0001-M2-F01 | Native-language harness implementation (`CON-01`, `AI-48`, `AI-58`) | Declarative YAML/Helm/Rego/POSIX-Shell k3s repo currently depends on `62` Python 3.14 scripts, `107` Python tests, external venv, and Node 26 (`markdownlint-cli2`) | conflict | Introduce POSIX Shell + K8s CLI `verify:fast` and hooks; get Hub ruling on slimming/porting or retiring Python and Node tooling | platform | `verify:fast` and active hooks run natively in POSIX Shell + K8s CLI without foreign runtime bloat |
| AUD-0001-M2-F02 | Zero-Bloat pruning (`AI-37`, `AI-57`, `CON-04`) | Observed bloat: empty `docs/02.architecture/` (`5` stubs), `20` roles x `4` projections (`68+` files), `.claude/commands/` (`4`), empty `.claude/worktrees/`, `383` `.git/request-briefs/`, `891 MiB` `sessions.sqlite3`, `24,854`-line `docs/99.templates/registry.json`, `3,983`-line `scripts/validation/registry.json`, unused `mdx`/`vault-wikilink`/`openapi` schemas, `wiki-curator` role, `network-reviewer`/`observability-reviewer` thin roles, `.pytest_cache/`, undocumented `.workspace-test/`, legacy `.workspace/` | gap | Submit complete 15-item Zero-Bloat prune list to Hub and execute pruned profile after Hub directive | platform | All non-K8s and unused governance/role/skill/schema/temp artifacts removed and checked in CI |
| AUD-0001-M2-F03 | 2027.01.01 model lineup & 4-tier routing (`Sec 0.3`, `AI-20`, `AI-29-31`, `AI-36`) | `.claude/bindings.json` uses unversioned `fable`/`opus`/`sonnet` (no `Haiku 5.5`), `.codex/bindings.json` lacks `gpt-6-luna`, `.agents/providers/antigravity/bindings.json` lacks live-verified `gemini-4-carbon` and `gemini-4-hydrogen`; no `harness-routing.json` or `GEMINI.md` | conflict | Deploy 4-tier `.agents/config/harness-routing.json`, update all 3 provider bindings, add `GEMINI.md` and `.agent/{rules,workflows,skills}/` | platform | All 3 providers bind verified 2027.01.01 4-tier lineup; CI rejects legacy model strings |
| AUD-0001-M2-F04 | Unlimited per-request Q&A & 3-folder workspace layout (`WC-03`, `AI-01-03`, `AI-35`, `CON-11`) | `scripts/request_brief.py:235` caps question budget per session; `.workspace-sessions/` absent; sessions & `383` receipts mixed into `.workspace-memory/sessions.sqlite3` and `.git/request-briefs/` | conflict | Re-architect into `.workspace-tmp/` (deleted on exit), `.workspace-memory/` (9 targets), and `.workspace-sessions/` (unlimited per-request `RB-YYYYMMDD-SEQ`, RBAC, locks, compaction) | platform | Per-request Q&A has no session cap; `.workspace-tmp/` deleted automatically on exit |
| AUD-0001-M2-F05 | Missing required skills & independent evaluator (`AI-33`, `AI-34`, `AI-65`) | `doc-hygiene-auditor` and `independent-evaluator` absent; `template-feedback` is `draft`, `owner: Ops Manager`, and Python-based | gap | Install Hub `doc-hygiene-auditor` and `independent-evaluator`; convert `template-feedback` to active POSIX Shell adapter | platform | Both skills and independent evaluator pass contract and anti-tampering checks |
| AUD-0001-M2-F06 | Missing runtime safety, `Stop` self-healing, atomic `tasks.md`, budgets, OTel & eval flywheel (`AI-10-15`, `AI-19`, `AI-40-47`, `AI-51-54`, `AI-62-67`) | No bounded `Stop` loop, no 8-field `tasks.md` linter, no Touch Path check, no exit-2 corrective stderr, no 4-dimension budgets, no OTel GenAI tracing, `0` eval cycles | gap | Implement unified `Tier 0~3` x `Draft-Commit`, bounded `Stop` loop, 8-field `tasks.md` linter, corrective stderr, budgets, OTel run logger, and 15-30 fixed eval set from Hub standard | platform | All 7 harness safeguards and 15-30 fixed evals pass in local and CI runs |
| AUD-0001-M2-F07 | Documentation schema, language polarity, and `02.architecture` abolition (`DOC-01-18`, `CON-06-07`) | `registry.json` forces `english-first` on Stage 01/03/90 and Korean envelope on `.agents/`; docs use 7 legacy Frontmatter keys instead of 8; `docs/02.architecture/` remains with 5 stubs; unmerged `WS-ADR-0020` sits in `.worktrees/design-package-spec` (`93a561f5e`) | conflict | Coordinate with Hub and operator (`SAFE-R004` on `93a561f5e`), abolish `docs/02.architecture/`, flip language rules, migrate to 8-key Frontmatter and 6-state lifecycle | platform | Human docs default Korean, `.agents/` pure English, 8-key Frontmatter and `03.specs/*/design.md` enforced |
| AUD-0001-M2-F08 | 5-trigger QA/CI & `verify:fast` optimization (`CI-01-06`, `QA-01-04`, `SDLC-04`) | Missing local `push`, `Main`/release, and `Nightly Cron` tiers; `3,983`-line regex validation registry causes heavy CI overhead | gap | Replace regex monolith with affected-DAG routing and deploy full 5-trigger QA/CI matrix with 0-token PR harness gate + Nightly LLM eval | platform | Zero duplicate runs across triggers; PR harness gate uses `0` LLM tokens |

| Finding ID | Finding or gap | Fact or hypothesis | Severity |
| --- | --- | --- | --- |
| AUD-0001-M2-F01 | Declarative YAML/Helm/Rego/POSIX-Shell k3s repo runs `62` Python scripts, `107` Python tests, and Node 26 for markdownlint | observed fact | high |
| AUD-0001-M2-F02 | `15` concrete Zero-Bloat targets (empty `docs/02.architecture/`, `68+` role projections, `24,854`-line template registry, `3,983`-line validation registry, `891 MiB` SQLite, `383` stale receipts, unused schemas/roles/commands) bloat repo maintenance | observed fact | high |
| AUD-0001-M2-F03 | Provider bindings omit `Haiku 5.5`, `GPT-6 Luna`, `gemini-4-carbon`, and `gemini-4-hydrogen` and lack `harness-routing.json` and `GEMINI.md` | observed fact | high |
| AUD-0001-M2-F04 | `scripts/request_brief.py:235` caps per-session question budget and mixes session artifacts into `.workspace-memory/` and `.git/request-briefs/` | observed fact | high |
| AUD-0001-M2-F05 | `doc-hygiene-auditor` and `independent-evaluator` are absent; `template-feedback` is `draft`/`Ops Manager`/Python | observed fact | high |
| AUD-0001-M2-F06 | Bounded `Stop` self-healing loop, 8-field `tasks.md` linter, Touch Path guard, corrective exit-2 stderr, 4-dimension budgets, OTel tracing, and 15-30 fixed evals are missing | observed fact | high |
| AUD-0001-M2-F07 | Language polarity is inverted (Stage 01/03/90 forced English, `.agents/` has Korean headings), Frontmatter uses 7 legacy keys, and `docs/02.architecture/` remains unremoved | observed fact | high |
| AUD-0001-M2-F08 | QA/CI lacks 5-trigger differential execution (`push`, `Main`/release, `Nightly Cron`), `verify:fast`, and affected-DAG routing | observed fact | medium |

#### Actions

##### Owners

| Remediation | Owner | Due or decision date |
| --- | --- | --- |
| Deliver standardized `herdr` `audit-report` packet (`AUD-0001-m0002`) to `Project-Template` (`project-template` on `192.168.0.13`) and delete `.workspace-tmp/` completely | platform | `2027-01-01` (immediate Stage 2 handoff) |
| Synthesize `hy-home.k8s` audit with all 9 sibling Spoke audits in `Project-Template` and return `repo-specific-directive` + `common-standard-directive` (including ruling on Python/Node slimming vs POSIX Shell + K8s CLI migration) | Project-Template Hub | pending Hub cross-repo synthesis |
| Resolve operator disposition for unmerged `.worktrees/design-package-spec` (`93a561f5e`, `WS-ADR-0020`), `antigravity/wave1-k8s-fixes` push/PR, and `383` stale `.git/request-briefs/` (`SAFE-R004`) | operator | deferred pending explicit operator approval |
| Execute Stage 3 native implementation (`workspace-profile.yaml`, `harness-manifest.json`, `harness-routing.json`, POSIX Shell `verify:fast` + hooks, Zero-Bloat pruning, `doc-hygiene-auditor`, `template-feedback` Shell port, `independent-evaluator`, D2-A/8-key doc migration, `docs/02.architecture/` removal) | platform | upon receipt of Hub Stage 2 directives |

##### Acceptance Conditions

Stage 1 (`AUD-0001-m0002`) is complete when this audit member and updated `AUD-0001` Pack Index pass `markdownlint-cli2`, `scripts/qa.py quick`, and active Git commit hooks on `antigravity/wave1-k8s-fixes`. Stage 2 is complete when `herdr agent prompt project-template` delivers the 5-section `audit-report` packet, `herdr agent read project-template` confirms receipt, and `.workspace-tmp/` is completely removed with a clean `git status -sb`. Stage 3 acceptance requires `verify:fast`, `doc-hygiene-auditor`, and `independent-evaluator` `PASS` after Hub directives arrive.

###### Review and Freshness

Supersede or extend this member with `m0003-...` upon Stage 3 implementation completion and independent evaluation sign-off. All canonical policies remain owned by their Stage 00, Stage 99, `.agents/`, and `scripts/` authorities.

## 적용과 확인

### 적용 방법

Use this audit member as the zero-omission Spoke evidence source for `Project-Template` Hub classification (`common-standard-directive` vs `repo-specific-directive`) and as the 124-item acceptance checklist for `hy-home.k8s` Stage 3 native implementation and Zero-Bloat pruning.

### 확인 기준

Verify format, English-first audit profile compliance, links, and pack index consistency with `pre-commit run markdownlint-cli2`, `scripts/validate-document-contract-registry.py --root . --mode strict`, `scripts/validate-markdown-profiles.py --root . --mode strict`, `scripts/validate-links-and-owners.py --root .`, and `scripts/qa.py quick`.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| cites | [AUD-0001 Pack README](./README.md) |
| cites | [AUD-0001-m0001 66-Item Audit and Wave 1 Remediation](./m0001-workspace-audit-and-wave1-remediation.md) |
| cites | [02.audits Collection README](../README.md) |
| cites | [WS-AD-0001 Workspace Agent Governance Platform](../../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md) |
| cites | [WS-AD-0003 Agent Governance Provider and Runtime Architecture](../../../00.workspace/02.architecture/01.descriptions/0003-agent-governance-provider-and-runtime-architecture.md) |
| cites | [WS-PRC-0001 SDLC Policy](../../../00.workspace/03.process/0001-sdlc.md) |
| cites | [WS-PRC-0004 Git Policy](../../../00.workspace/03.process/0004-git.md) |
| cites | [WS-QUA-0001 Quality Policy](../../../00.workspace/04.quality/0001-quality.md) |
| cites | [WS-QUA-0002 Approval and Safety Policy](../../../00.workspace/04.quality/0002-approval-and-safety.md) |
| cites | [Antigravity Provider Notes](../../../../.agents/providers/antigravity/provider.md) |

- [Reference Maintenance Runbook](../../../00.workspace/06.maintenance/0001-reference-maintenance-runbook.md)
- [Agent Governance Hub](../../../../.agents/README.md)

### 외부 근거

No external web document was adopted directly during this Spoke repository audit. All findings derive from tracked files in `hy-home.k8s` (`6bf72fbeb`), Wave 1 verification records (`AUD-0001-m0001`), and live local CLI probes (`agy models`, `herdr status`, `herdr agent list`) on `192.168.0.13`.
