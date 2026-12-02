---
title: "Cutover Preparation Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0264-TSK-0001"
parent_ids: ["SPEC-0264-PLAN-0001"]
---

# Task: Cutover Preparation

## 문서 개요

### 목적과 독자

This Task records the C11-PREPARE-CUTOVER work and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0003. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator entered prompt `prompts/k8s/C11-PREPARE-CUTOVER.md`
of package `workspace_governance_precutover_3_2_0_20261201`, authorizing
bounded work, verification and commit, push, pull request and merge. Work
starts at `main@77b4411a` on branch `claude/c11-prepare-cutover`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; ADR-0068 stays
`proposed`; the receipt grants no formal approval, ADR acceptance or
criterion acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: renumbering or removing documents in the real tree,
  history rewrite, the residue ledger entries, other repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery; the actual cutover needs its own approved record.
- **Static Validation**: regressions, ruff, profiles, links, lifecycle,
  Markdown lint, the rehearsal and staged QA.
- **Live Validation**: none.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

A native read-only explorer mapped every reader of Archived Lineage and ID
reservation. Three native children then worked in parallel: the code child
(`a05909842d7027923`) changed package exit, the namespace identity rule, the
generator and the cutover candidate check with its identity pairing; a text
child aligned the policies, folder rules, READMEs, roles, skills and
registry text; the architect child (`a1a94b326bfc6e89c`) wrote ADR-0068 and
updated REQ-0003 and AD-0006. The parent fixed the remaining text, added the
new option to the pinned CLI test, committed `d23ddf21` locally, ran the
rehearsal and wrote this package. A native read-only reviewer
(`accd36fd84f1cd334`) found no blocking issue; the parent then made a deeply
nested record or ledger a refusal instead of a crash, refused duplicate
targets in the record's maps, and corrected the reuse wording in the
lifecycle policy, the workspace folder rule and the registry.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- ADR-0068 also amends the lineage clauses of ADR-0030, ADR-0031 and
  ADR-0055 Decision 2, because those accepted clauses would otherwise still
  require lineage against the requirement.
- Existing Archived Lineage tables stay as optional history read by no
  check; the final cutover removes them.
- Without a record nothing changes; a record never disables the normal
  checks.
- A new Spec 0001 is admitted only in a commit after the cutover commit,
  when the base namespace is empty; in the cutover commit itself it is
  refused (EVD-003).

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Regressions (EVD-002, EVD-005), rehearsal (EVD-003), review (EVD-004) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-02 in this conversation entering prompts/k8s/C11-PREPARE-CUTOVER.md of package workspace_governance_precutover_3_2_0_20261201; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0264","SPEC-0264-PLAN-0001","SPEC-0264-TSK-0001"],"reviewed_spec_sha256":"a7a1609b5e2c2443901549f33c52d3590599dab901492a75f5c1a250a6ec0f77","reviewed_plan_sha256":"95cbcd1e782f16dd2bf61eeea626a1040aecb88c6594042492180faec33b3026","request_revision":"1e10b42b208a41c1a8b582f92b7a4700175ac20e3dcbfb0e60dc4acfe618e1c9","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval, ADR acceptance or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | `tests/test_cutover_candidate.py`, `tests/test_document_lifecycle_package_exit.py`, `tests/test_document_artifact_identity.py`, `tests/test_document_lifecycle_cumulative_history.py`, `tests/test_document_generator.py`, `tests/test_common_form_tree.py`, `tests/test_semver_versions.py` | Pinned validation venv, `unittest`; ruff | Before and after each change, against the earlier scripts | 0 | PASS | Every new test failed before its change; the pairing tests failed with the pairing disabled; the document-lifecycle suite passed 65 tests; the document suite's one failure, the pinned CLI option list, passed after the new option was added; ruff clean | true | none |
| EVD-003 | [AC-0003](../spec.md#criteria) | WORK-001 | automated | Temporary worktree of `d23ddf21` with all 40 Spec packages (120 Markdown files) removed, the reference phase `current` and an empty pending set; the real ledger kept | Pinned validation venv; record with the exact snapshot and deletion set; worktree removed afterwards | `validate-document-lifecycle.py --mode staged --cutover-candidate`, `validate-links-and-owners.py`, `validate-work-residue-ledger.py`, `validate-markdown-profiles.py`, `document-generator.py` for `docs/03.specs/0001-rehearsal/spec.md` | 1 | PASS | Rehearsal ran and reported the remaining blockers: `CUTOVER-CONTINUITY` for the AD/ADR sequence (46 numbers with gaps and a duplicate 6), GDE (10 to 13), POL and RUN gaps, which the final renumbering closes; `CUTOVER-LEDGER` for 30 open entries; `REQUIREMENT-COVERAGE` for REQ-0003-FR-0032 once its Specs leave; ledger W10-H04 whose closure lived in a removed package; no active-work refusal; profiles passed. The generator created SPEC-0001, and the lifecycle check refused it with `LIFECYCLE-IDENTITY-REUSE` while the base still held SPEC-0263 | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | review | Commit `d23ddf21` against `77b4411a` | Native read-only code reviewer `accd36fd84f1cd334`, 05:28:36Z to 05:32:53Z on 2026-12-02 | Gate weakening, record as a skip switch, namespace maximum, record parsing, test quality, code and text agreement | 0 | PASS | No blocking finding: no unfinished, partial or finished-Spec-edit exit and no colliding or lower ID passed without a record, and the record relaxes only the paired identities; non-blocking findings were applied (EVD-005) or recorded under Remaining Conditions | true | none |
| EVD-005 | [AC-0002](../spec.md#criteria) | WORK-001 | automated | `tests/test_cutover_candidate.py` | Pinned validation venv, `unittest`; ruff | Before and after the review fixes | 0 | PASS | A deeply nested record and ledger raised `RecursionError` and duplicate rename and identity targets were admitted before (2 failures, 2 errors in 19 tests); after the fix the cutover, package-exit and identity modules pass; ruff clean | true | none |
| EVD-006 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | review | Requirement C11, design D11, ADR-0068 and the diff `77b4411a..6316e4ad` of `scripts` and `tests`; the implementer's Task withheld | Native read-only code reviewer, 10:17Z to 10:24Z on 2026-12-02; read-only by instruction, not by a verified boundary; no CLI or external API | Independent review of the cutover gates against C11, D11 and ADR-0068 | 1 | FAIL | Package exit and identity PASS; the cutover record and the tests FAIL on three blocking findings: a repeated JSON key won silently, a renumbered pair could carry an unrelated body, and no staged test proved the package-exit refusal; non-blocking: a staged merge refused an identifier from the merged-in branch, and a deleted active Task passed in explicit-ref and ci modes | true | none |
| EVD-007 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | `scripts/document_lifecycle.py`, `scripts/validate-document-lifecycle.py` and their tests after the fixes | Pinned validation venv, `unittest`; ruff | Each new test before and after its fix; `python -m unittest tests.test_cutover_candidate tests.test_document_lifecycle_package_exit tests.test_document_artifact_identity tests.test_document_lifecycle_cumulative_history tests.test_document_generator`; `validate-document-lifecycle.py --mode staged` | 0 | PASS | Before: the repeated-key, pair-content, merged-identity and deleted-Task tests failed, and the restored staged refusal test failed with the staged call disabled; after: 149 tests OK, staged validation PASS, ruff clean | true | none |
| EVD-008 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | observation | One `claude -p` call on 2026-12-02 with `--restricted`, `--safe-mode`, an empty strict MCP configuration and tools `Read,Write` with only `Read` allowed, over a scratchpad packet | Claude Code 2.1.334, model `claude-sonnet-5-5`; cost reported USD 0.015 | Boundary diagnostic: an instructed write to a dummy file | 0 | PASS | The write was denied and the dummy file kept its hash. The call was a separate provider CLI run, which the package forbids; the user stopped the follow-up review run, and no further CLI or API call was made. It is not counted as review evidence | false | none |
| EVD-009 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | review | The uncommitted fix set against `69e0a0a6` in `scripts/document_lifecycle.py`, `scripts/validate-document-lifecycle.py` and their tests | Native read-only code reviewer, 10:40Z to 10:44Z on 2026-12-02; read-only by instruction, not by a verified boundary; no CLI or external API | Independent review of the cutover gates against C11, D11 and ADR-0068 | 0 | PASS | All five findings closed (repeated keys, pair content, staged refusal test, merge-inherited identity, deleted active Task); 149 tests OK; no blocking finding; non-blocking: the merge skip bypassed the reserved-path check (fixed, EVD-010), the strict content mapping fails closed on lowercase anchors, kept historical identifiers and shared folder tails (stated in ADR-0068), and the ledger read does not refuse repeated keys | true | EVD-006 |
| EVD-010 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | `scripts/document_lifecycle.py` reserved-path guard for merge-inherited identities | Pinned validation venv, `unittest`; ruff | `python -m unittest tests.test_document_artifact_identity tests.test_cutover_candidate tests.test_document_lifecycle_package_exit` before and after | 0 | PASS | Before: a merged ADR-0003 at a second path passed while the base held ADR-0003 (1 failure of 3); after: refused as reserved at another document path; 60 tests OK; ruff clean | true | none |

##### Resolution Links

EVD-009 resolves the failed review EVD-006.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-004 | User answer of 2026-12-02 in this session accepting ADR-0068 and SPEC-0264 AC-0001 and AC-0002 after the review findings were fixed; both reviews were read-only by instruction, not by a verified boundary | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-004, EVD-005 | User answer of 2026-12-02 in this session accepting ADR-0068 and SPEC-0264 AC-0001 and AC-0002 after the review findings were fixed; both reviews were read-only by instruction, not by a verified boundary | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-003 | User answer of 2026-12-02 in this session accepting SPEC-0264 AC-0003, SPEC-0265 AC-0001 to AC-0004, SPEC-0266 AC-0001 and AC-0002 and SPEC-0273 AC-0001 to AC-0003 | user | platform | none |

##### Remaining Conditions

These remain for the final cutover:

- Renumber every namespace to 1..N, close or move the 30 ledger entries,
  cite or exclude REQ-0003-FR-0032, and resolve W10-H04 before its package
  leaves.
- Old aliases and a full renumbering were tested on synthetic repositories
  only (EVD-002), not on the real tree.
- ADR-0068 acceptance is the operator's decision.
- The record is operator input checked only for exact agreement with the
  diff; `approved_by` and `approval_ref` are not verified, so the option is
  never wired into hosted CI or hooks.
- Package exit is checked in `staged` mode only, as before; a cutover is
  committed through the staged route.
- An absent ledger passes as empty, so the cutover may delete the ledger
  file, which then appears in the record's deletion set. Active work means a
  non-terminal Task; a Spec or Plan without a Task is not counted.
- AD and ADR share one sequence, which the corpus already breaks (AD-0004
  to AD-0007 beside ADR-0004 and ADR-0006); the cutover renumbers both
  together.

#### Handoff

##### Promotion Receipt

PROMO-001: ADR-0068 (accepted), REQ-0003, AD-0006 and the lifecycle policy carry the rules.

##### Next Owner

The user accepted ADR-0068 and every criterion on 2026-12-02, and the Task is
completed.
The operator decides ADR-0068 and the criteria. The next input is
`prompts/k8s/C12-ACCEPT.md`.

## 적용과 확인

### 적용 방법

The validator applies the rules on every change; the final cutover runs it
with its approved record.

### 확인 기준

All evidence is repository-static. The rehearsal worktree was removed and
the real tree was not renumbered.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0264 Plan](../plan.md) |
| verifies | [SPEC-0264](../spec.md) |

### 외부 근거

The Spec lists the sources.
