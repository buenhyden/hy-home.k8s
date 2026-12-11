---
title: "Precutover Reconcile Task"
version: "0.2.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-11"
artifact_id: "SPEC-0284-TSK-0001"
parent_ids: ["SPEC-0284-PLAN-0001"]
---

# Task: Precutover Reconcile

## 문서 개요

### 목적과 독자

This Task records the A01 reconciliation for the [Plan](../plan.md) and
[Spec](../spec.md): what the fourteen earlier inputs keep, which new
differences the later prompts close and the inventories they start from.
The operator reads it before deciding the criteria.

### 책임과 적용 범위

WORK-001 serves AC-0001 and AC-0002. This Task owns the work state, results
and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-11 the operator asked for the sixteen K8s prompts of package
`workspace-governance-precutover` 6.0.0 to be run in order, each delivered by
pull request, without re-running completed work. Work starts at
`main@615c8ab6`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the two
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: code, configuration, manifests, refs, the cluster,
  `_workspace` and `.workspace-memory` contents, other repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery; P17 needs its own approval and readiness.
- **Static Validation**: profiles, links, lifecycle, Markdown lint and
  staged QA.
- **Live Validation**: read-only Git and GitHub observation.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The fourteen earlier inputs keep their accepted scope. Their recorded native
and live observations are not repeated here; no row is re-run.

| Input | Preserved scope and evidence | New difference | Owner prompt |
| --- | --- | --- | --- |
| C01 | Reconciliation of completed, retired and live duties (SPEC-0273, PR #398) | Only the 6.0.0 differences below | A01 (this Task) |
| C02 | Product and agent environment split, native request brief and secret boundary (SPEC-0252, PR #399) | Gemini, a five-question budget per task, same-request handoff across a normal branch or worktree move, OS neutrality | A03 |
| C02A | 4 MiB guard payload, 25 s inner and 30 s outer limits, hook responsibility split (SPEC-0253, PR #400) | New provider events and units only | A06 |
| C03 | Native child delegation with nested runs observed for Claude and Codex (SPEC-0254, PR #401) | Gemini native delegation, accepted separately | A05 |
| C03A | Seventeen shared skills, Codex sidecars and Claude links (SPEC-0255, PR #404; SPEC-0278) | Skills touched by the new provider, OS or cutover contract only | A07 |
| C04 | Three purpose stores, TTL, forget, promotion, backup and restore (SPEC-0256, PR #406) | Defect: the identity read falls back to a writable open before purpose and workspace are known; common meta, core mapping and generation | A04, A04A |
| C05 | Workspace and agent ownership split, dual glossary (SPEC-0257, PR #408) | The sixteen documents reserved for the last step and current-content cleanup | A02 |
| C06 | Common core 1.1.0, reference direction, strict X.X.X, precutover exceptions (SPEC-0258, PR #409) | Core 1.1.1 patch; zero exceptions at phase `current`; retained ADR form | A02, A02A |
| C07 | Exact-index staged checks and affected-scope selection (SPEC-0259, PRs #412 to #414) | Measure only slow leaves of new changes | A08 |
| C08 | GitHub-hosted runners, bots under the same checks, least privilege, Renovate off (SPEC-0260, PR #415) | Dependabot cooldown by update type; bot lock regeneration (PR #486 fails `style-pr`) | A09 |
| C09 | Native time, forecast and observation links (SPEC-0261, PR #418) | Defect: the observation reader accepts a foreign capture store, and the analysis candidate path opens writable without the expected workspace; Gemini observation | A04, A10 |
| C10 | GitOps and Helm closure, fail-closed unknown schema (SPEC-0263, PR #421) | Selected render evidence for changed pins only; Wiki NOT_SELECTED kept | A11 |
| C11 | Cutover preparation, rehearsal and cleanup tools (SPEC-0264, PR #423) | New Git lineage with explicit ref and tag reset, generation switch | A12 |
| C12 | User acceptance of 2026-12-03 with `P17_READY: true` and the accepted Codex refusal limit (SPEC-0265, PRs #424 and #455) | Readiness of the new scope only; the earlier verdict is not revoked | A13 |

Changes since the audited `main@864d04ea`: PR #489 records an
operator-run plaintext probe (SPEC-0272 EVD-004, RUN-0003 2.1.9), so STRICT
mTLS refusal of an uninjected client is observed; plaintext between injected
workloads stays NOT_RUN. RUN-0003 still says elsewhere that the Tempo and
Alloy side on server B was not observed; A11 narrows that sentence to the
range really unobserved.

Inventory for A04A and A12, read on 2026-12-11:

| Item | Observed |
| --- | --- |
| Git root and common directory | the operator checkout (`hy-home.k8s`), `.git`; `main` at `615c8ab6`, equal to `origin/main`, clean |
| Worktrees | the root, and `.worktrees/a01-reconcile` for this change |
| Remote heads | `main`; `dependabot/pip/dot-github/requirements/pip-74cb7d61cb` |
| Remote tags | `v0.1.0` and nine `main-<sha>` tags |
| Open pull requests | #486, Dependabot filelock 4.2.1 to 4.3.0, head `adbaf450` |
| Stashes | six: an autostash, `0212-replay`, `0214-spec-r4-refused`, `w0213-replay-backup`, `spec0196`, a `.secrets.baseline` rewrite (SPEC-0208); owners to confirm before P17 |
| Remote protection | From the package audit, not re-read here: `main` protected, four active tag rulesets |
| `_workspace` | Seven tracked READMEs; untracked `diagnostics`, `repo-support`, `llm-wiki-v6_11`, a service-integration handoff and this 6.0.0 package |
| `.workspace` | Absent |
| `_workspace` consumers | 37 tracked files outside Stage 03 and the archive, among them `.gitignore`, `.codex/config.toml`, five scripts and nineteen tests; 19 Stage 03 files |
| `.workspace-memory` | `memory`, `sessions`, `analysis`, `forecast` and `forecast.prerelease` SQLite files; contents not read |
| Providers on this host | Linux; Claude Code 2.1.341; Codex CLI 0.173.0; no Gemini CLI on `PATH` |

Question state: none of the five for this task asked. The Gemini CLI is not
installed, so A03 to A05 can change configuration and parsers but cannot
observe Gemini natively until the operator installs it and signs in.

New-scope readiness: `P17_READY` is false until A02 to A13 close.

Next inputs, in order: A02-DOCUMENTS, A02A-SSOT-CONTRACT, A03-NATIVE,
A04-MEMORY-SESSIONS, A04A-MEMORY-LAYOUT, A05-PARALLEL-ROLES, A06-HOOKS,
A07-SKILLS, A08-QUALITY-GIT, A09-RUNNERS-BOTS, A10-FORECAST-OBSERVABILITY,
A11-PRODUCT, A12-PREPARE-CUTOVER, A13-ACCEPT, then P17-FINAL-CUTOVER after
its own approval.

Package 6.1.0 differences, read on 2026-12-11 at `main@5dda6d5d` after pull
requests 490 to 492:

- The third provider is Antigravity, not Gemini. The Gemini hold the
  operator placed during A03 is superseded; A02 aligns the Gemini wording and
  A03 adds the Antigravity surface, which no earlier Claude or Codex
  observation covers.
- The shared memory contract becomes 2.0.0 (provider and surface, legacy
  preservation), owned by A04 and A04A.
- The reviewed but uncommitted A03 candidate in `.worktrees/a03-native`
  (same-request handoff, per-task question ledger, lock adapter) is reused by
  A03.
- `.workspace` is still absent; 39 tracked files outside Stage 03 and the
  archive and 21 Stage 03 files still name `_workspace`, for A04A.
- The ownership contract patch 1.0.1 is owned by A02A; the core stays 1.1.1.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The Wiki on Kubernetes stays NOT_SELECTED, runners stay GitHub-hosted, and
  no Blog or Docker obligation gates this workspace.
- The package stays under `_workspace` until A04A moves the temporary path;
  moving it now would break the consumers listed above.
- The audit's static findings are carried as defects for A04 without a new
  reproduction here.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | Observation and checks (EVD-002) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-11 in this conversation to run the sixteen K8s prompts of package workspace-governance-precutover 6.0.0 in order, each delivered by commit/push/PR/merge","scope":["SPEC-0284","SPEC-0284-PLAN-0001","SPEC-0284-TSK-0001"],"reviewed_spec_sha256":"8c56772a68f359e474d351e738074257c795ba801ad824d0c6f5c29b79cde229","reviewed_plan_sha256":"dc7d73b470250ab5938ae478febff7c03773016a60ea945184188948e11d4561","request_revision":"c09354cd83e5114e34ad21e9b5d765ce06c0d789fd35924d70aa4c1395ef0868","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | `main@615c8ab6`; `origin`; the package audit, decisions and execution contract | Git, `gh`; read-only | `git worktree list`; `git stash list`; `git ls-remote --heads --tags origin`; `gh pr list --state open`; `git grep -l _workspace`; listings of `_workspace`, `.workspace`, `.worktrees` and `.workspace-memory`; provider `--version` | 0 | PASS | As tabled under Work Performed; no ref, path, store or cluster was changed | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | `main@5dda6d5d`; package 6.1.0 K8s audit and stage delta | Git; read-only | `git log`; `git grep -l _workspace`; listing of `.workspace` | 0 | PASS | The 6.1.0 differences under Work Performed; nothing re-run, no ref or store changed | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User answer of 2026-12-11 in this session accepting the SPEC-0284 criteria on their recorded evidence | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003 | User answer of 2026-12-11 in this session accepting the SPEC-0284 criteria on their recorded evidence | user | platform | none |

##### Remaining Conditions

These remain:

- A02 to A13 close the differences listed above, each in its own package.
- A12 reads every ref again with its expected object ID before P17.

#### Handoff

##### Promotion Receipt

None; no durable contract was introduced.

##### Next Owner

The user accepted the criteria on 2026-12-11 and the Task is completed; the
next input is A02-DOCUMENTS of package 6.1.0.

## 적용과 확인

### 적용 방법

Each later prompt starts from these tables.

### 확인 기준

Evidence is repository-static and read-only Git and GitHub observation.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0284 Plan](../plan.md) |
| verifies | [SPEC-0284](../spec.md) |

### 외부 근거

The Spec lists the sources.
