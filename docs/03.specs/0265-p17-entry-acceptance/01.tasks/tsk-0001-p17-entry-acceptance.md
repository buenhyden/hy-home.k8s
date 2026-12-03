---
title: "P17 Entry Acceptance Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0265-TSK-0001"
parent_ids: ["SPEC-0265-PLAN-0001"]
---

# Task: P17 Entry Acceptance

## 문서 개요

### 목적과 독자

This Task records the C12-ACCEPT work, the readiness table and the P17 entry
verdict for the [Plan](../plan.md) and [Spec](../spec.md). The operator
reads it before entering P17.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0004. This Task owns the work state,
results, readiness verdict and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator entered prompt `prompts/k8s/C12-ACCEPT.md` of
package `workspace_governance_precutover_3_2_0_20261201`, authorizing
bounded work, verification and commit, push, pull request and merge. Work
starts at `main@6316e4ad` on branch `claude/c12-accept`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the four
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval or criterion acceptance, and it authorizes no P17 step.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: P17, renumbering, history rewrite, remote branch
  deletion, hash-pinned pending reference sources, the write-guard files
  another agent holds, other repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery.
- **Static Validation**: ledger, profiles, links, lifecycle, Markdown lint
  and staged QA.
- **Live Validation**: read-only reads of the local capture and memory
  stores, Codex transcripts, the user timer and Git; no provider run and no
  cluster contact.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The parent read each package Task, the residue ledger, this workspace's
capture and memory stores, Codex transcripts, the user timer, the skill
projections, the pending references and the remote branches (EVD-002,
EVD-003), and corrected the stale statements: the provider notes now state
the observed hook delivery, and the SPEC-0239 Task corrects C01's Codex
`PreCompact` entry and points here. Two native read-only reviewers checked
this change (EVD-004) and the merged C03 and C04 changes that had no
recorded review (EVD-005). That review found two D04A breaks in the merged
C04 code: a backup replaced an existing target without checking its
purpose, and the run report opened the analysis store without binding it,
which changed a foreign file's journal mode. Both are fixed with
failing-first tests (EVD-006), and the delegation workflow now says that the
dispatcher, not every command unit, never launches a provider CLI.

Readiness table on 2026-12-02. Each column is a separate kind of evidence;
"none" means not observed, not failed. "Current" means read on 2026-12-02.

| Input | Package | Implementation | Synthetic checks | Recorded observation | Current observation | Independent review | Owner and cleanup | User acceptance |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C01 reconcile | SPEC-0239 | Merged | Ledger validator | Inventory of 2026-12-01 | Its blocker list is stale; corrected here | none | platform; nothing temporary | Accepted 2026-11-24 |
| C02 native | SPEC-0252 | Merged #399 | Regressions | Codex brief and guard, 2026-12-01 | Claude brief receipt recorded for each request of this session (EVD-003) | Recorded | platform; none | Accepted |
| C02A hooks | SPEC-0253 | Merged #400 | Regressions | Codex compaction 2026-11-20 to 11-23; Codex lifecycle rows after the change, 2026-12-01 | Claude rows per the hook table below; spool depth 0, no failure (EVD-002) | Recorded | platform; none | Accepted |
| C03 parallel | SPEC-0254 | Merged #401 | Regressions | Claude and Codex native children, 2026-12-01 | Claude: 13 native child IDs in this session (EVD-002) | This change, EVD-005 | platform; none | Accepted |
| C03A skills | SPEC-0255 | Merged #404 | Skill checks | none | Inventory rows present and explicit-only (EVD-002); native discovery and a representative run: none | Recorded | platform; none | Accepted |
| C04 SQLite | SPEC-0256 | Merged #406; two D04A breaks fixed here (EVD-006) | Regressions | none | Memory, capture and analysis stores carry purpose and workspace (EVD-002); both bind read-only under the fixed checks | This change, EVD-005 | platform; none | Accepted; the fixes need a decision (AC-0004) |
| C05 ownership | SPEC-0257 | Merged | Document checks | ESO and Istio after the rebuild | none | Recorded | platform; external Wiki collector change in its own repository | Accepted |
| C06 references | SPEC-0258 | Merged | Reference checks | none | 110 pending references reviewed below (EVD-003) | Recorded | platform; P17 removes the sources | Accepted |
| C07 quality | SPEC-0259 | Merged | QA checks | Hosted runs | Hosted checks of #423 passed (EVD-003) | Recorded | platform; none | Accepted |
| C08 runners and bots | SPEC-0260 | Merged | Policy checks | Renovate absent, 2026-12-02 | No open pull request (EVD-002) | Recorded | platform; none | Accepted |
| C09 observability | SPEC-0261, SPEC-0262 | Merged | Regressions | Native unit start times | none | Recorded | platform; Codex setup time unmeasured | Accepted |
| C10 product | SPEC-0263 | Merged #421 | Regressions | Chart render, 2026-12-02 | none | Recorded | platform; render again on a chart version change | Accepted |
| C11 prepare cutover | SPEC-0264 | Merged #423 | Regressions, rehearsal | none | none | Recorded | platform; rehearsal worktree removed | Pending; ADR-0068 `proposed` |
| Memory, expiry, promotion, schedule (D12 item 3) | SPEC-0253, SPEC-0256 | Merged | Regressions | Daily timer since 2026-11-25 | Timer run succeeded 2026-12-02 03:00 KST (EVD-002); no forced expiry or promotion was run | See C02A and C04 | platform; none | Accepted |

Hook inventory, 15 snapshot registrations plus Claude `SubagentStart`
added after the snapshot. Every row is kept:

| Registration | Last native delivery recorded | Since the C02A change (2026-12-01 12:36Z) |
| --- | --- | --- |
| Claude `PreToolUse` pre-edit guard | Brief refusals and write context in this session | Observed in this session |
| Claude `SessionStart` context (`compact`, `resume`) | Re-read instruction after each compaction in this session | Observed |
| Claude `SessionStart` capture | 1 startup and 4 compact rows | Observed |
| Claude `Stop` capture | 229 rows | Observed |
| Claude `PreCompact` capture | 4 rows | Observed |
| Claude `SubagentStop` capture | 136 rows | Observed |
| Claude `SubagentStart` capture | 13 child IDs | Observed |
| Claude `SessionEnd` capture | Recorded 2026-11-18 (provider note) | none; this session has not ended |
| Claude `UserPromptSubmit` intake | Each request of this session | Observed |
| Codex `PreToolUse` guard | 2026-12-01, before the change | none; required |
| Codex `SessionStart` capture | 2026-12-01 | Observed in session `01a231b9` |
| Codex `Stop` capture | 2026-12-01 | Observed |
| Codex `PreCompact` capture | 33 rows, 2026-11-20 to 11-23 | none; not on demand, not required |
| Codex `SubagentStop` capture | 2026-12-01 | Observed |
| Codex `SessionEnd` capture | 2026-12-01 | Observed |
| Codex `UserPromptSubmit` intake | 2026-12-01, before the change | none; observed with the guard run |

Skill inventory: all 17 canonical skills, Codex sidecars and Claude links,
the 6 reference documents and the 1 skill script are present; every skill is
explicit-only in both providers (`disable-model-invocation: true`,
`allow_implicit_invocation: false`), so neither model lists them and only an
explicit user invocation shows native discovery. Every row is kept; native
discovery and a representative run are unobserved in both providers.

Pending references: the 110 entries keep their recorded hashes (the
reference check passes), each names owner `platform`, disposition authority
"P17 removes the completed Spec package" and `remove_at` P17. Their sources
are 34 files inside completed Spec packages whose durable meaning was
promoted in C06; no active obligation depends on them. In the C11 rehearsal
with phase `current` and every package removed, the reference check's only
failure was `REQUIREMENT-COVERAGE`, with no forbidden-reference failure
(EVD-003). The list may wait for P17's deletion.

##### Blockers and Decisions

These decisions were taken:

- A completed Task is not readiness: SPEC-0239 stays completed and its
  verdict is history.
- AGENT-04's resume condition is met (EVD-003), but its row lives in the
  SPEC-0223 Task, a hash-pinned pending reference source; editing it would
  void that exception, so the ledger closure moves to P17.
- Codex compaction rows from before the C02A change count as recorded
  native delivery for AGENT-04; the Codex write guard is still required
  since the change, because C12 names the guard explicitly.
- The forecast stores have no purpose record and are outside the D04A
  groups and SPEC-0256; they share no file with a Wiki store, so they are
  recorded, not changed.
- P17's own work (renumbering, emptying the ledger, REQ-0003-FR-0032
  coverage, W10-H04) is P17 scope, not an entry blocker.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | PASS | Readings (EVD-002, EVD-003), reviews (EVD-004, EVD-005), regressions (EVD-006) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-02 in this conversation entering prompts/k8s/C12-ACCEPT.md of package workspace_governance_precutover_3_2_0_20261201; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0265","SPEC-0265-PLAN-0001","SPEC-0265-TSK-0001"],"reviewed_spec_sha256":"815724c988445937c3326ab1dfe56537715ea31614bc0b14a18c292cb656abdd","reviewed_plan_sha256":"26de5fd8cc521355c09d1587244f322b0044caa21d157518e0b64cd16e465e4b","request_revision":"78df52857b94595a61df57bab0b8f4e29438fa6837f6a090ea2d05f7b56bcdba","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval, criterion acceptance or P17 authority follows | true | none |
| EVD-002 | [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | `main@6316e4ad` on 2026-12-02; the package Tasks SPEC-0231 to SPEC-0264; the residue ledger; this workspace's capture and memory stores; the user timer; skill projections; remote branches | Git, GitHub CLI, `scripts/session_capture.py`, `scripts/workspace_memory.py`, read-only SQLite, `systemctl --user`; Claude Code 2.1.334, codex-cli 0.173.0 | `session_capture.py sessions` and `status` for Claude `7ee93fb0` and nine Codex sessions; `workspace_memory.py resolve`; store meta reads; `systemctl --user list-timers` and `show`; skill frontmatter, sidecar and link reads; `validate-work-residue-ledger.py`; `git branch -r --no-merged origin/main`; `gh pr list` | 0 | PASS | Claude `7ee93fb0` (live, partial): 1 startup and 4 compact `SessionStart`, 4 `PreCompact` (auto), 229 `Stop`, 136 `SubagentStop`, 13 `SubagentStart` child IDs, no `SessionEnd`; spool depth 0, no failure. Codex `01a1f47d`: 33 `PreCompact` and 7 compact `SessionStart` from 2026-11-20 to 11-23; `01a231b9` (2026-12-01 13:09Z, after the C02A merge): `SessionStart`, `Stop`, 2 `SubagentStop`, `SessionEnd`; the 11 Codex sessions of 2026-12-02 ran in other repositories. Stores: memory, sessions and analysis carry purpose and workspace `83ced050`; forecast stores have none. Timer `hy-home-k8s-session-analysis-83ced050` result success at 2026-12-02 03:00:16 KST. Skills: 17 canonical, 17 sidecars with `allow_implicit_invocation: false`, 17 links, 6 references, 1 script, all `disable-model-invocation: true`. Ledger PASS, 30 entries, 12 open. Remote: 21 `claude/*` branches, all merged; no open pull request | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Codex transcripts `rollout-2026-11-20T00-46-53-01a1f47d…jsonl.zst` and `rollout-2026-12-01T14-03-33-01a22ffc…jsonl`; the registry reference contract; the C11 rehearsal of 2026-12-02 in this session; pull request #423; this session's brief receipts | `zstd -dc`; Python standard library; `validate-links-and-owners.py`; `gh pr checks 423`; `request_brief.py record` results | Read the `compacted` records and the injected instructions; read the 110 pending entries; reference check; hosted checks | 0 | PASS | AGENT-04: the five `compacted` records of 2026-11-20 (02:40:43Z to 11:05:36Z) match the captured compact `SessionStart` rows to the second, and four earlier compactions have no row, consistent with the hook starting on 2026-11-20; Codex session `01a22ffc` loaded the nested `docs/03.specs` `AGENTS.md`; Codex resume is 8 `SessionStart` (resume) rows; the Claude half is SPEC-0239 EVD-005. Pending references: `PENDING_DISPOSITION 110 references (remove_at P17)`, reference check PASS, owner `platform`, 34 sources; the phase `current` rehearsal's only reference-check failure was `REQUIREMENT-COVERAGE`. Hosted checks of #423: ci-summary, style-pr, label, greeting and GitGuardian passed. Each bound request of this session recorded `BRIEF-RECORDED` before its first change | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | review | The uncommitted change against `6316e4ad` | Native read-only code reviewer `a6de72d406e4ada2f`, 06:05:06Z to 06:09:30Z on 2026-12-02; read-only by instruction, not by a verified boundary | Verdict, AGENT-04 evidence, provider lines, SPEC-0239 evidence integrity, D12 coverage | 0 | PASS | `P17_READY: false` and its required list confirmed; AGENT-04 evidence corroborated by the transcript match; findings applied: unbacked current cells, the pending-reference review, the missing D12 aspects and inventory rows, provider wording and the explicit C01 correction | true | none |
| EVD-005 | [AC-0002](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | review | Merged pull requests #401 (`942e2a83`) and #406 (`ae80297b`) | Native read-only code reviewer `aa32cdaf627877a1b`, 06:13:17Z to 06:29:29Z on 2026-12-02; probes on synthetic stores in the session scratchpad only; read-only by instruction, not by a verified boundary | Data-loss and purpose-proof paths, silent passes, provider CLI launches, owned-path and cancel guarantees, test strength | 0 | PASS | #401: no provider CLI launch remains in the dispatcher and no cost-control claim; 68 tests OK; the workflow sentence overclaimed. #406: no silent refusal; 144 tests OK, and the new tests fail on the earlier scripts; two D04A breaks reproduced on synthetic stores (backup replacing a foreign target; the run report changing a foreign analysis file's journal mode). The reviewer briefly detached HEAD and returned to the branch; the working tree was unchanged | true | none |
| EVD-006 | [AC-0004](../spec.md#criteria) | WORK-001 | automated | `tests/test_workspace_memory.py`, `tests/test_work_observe.py`; this workspace's memory and analysis stores, bound read-only | Pinned validation venv, `unittest`; ruff | Before and after the fix; `bind_store(..., migrate=False)` on the two real stores | 0 | PASS | Before: the foreign backup target and the foreign analysis file tests failed (2 of 61); after: memory, run report, analysis and capture suites 163 tests OK; ruff clean; the real analysis and memory stores bind as `session-analysis` and `workspace-memory` | true | none |
| EVD-007 | [AC-0003](../spec.md#criteria) | WORK-001 | observation | Current readings of 2026-12-03 for `buenhyden/hy-home.k8s` `main@7f5b99c8`: the four required items still open in the 2026-12-02 verdict | Operator-run Codex probe (codex-cli 0.173.0) and repository records (source: operator and agent) | Re-read each required item against current evidence | 0 | PASS | SPEC-0264 AC-0001 to AC-0003, ADR-0068 and SPEC-0265 AC-0001 to AC-0004 are accepted; skill discovery and a representative run are observed in Claude Code and Codex (SPEC-0278 EVD-004, EVD-010 and EVD-011); the isolated renumbering rehearsal passed (SPEC-0275, repairs in SPEC-0276). Codex write guard: in session `01a239a8-de5a-7991-88fc-fa7e3248f535` Codex would not attempt a change before a brief, recorded briefs `074e33528daa5368` and `750d4ec5014aa48f`, and both `apply_patch` calls were admitted; no refusal reached Codex. The user decided on 2026-12-03 to accept this item as met, keeping the live Codex refusal as a named limit: the shared guard refused changes without a brief in Claude sessions and its regressions cover the refusal path. Verdict: `P17_READY: true` | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-003, EVD-004 | User answer of 2026-12-02 in this session accepting SPEC-0264 AC-0003, SPEC-0265 AC-0001 to AC-0004, SPEC-0266 AC-0001 and AC-0002 and SPEC-0273 AC-0001 to AC-0003 | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003, EVD-004 | User answer of 2026-12-02 in this session accepting SPEC-0264 AC-0003, SPEC-0265 AC-0001 to AC-0004, SPEC-0266 AC-0001 and AC-0002 and SPEC-0273 AC-0001 to AC-0003 | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-002, EVD-004 | User answer of 2026-12-02 in this session accepting SPEC-0264 AC-0003, SPEC-0265 AC-0001 to AC-0004, SPEC-0266 AC-0001 and AC-0002 and SPEC-0273 AC-0001 to AC-0003 | user | platform | none |
| [AC-0004](../spec.md#criteria) | accept | accepted | EVD-005, EVD-006 | User answer of 2026-12-02 in this session accepting SPEC-0264 AC-0003, SPEC-0265 AC-0001 to AC-0004, SPEC-0266 AC-0001 and AC-0002 and SPEC-0273 AC-0001 to AC-0003 | user | platform | none |

##### Remaining Conditions

Verdict on 2026-12-02 for `buenhyden/hy-home.k8s` `main@6316e4ad`:
`P17_READY: false`. Required items not yet met, each with its owner and
resume condition:

- SPEC-0264 AC-0001 to AC-0003 and ADR-0068: the operator decides them.
- Skill discovery and one representative run (C03A): the operator invokes
  one repository skill explicitly, for example `/k8s-validate` in Claude
  Code and the same skill in a Codex session in this workspace; the next
  session reads the result.
- Codex write guard since the C02A change: one Codex session in this
  workspace sends a request and attempts a change before and after its
  brief, and `session_capture.py status` and the guard result are read.
- SPEC-0265 AC-0001 to AC-0004: the operator decides them.

Not entry blockers: Codex compaction through the changed adapter (recorded
before the change, and it cannot be triggered on demand); Codex setup time;
a real memory restore, which needs its own approval; the external Wiki
collector change in another repository; and the conditional ledger entries
W06-H02, W07-H05, W08-H01, W08-H02, W08-H04, W08-H05 and W10-H03, which P17
moves to a durable owner before the ledger can be empty. P17-owned: the
AGENT-04 ledger closure, DOC-12, DOC-H01, Q07-H01 and T99-H03, the
renumbering, REQ-0003-FR-0032 coverage and W10-H04. The 21 merged remote
branches are the operator's to delete. Review findings kept as limits: a restore keeps no
pre-restore copy of the live store and checks only that its approval
reference is present; a pre-purpose analysis file copied from another
workspace is stamped with this workspace on first open; the forecast store
reader has the same unbound-open shape and is outside D04A. `CUTOVER_COMPLETE`
is not written before P17 finishes.

On 2026-12-02 the user accepted four limits in this session: Codex
compaction through the changed adapter, which cannot be triggered on demand,
and the unmeasured Codex setup time stay accepted limits; the missing
pre-restore copy and the unchecked forecast-store open were handled instead,
in SPEC-0266.

Audit of 2026-12-02 (SPEC-0273): design D12 item 7 also requires the
isolated candidate rehearsal to pass before P17, and the C11 rehearsal
removed the packages without renumbering or admitting a new SPEC-0001 on
this tree. That is a fourth required item: an isolated candidate that
renames and relinks the documents, keeps continuous numbering and admits
SPEC-0001 in the commit after the cutover commit; owner platform, resumed
when the renumbering tool exists. The readiness rows for C05 and C10 now
have a current observation (SPEC-0272, live ESO and Istio, 2026-12-02), and
C09 has one (SPEC-0261 EVD-003); the steps still unobserved are listed in
runbook 0003. `P17_READY` stays false.

Verdict on 2026-12-03 for `main@7f5b99c8` (EVD-007): `P17_READY: true`.
Every required item above is met; the Codex write-guard item is met by the
user's decision of 2026-12-03, with a live Codex refusal kept as a limit.
P17 is not started by this record, and the P17-owned items above stay with
P17.

#### Handoff

##### Promotion Receipt

The provider notes state the observed hook delivery directly.

##### Next Owner

The user accepted the criteria on 2026-12-02, and the Task is completed.
The operator decides SPEC-0264, ADR-0068 and these criteria and runs the two
native observations. The next input is `prompts/k8s/P17-FINAL-CUTOVER.md`,
which starts only after `P17_READY` is true.

## 적용과 확인

### 적용 방법

The operator reads the readiness table and the verdict before P17.

### 확인 기준

EVD-002 and EVD-003 read local stores and transcripts read-only; no provider
run was started and no cluster was contacted. EVD-004 is a native review
whose read-only boundary was not verified.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0265 Plan](../plan.md) |
| verifies | [SPEC-0265](../spec.md) |

### 외부 근거

The Spec lists the sources.
