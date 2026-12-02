---
title: "Cutover Renumber Rehearsal Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0275-TSK-0001"
parent_ids: ["SPEC-0275-PLAN-0001"]
---

# Task: Cutover Renumber Rehearsal

## 문서 개요

### 목적과 독자

This Task records the renumbering tool, the isolated rehearsal and their
evidence for the [Plan](../plan.md) and [Spec](../spec.md). The operator and
the P17 owner read it.

### 책임과 적용 범위

WORK-001 serves AC-0001 and AC-0002. This Task owns the work state, results
and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator chose to build the renumbering tool and run the
full rehearsal before P17. Work starts at `main@8f300a84`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the two
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval, criterion acceptance or cutover authority.

- **Allowed Paths**: the Plan WORK-001 write scope; the rehearsal only in a
  temporary worktree.
- **Forbidden Paths**: renumbering or rewriting the real tree, history
  rewrite, the residue ledger, other repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery; the real cutover needs its own approved record.
- **Static Validation**: regressions, the contract suite, affected surfaces,
  ruff, profiles, links, lifecycle and staged QA.
- **Live Validation**: none.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

A native subagent wrote `scripts/cutover_renumber.py` test-first and ran the
rehearsal; the parent re-ran the tests, the affected-surface routing and
ruff. The tool checks every refusal before writing, removes the Spec
packages and their README rows, renumbers each kind from 1 (AD and ADR as
one sequence, AD before ADR on a tie), moves files, rewrites every tracked
text file through `cutover_expected_text`, sets the reference contract to
phase `current` with no pending entries, and writes the record. It refuses on
an open ledger unless `--simulate-empty-ledger` is given for a rehearsal, on
an ambiguous or lowercase mapping, a collision, a moved document without an
identity, a dirty worktree or a blank approval. A new file under `scripts/`
needed two exact routes in the `shared-document-history-readers` surface and
an exclusion in the `scripts` catch-all.

Rehearsal on a temporary worktree of `8f300a84` (removed afterwards):

| Step | Exit | Result |
| --- | --- | --- |
| `cutover_renumber.py --simulate-empty-ledger` | 0 | 30 ledger entries emptied in the copy only; 153 files deleted, 60 renamed, 60 identities; 84 orphan and 349 removed-Spec warnings |
| `validate-document-lifecycle.py --mode staged --cutover-candidate` | 1 | Supersession cycles on new ADR-0015 and ADR-0016 (old ADR-0030 and ADR-0031); SPEC-0274 then still in progress (`LIFECYCLE-PACKAGE-EXIT`, `CUTOVER-ACTIVE-WORK`) |
| `validate-links-and-owners.py` | 1 | `REQUIREMENT-COVERAGE` for REQ-0003-FR-0032 |
| `validate-markdown-profiles.py --mode strict` | 0 | No violations |
| `validate-work-residue-ledger.py` | 0 | 0 entries in the copy |
| Cutover commit by `git write-tree`, `git commit-tree`, `git update-ref` | 0 | Rehearsal-only mechanism that runs no hooks; not the P17 commit path |
| `document-generator.py` for `docs/03.specs/0001-rehearsal/spec.md`, then staged lifecycle without a record | 1 | SPEC-0001 created and admitted; the only failures were the two supersession cycles |

Per kind: AD and ADR 46 numbers (2 to 68, with AD-0006 and ADR-0006 tied)
became 1 to 46; GDE 10 to 13 became 1 to 4; POL 1, 3, 4, 5, 7 became 1 to 5;
RUN ten numbers became 1 to 10; REQ, RES, AUD and inc-2026 were already
continuous.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The tool never invents ledger closures; emptying is rehearsal-only and
  printed as `SIMULATED`.
- Child identifiers follow their parent's mapping and are not listed
  separately in the record.
- The AD-before-ADR order on a tie is the tool's choice and needs the
  operator's confirmation.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | PASS | Regressions (EVD-002), rehearsal (EVD-003) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human answer of 2026-12-02 in this conversation choosing to build the renumbering tool and run the full rehearsal before P17; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0275","SPEC-0275-PLAN-0001","SPEC-0275-TSK-0001"],"reviewed_spec_sha256":"603566d56060b325e21fb68aeb2986924f597aa9743c22ec4f2d7325b498d0f3","reviewed_plan_sha256":"6189e5cecc071423dd1a736b151584c13979b417f3a3e71b96c9b1a0a2e0dc3d","request_revision":"fe74246a0df068ddd32acdc9c07d4cd28bd3e2970cfaf63b090174f1ecfbcbde","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval, criterion acceptance or cutover authority follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | `scripts/cutover_renumber.py`, `tests/test_cutover_renumber.py` | Pinned validation venv, `unittest`; ruff | `python -m unittest tests.test_cutover_renumber` before and after; `run-contract-tests.py --suite document-lifecycle`; `validate-affected-surfaces.py` | 0 | PASS | Before: the module did not exist (1 error); after: 10 tests OK and the suite 86 tests OK; affected surfaces uncovered 0 and ambiguous 0; ruff clean | true | none |
| EVD-003 | [AC-0002](../spec.md#criteria) | WORK-001 | automated | Temporary worktree of `8f300a84` | Pinned validation venv; the tool with `--simulate-empty-ledger` and approval "rehearsal, not an approval" | The rehearsal steps in the table above | 1 | PASS | The rehearsal ran end to end and admitted SPEC-0001 after the cutover commit; the reader failures are recorded verbatim above as obligations, not worked around; the worktree was removed | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002 | User decision of 2026-12-02 in this session accepting SPEC-0275 AC-0001 and AC-0002 | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003 | User decision of 2026-12-02 in this session accepting SPEC-0275 AC-0001 and AC-0002 | user | platform | none |

##### Remaining Conditions

Obligations the rehearsal exposed before P17:

- 84 references name identifiers no document holds; 40 fall inside the new
  ranges and would name another document after renumbering (the visible
  effect is the two supersession cycles). They are repaired in the real tree
  before P17.
- REQ-0003-FR-0032 is cited only by Specs that leave; an architecture
  description or an N/A line must cite it.
- Test fixtures with literal real identifiers are rewritten by the mapping
  (5 lifecycle tests fail in the renumbered copy); they need identifiers
  outside the real ranges or an exclusion.
- The tie order of AD-0006 and ADR-0006 needs the operator's confirmation.
- The work residue ledger must be empty; 349 references to removed Specs
  (mostly Archived Lineage rows) leave with P17.
- SPEC-0274's in-progress state at `8f300a84` is resolved: it was completed
  by pull request #440.

#### Handoff

##### Promotion Receipt

None; `scripts/README.md` lists the tool.

##### Next Owner

The user accepted the criteria on 2026-12-02, and the Task is completed; the
P17 owner runs the tool on the cutover worktree.

## 적용과 확인

### 적용 방법

The P17 owner runs the tool on the cutover worktree with the operator's
approval.

### 확인 기준

All evidence is repository-static; the rehearsal ran in a removed temporary
worktree.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0275 Plan](../plan.md) |
| verifies | [SPEC-0275](../spec.md) |

### 외부 근거

The Spec lists the sources.
