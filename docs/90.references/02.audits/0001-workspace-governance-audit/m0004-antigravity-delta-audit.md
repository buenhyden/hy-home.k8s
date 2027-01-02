---
title: "Antigravity Master Edition Delta Audit and 22-Point Deep Harness Assessment"
version: "0.1.0"
type: "reference/audit"
status: "draft"
owner: "platform"
updated: "2027-01-03"
artifact_id: "AUD-0001-m0004"
---

# Reference: Antigravity Master Edition Delta Audit and 22-Point Deep Harness Assessment

## 문서 개요

### 목적과 독자

This Stage 90 audit member records the four-step Delta audit of `hy-home.k8s` performed on `2027-01-03` against the Antigravity Master Edition specification and its completeness cross-check reference, measured directly against the post-PR-#710 baseline (`main` @ `27db0a4dd`). It identifies newly introduced requirements, omissions, abbreviations, and implementation gaps across Sections 1 to 6 and the 22 deep architecture, security, and consistency items (`#1` to `#22`), separating common standards owned by `Project-Template` (Hub) from repository-specific native implementations owned by `hy-home.k8s` (Spoke). Maintainers, `Project-Template` Hub integrators, reviewers, and AI agents consume this record as dated evidence.

### 책임과 적용 범위

This member owns only the observed repository state at `main` (`27db0a4dd`), executed local probes (`verify-fast.sh`, `docs-upkeep.sh`, `codification-review.sh`, `bwrap 0.11.1`, `herdr`), the Delta classification table, and the Hub/Spoke boundary record sent via `herdr`. It never defines active policy, grants approval authority, mutates live clusters, or supersedes canonical owners under `docs/00.workspace/`, `docs/01.requirements/`, `docs/05.operations/`, and `.agents/`.

## 내용 계약

### 입력과 전제

- Repository baseline: `hy-home.k8s` (`SPOKE mode`, Linux host `192.168.0.13`), `main` @ `27db0a4dd` (post-PR `#710`, clean working tree).
- Implementation worktree: `.worktrees/delta-20270103` on branch `antigravity/delta-20270103`.
- Unmerged local worktree observed and preserved untouched: `.worktrees/design-package-spec` (`claude/design-place-decision` @ `93a561f5e`).
- External specification inputs: read read-only from external staging paths outside the repository and never copied into Git.
- Host sandbox capability verified live on `2027-01-03`: `/usr/bin/bwrap` (`bubblewrap 0.11.1`) passes both `--ro-bind / /` filesystem isolation and `--unshare-net` network namespace isolation without privilege escalation.
- Inter-session transport verified live on `2027-01-03`: `herdr` CLI connected to `Project-Template` Hub (`pane_id: wT:p1`); Spoke Delta packet delivered directly via `herdr agent prompt wT:p1`, and Hub directive `PT-HUB-20270123-K8S` (`SPEC-0063` Rulings `R1` to `R4`) received and reconciled on `2027-01-03`.

### 본문과 규칙

#### Scope

##### Subject

This Delta assessment evaluates `hy-home.k8s` against all requirements newly introduced or tightened since `AUD-0001-m0003` and PR `#710`: (1) four-layer AI Agent Sandbox architecture and executable `sandbox:check` self-tests (`Section 2.5`), (2) three runtime zones (`.workspace-tmp`, `.workspace-memory`, `.workspace-sessions`) with `git-common-dir` top-level canonical binding and crash recovery (`Sections 2.1-2.3`, `#13`, `#20`), (3) `.worktrees/<id>` cold-start bootstrap, watcher exclusions, and serialized Guarded Autonomous Merge with `origin/main` freshness and trailers (`Section 1.2`, `#11`, `#16`, `#18`), (4) tracked root folder `README.md` drift and untracked root directory whitelist enforcement (`Section 1.3`, `#5`, `#20`), (5) harness routing `2027.01.23` fields (`max_parallel_agents`, oscillation breaker, `fail-closed`/`fail-safe` hook policy), anti-tamper reward-hacking guard, and `.workspace-tmp` Stop cleanup (`Sections 3.1-3.3`, `#10`, `#17`, `#22`), (6) `.agents/local/` K8s contract overlay, `template-manifest.json` 3-way sync anchor, and `.agents/skills` to `.claude/skills` bridge verification (`Section 3.6`, `#4`, `#14`, `#19`), and (7) Hub-versus-Spoke separation of common standards versus `hy-home.k8s` native POSIX Shell and K8s CLI implementations.

###### Reference Type

This document is a dated Spoke repository Delta audit (`reference/audit`, `AUD-0001-m0004`) extending `AUD-0001-m0001`, `AUD-0001-m0002`, and `AUD-0001-m0003` to track post-PR-#710 Delta remediation in `hy-home.k8s`.

###### Authority Boundary

This record establishes only static repository inspection at `27db0a4dd`, local CLI probe outputs, and the `herdr` packet exchange with `Project-Template`. It does not prove hosted GitHub Actions results, live k3d or Argo CD or OpenBao state, raw secret contents, or remote branch protection settings; those remain `NOT_RUN`.

##### Read Coverage

Coverage includes the repository root, `.agents/`, `.claude/`, `.codex/`, `.github/`, `docs/00.workspace/`, `docs/90.references/`, `docs/99.templates/`, `scripts/`, `tests/`, `.gitignore`, `.gitattributes`, local runtime folders, and all eight tracked root directories (`docs`, `examples`, `gitops`, `infrastructure`, `policy`, `scripts`, `secrets`, `tests`). Raw secret files (`.env`, `secrets/`) were never read.

###### Criteria and Inspected Surface

| Criterion | In-scope surface |
| --- | --- |
| Delta Step 1: Newly added requirements (`Section 2.5` sandbox, `Sections 2.1-2.3` runtime zones, `#1` to `#22`) | `docs/00.workspace/05.environment/`, `.agents/config/`, `scripts/`, `.claude/settings.json`, `.codex/config.toml`, host `bwrap` probe |
| Delta Step 2: Zero-omission and zero-conflict audit check against prior `m0001` to `m0003` | `AUD-0001-m0001`, `AUD-0001-m0002`, `AUD-0001-m0003`, `docs/00.workspace/03.process/0004-git.md`, `docs/00.workspace/04.quality/0002-approval-and-safety.md` |
| Delta Step 3: Executable native implementation completeness (POSIX Shell + K8s CLI, zero stubs) | `scripts/verify-fast.sh`, `scripts/guarded-merge.sh`, `.agents/skills/docs-upkeep/scripts/docs-upkeep.sh`, `.agents/skills/request-codification-review/scripts/codification-review.sh`, `scripts/validate-agent-governance.py` |
| Delta Step 4: Common Hub (`Project-Template`) vs Local Spoke (`hy-home.k8s`) separation | `.agents/config/workspace-profile.yaml`, `.agents/config/harness-routing.json`, `.agents/local/`, `.agents/skills/`, `herdr` Hub exchange |

###### Sources

- Repository snapshot `main` @ `27db0a4dd` (post-PR `#710`, observed `2027-01-03`).
- Local baseline probes on `2027-01-03`: `bash scripts/verify-fast.sh` (`7/7` PASS, `3s`), `bash .agents/skills/docs-upkeep/scripts/docs-upkeep.sh` (`101` docs checked, `2` oversized warnings, `0` missing updated, `0` legacy), `bash .agents/skills/request-codification-review/scripts/codification-review.sh` (`PASS`), `bwrap --version` (`bubblewrap 0.11.1`, `--ro-bind` and `--unshare-net` PASS).
- Live Hub-and-Spoke `herdr` observation on `2027-01-03`: `Project-Template` (`wT:p1`) executing `AUD-0001-m0005` + `SPEC-0063` in `.worktrees/hub-20270123-delta`.

#### Findings

PR `#710` closed the five Phase 2B invariants from `AUD-0001-m0003` (3-dir/2-file exit-2 guard, Guarded Autonomous Merge script, `2027.01.01` routing/profile/allowlist, High/Critical 0-day dependency bypass, and POSIX `docs-upkeep` + `request-codification-review` skills). Against the expanded Antigravity Master Edition specification and `#1` to `#22`, eight concrete Delta gaps remain: (1) no executable 4-layer AI Agent Sandbox runner (`bwrap`), `sandbox:check` self-test, or consolidated Stage 00 runtime-and-sandbox specification (`WS-ENV-0005`); (2) no native POSIX runtime helper enforcing `git-common-dir` canonical resolution (`#13`), `.workspace-tmp/{sid}` full directory cleanup, `.workspace-sessions/{sid}` state/locks, or dead-PID/orphan-tmp crash recovery (`#20`); (3) no `.worktrees/<id>` cold-start bootstrap (`#11`) and `scripts/guarded-merge.sh` lacks `merge-queue.lock` serialization, `origin/main` freshness checks, and traceability trailer verification (`#16`); (4) `scripts/verify-fast.sh` and `docs-upkeep.sh` do not yet enforce tracked root `README.md` presence (`#5`), untracked root directory whitelist (`#20`), or `.agents/skills` to `.claude/skills` mirror integrity (`#14`); (5) `.agents/config/harness-routing.json` and `workspace-profile.yaml` lack `2027.01.23` sandbox, runtime-zone, `max_parallel_agents`, oscillation-breaker, and `hook_policy` fields, and no deterministic anti-tamper reward-hacking checker or bounded Stop cleanup script exists (`#17`, `#22`); (6) `.agents/local/` (referenced in `workspace-profile.yaml`) and `.agents/config/template-manifest.json` (`#19`) are absent; (7) root `AGENTS.md` lacks direct `verify:fast` and root-folder routing pointers (`Section 1.1`, `#5`); and (8) cross-repo common schema migrations (`template-manifest.json` SHA-256 baseline, 8-field `tasks.md`, 8-key Frontmatter cutover, `independent-evaluator` common role, Tier C bindings) require coordinated Hub release from `Project-Template` `SPEC-0063`.

##### Evidence

| Observation | Source and input | Result |
| --- | --- | --- |
| Prior PR `#710` fast verification baseline | `bash scripts/verify-fast.sh` on `27db0a4dd` (`2027-01-03`) | PASS (`7/7` gates, `3s`; `kubectl-dry-run-client` `SKIP` without live API server) |
| Documentation hygiene baseline | `bash .agents/skills/docs-upkeep/scripts/docs-upkeep.sh` (`2027-01-03`) | PASS (`checked=101`, `oversized=2`, `missing_updated=0`, `legacy=0`) |
| Weekly codification review baseline | `bash .agents/skills/request-codification-review/scripts/codification-review.sh` (`2027-01-03`) | PASS (`cadence=weekly`, `min_recurrence=2`, `stale_rule_prune_days=30`) |
| Tracked permanent root directories README coverage | `git ls-files` + `README.md` check across 8 tracked roots (`docs/`, `examples/`, `gitops/`, `infrastructure/`, `policy/`, `scripts/`, `tests/`, and the `secrets/` directory) | 8/8 tracked permanent roots have `common/readme` `README.md`; `graphify-out/` has 0 tracked files |
| Host Linux Bubblewrap sandbox capability | `bwrap --version`, `--ro-bind / /`, `--unshare-net` on `192.168.0.13` (`2027-01-03`) | `bubblewrap 0.11.1`, `BWRAP_FS_OK=yes`, `BWRAP_NET_OK=yes` |
| Executable sandbox runner, runtime-zones helper, anti-tamper guard, worktree bootstrap | `ls scripts/` on `27db0a4dd` | Absent (`sandbox-run.sh`, `sandbox-check.sh`, `workspace-runtime.sh`, `worktree-bootstrap.sh`, `check-anti-tamper.sh`, `stop-verify-cleanup.sh` missing) |
| Local overlay and 3-way template manifest | `ls .agents/local .agents/config/template-manifest.json` on `27db0a4dd` | Both absent |
| Guarded merge serialization and freshness | `scripts/guarded-merge.sh` on `27db0a4dd` | Checks 4 conditions; lacks `merge-queue.lock`, `origin/main` freshness check, and trailer verification |
| Local runtime directories state | `ls -la .workspace*` on `27db0a4dd` | `.workspace-memory/` exists (`sessions.sqlite3` ~962 MiB); `.workspace-sessions/` and `.workspace-tmp/` absent |
| Unmerged local worktree | `git worktree list` on `27db0a4dd` | `.worktrees/design-package-spec` (`claude/design-place-decision` @ `93a561f5e`) preserved untouched |

##### Conflicts and Gaps

| Finding ID | Requirement | Evidence | Classification | Action | Owner | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| AUD-0001-M4-F01 | Four-layer AI Agent Sandbox and executable `sandbox:check` (`Section 2.5`) | No `WS-ENV-0005`, no `scripts/sandbox-run.sh`, no `scripts/sandbox-check.sh` | gap | Author `WS-ENV-0005`, build POSIX `bwrap` `sandbox-run.sh` and `sandbox-check.sh`, wire into `verify-fast.sh` | platform | `bash scripts/sandbox-check.sh` passes positive and negative boundary tests and `verify-fast.sh` executes it |
| AUD-0001-M4-F02 | Three runtime zones with `git-common-dir` binding and crash recovery (`Sections 2.1-2.3`, `#13`, `#20`) | No `scripts/workspace-runtime.sh`; `.workspace-sessions/` lifecycle unmanaged | gap | Implement native POSIX `scripts/workspace-runtime.sh` with `git-common-dir` resolution, `.workspace-tmp/{sid}` full removal, PID+TTL locks, and crash recovery | platform | Self-tests verify worktree canonical root binding, full `.workspace-tmp` removal, and dead-PID lock recovery |
| AUD-0001-M4-F03 | `.worktrees/<id>` bootstrap and hardened Guarded Autonomous Merge (`Section 1.2`, `#11`, `#16`) | No `scripts/worktree-bootstrap.sh`; `guarded-merge.sh` lacks lock, `origin/main` freshness, and trailers | gap | Add `scripts/worktree-bootstrap.sh` and harden `scripts/guarded-merge.sh` with `merge-queue.lock`, base freshness, and optional trailer validation | platform | `shellcheck` and unit tests pass for both scripts |
| AUD-0001-M4-F04 | Root `README.md` drift, untracked root whitelist, and skill bridge checks (`Section 1.3`, `#5`, `#14`, `#20`) | `verify-fast.sh` and `docs-upkeep.sh` do not enforce these three invariants | gap | Extend `scripts/verify-fast.sh` and `.agents/skills/docs-upkeep/scripts/docs-upkeep.sh` (mirrored to `.claude/skills/`) with deterministic checks | platform | `verify-fast.sh` and `docs-upkeep.sh` pass on clean tree and fail closed on drift |
| AUD-0001-M4-F05 | `2027.01.23` harness config, anti-tamper guard, and bounded Stop cleanup (`Sections 3.1-3.3`, `#17`, `#22`) | Missing `sandbox`/`runtime_zones` in `workspace-profile.yaml`, missing `hook_policy`/`oscillation_breaker` in `harness-routing.json`, no anti-tamper or Stop cleanup script | gap | Update `.agents/config/{workspace-profile.yaml,harness-routing.json}`, add `scripts/check-anti-tamper.sh` and `scripts/stop-verify-cleanup.sh` | platform | `validate-agent-governance.py`, `shellcheck`, and negative/positive unit tests pass |
| AUD-0001-M4-F06 | `.agents/local/` K8s contracts overlay and `.agents/config/template-manifest.json` (`#4`, `#19`) | Both paths absent while `workspace-profile.yaml` references `.agents/local/` | gap | Add `.agents/local/contracts.json` (K8s/ESO/manifest public contracts) and `.agents/config/template-manifest.json`, updating `validate-agent-governance.py` | platform | `validate-agent-governance.py` and `test_agent_governance.py` pass |
| AUD-0001-M4-F07 | Root `AGENTS.md` fast-verify and root-directory routing pointers (`Section 1.1`, `#5`) | `AGENTS.md` (72 lines) omits `bash scripts/verify-fast.sh` and root folder routing links | gap | Add concise `verify:fast` command and root directory README pointers to `AGENTS.md` while keeping it under 100 lines | platform | `AGENTS.md` stays <=100 lines and passes `validate-agent-governance.py` |
| AUD-0001-M4-F08 | Hub-owned common schemas (8-field `tasks.md`, 8-key Frontmatter, `template-feedback` common adapter, `independent-evaluator` common role, Tier C bindings) | Owned by `Project-Template` `SPEC-0063` to prevent cross-repo divergence | unverified | Keep tracked in Spoke Delta packet to `Project-Template` (`wT:p1`) and adopt upon Hub release | platform | Hub directive received and reconciled without breaking Stage 99 v22.2.0 validators |

| Finding ID | Finding or gap | Fact or hypothesis | Severity |
| --- | --- | --- | --- |
| AUD-0001-M4-F01 | No executable 4-layer sandbox runner, self-test, or Stage 00 sandbox spec | observed fact | critical |
| AUD-0001-M4-F02 | No POSIX runtime helper for 3 runtime zones, canonical root binding, or crash recovery | observed fact | high |
| AUD-0001-M4-F03 | Worktree bootstrap absent and guarded merge lacks serialization lock and freshness gate | observed fact | high |
| AUD-0001-M4-F04 | Root README drift, untracked root whitelist, and skill mirror integrity not gated | observed fact | high |
| AUD-0001-M4-F05 | Missing `2027.01.23` harness fields, anti-tamper guard, and bounded Stop cleanup | observed fact | high |
| AUD-0001-M4-F06 | `.agents/local/` and `template-manifest.json` absent | observed fact | medium |
| AUD-0001-M4-F07 | Root `AGENTS.md` omits `verify:fast` command and root README pointers | observed fact | medium |
| AUD-0001-M4-F08 | Common Hub schema cutover pending `Project-Template` `SPEC-0063` sync | observed fact | medium |

#### Actions

##### Owners

| Remediation | Owner | Due or decision date |
| --- | --- | --- |
| Implement `AUD-0001-M4-F01` through `AUD-0001-M4-F07` in `.worktrees/delta-20270103` (`antigravity/delta-20270103`) | platform | `2027-01-03` |
| Reconcile `AUD-0001-M4-F08` upon `Project-Template` `SPEC-0063` Hub directive via `herdr` | platform | `2027-01-03` |
| Preserve `.worktrees/design-package-spec` until operator disposition | platform | deferred awaiting operator approval |

##### Acceptance Conditions

This audit member is accepted when it and the updated `AUD-0001` pack `README.md` pass strict Markdown profile, link, lifecycle, and contract-registry checks. Each local finding (`F01` to `F07`) closes only when its native POSIX implementation, documentation, and positive/negative regression checks pass in `.worktrees/delta-20270103` and `.workspace-tmp/` is confirmed absent on exit. Hosted CI and live cluster execution remain `NOT_RUN` until directly observed.

###### Review and Freshness

Refresh this audit pack with a successor member after `Project-Template` `SPEC-0063` common standards land in `hy-home.k8s` or when the sandbox or runtime-zone contract changes. Current authority always stays with the canonical policy, config, and script owners.

## 적용과 확인

### 적용 방법

Use this member as the dated Delta acceptance baseline for `antigravity/delta-20270103` and as the companion record to the `[SPOKE-DELTA-PACKET]` transmitted to `Project-Template` (`wT:p1`) via `herdr`.

### 확인 기준

Validate with `scripts/validate-markdown-profiles.py --root . --mode strict`, `scripts/validate-links-and-owners.py --root . --mode strict`, `scripts/validate-document-lifecycle.py --root . --mode strict`, `scripts/validate-agent-governance.py --root .`, `bash scripts/sandbox-check.sh`, and `bash scripts/verify-fast.sh`.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| cites | [AUD-0001 Pack README](./README.md) |
| cites | [AUD-0001-m0003](./m0003-four-layer-re-audit-and-invariant-verification.md) |
| cites | [WS-PRC-0004 Git Policy](../../../00.workspace/03.process/0004-git.md) |
| cites | [WS-QUA-0002 Approval and Safety Policy](../../../00.workspace/04.quality/0002-approval-and-safety.md) |
| cites | [WS-ENV-0004 Hook Inventory](../../../00.workspace/05.environment/0004-hook-inventory.md) |

- [Reference Maintenance Runbook](../../../00.workspace/06.maintenance/0001-reference-maintenance-runbook.md)

### 외부 근거

No external web document was copied directly into the repository. Sandbox design aligns with Linux Bubblewrap (`bwrap 0.11.1`) unprivileged namespace isolation, OWASP agentic least-privilege boundaries, and provider native sandbox contracts documented in `.claude/settings.json` and `.codex/config.toml`.
