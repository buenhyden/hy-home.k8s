---
title: "Pre-Cutover Reference Repair Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0276-TSK-0001"
parent_ids: ["SPEC-0276-PLAN-0001"]
---

# Task: Pre-Cutover Reference Repair

## 문서 개요

### 목적과 독자

This Task records the reference repair, the guard and their evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and the P17 owner
read it.

### 책임과 적용 범위

WORK-001 serves AC-0001, AC-0002 and AC-0003. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator decided how to repair the obligations that the
SPEC-0275 rehearsal exposed, as the Spec states.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the three
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The Spec and Plan stay `draft`; the receipt grants no
formal approval, criterion acceptance or cutover authority.

- **Allowed Paths**: the Plan WORK-001 write scope; rehearsal r6 only in a
  temporary worktree.
- **Forbidden Paths**: renumbering or rewriting the real tree, history
  rewrite, the residue ledger, `CHANGELOG.md` rewrites, other repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery; the real cutover needs its own approved record.
- **Static Validation**: regressions, the contract suites, affected surfaces,
  ruff, markdownlint, profiles, links and lifecycle.
- **Live Validation**: none.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

The orphan references were repaired in the real tree. The tool now refuses an
orphan in a new range outside the exempt places (Archived Lineage,
`docs/03.specs`, `CHANGELOG.md` and published `docs/90.references` members),
never rewrites `CHANGELOG.md` or published members, and skips a reference
written `hy-home.docker AD-0026` in the tool and in the shared mapping
(`cutover_expected_text`). The cutover tests build identifiers with
`ident(kind, number)` in `tests/git_fixture.py`, because the cutover validator
requires continuity from 1. AD-0006 cites REQ-0003-FR-0032.

Rehearsal r6 (temporary worktree, removed; `--simulate-empty-ledger`, approval
"rehearsal, not an approval"):

| Step | Exit | Result |
| --- | --- | --- |
| `cutover_renumber.py` | 0 | 156 deleted, 60 renamed, 60 identities |
| `CHANGELOG.md` diff | 0 | Empty |
| Published members | 0 | None of 27 changed |
| Release history check | 0 | Passes in the real tree and in r6 |
| tooling-ownership | 0 | 15 OK |
| `validate-links-and-owners.py` | 0 | PASS; FR-0032 covered |
| `validate-document-lifecycle.py --cutover-candidate` | 1 | 2 FAIL lines only, from SPEC-0275's open Task (`CUTOVER-ACTIVE-WORK`, `LIFECYCLE-PACKAGE-EXIT`) |
| document-lifecycle contract suite | 1 | 9 failures, all tool tests that cannot run in a renumbered tree |
| document suite | 1 | 3 failures and 5 errors that also fail on a renumbered copy of unmodified HEAD |

The document suite failures assume the precutover registry or current numbers:
`test_document_scope_selection` (`SURFACE-PATH-AMBIGUOUS` for two governance
documents), `test_documentation_link_boundary` (three cases),
`test_frontmatter_key_contract` (two) and `test_reference_policy` (binding
`current` != `precutover`).

##### Blockers and Decisions

No blocker is open. The operator decided on 2026-12-02:

- repair orphan references in the real tree;
- synthetic fixture identifiers outside the real ranges;
- AD before ADR on a tie (confirmed);
- REQ-0003 and REQ-0004 member-ID transfer tables unchanged under Archived
  Lineage;
- references to the other repository written `hy-home.docker AD-0026`, skipped
  by the tool and the shared mapping;
- the tool refuses an orphan in a new range outside the exempt places and
  never rewrites `CHANGELOG.md` or published members.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | PASS | Regressions (EVD-002), rehearsal r6 (EVD-003), obligations (EVD-004) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human decisions of 2026-12-02 in this conversation choosing the reference repair, synthetic fixtures, AD before ADR, unchanged member-ID tables and the other-repository token form; bounded work and verification","scope":["SPEC-0276","SPEC-0276-PLAN-0001","SPEC-0276-TSK-0001"],"reviewed_spec_sha256":"abbb469527386fc2747933aa48da25ee609224fe888c864ec44ccc9869b9ca24","reviewed_plan_sha256":"70fc4d22ea1005b592547521acd8232fd9b52f86d39f952fe38c3e831c0d6537","request_revision":"b475633ce5e1774f600c964d3fe5aded2d1dd63cff8a684f5a83cd4e3baa5c4c","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval, criterion acceptance or cutover authority follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria) | WORK-001 | automated | `scripts/cutover_renumber.py`, `tests/test_cutover_renumber.py`, `tests/git_fixture.py` | Pinned validation venv, `unittest`; ruff; markdownlint | Cutover tests, document suite, document-lifecycle, tooling-ownership, affected-surfaces, links-and-owners, markdown-profiles strict, lifecycle staged | 0 | PASS | Working tree: document suite 1274 tests OK (4 skipped), document-lifecycle 95 OK, tooling-ownership 15 OK; the four validators PASS; ruff and markdownlint clean. Failing before: 2 of 13 guard tests failed before the guard; 3 tests (other-repository token kept, `cutover_expected_text` not mapping it, `CHANGELOG.md` and published references never rewritten) failed before their implementation; `test_cutover_renumber` and `test_cutover_candidate` 45/45 after | true | none |
| EVD-003 | [AC-0002](../spec.md#criteria) | WORK-001 | automated | Temporary worktree of the working tree | Pinned validation venv; the tool with `--simulate-empty-ledger` and approval "rehearsal, not an approval" | The rehearsal steps in the table above | 1 | PASS | Tool exit 0; CHANGELOG.md diff empty; none of 27 published members changed; release history check passes; the remaining failures are the SPEC-0275 open Task and tests that assume the precutover state, recorded below as obligations; the worktree was removed | true | none |
| EVD-004 | [AC-0003](../spec.md#criteria) | WORK-001 | observation | This Task's Remaining Conditions | Repository review | Read the Remaining Conditions section | 0 | PASS | The P17 obligations are recorded with owner platform and resume point P17 | true | none |
| EVD-005 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | The staged diff of the 37 changed files | Native read-only code-reviewer child (Bash available) | Independent read-only review of the staged diff | 1 | FAIL | One blocking finding: the ADR-0030 row for a former decision named "retry counts", a descriptor no source holds (the original clause meant 12 roles and 48 adapters); replaced with "the role and adapter census". Seven non-blocking findings recorded under Remaining Conditions. 632 tests and four validators passed in the reviewer's run | true | none |
| EVD-006 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | The staged diff of the 41 files, including this package | Native read-only code-reviewer child (Bash available) | Independent read-only review of the staged diff | 0 | PASS | No blocking finding remains: the ADR-0030 descriptor now reads "the role and adapter census"; the reviewer's earlier links failures came from validating a scratch copy before `git add -A` and pass after it; the package's receipt digests, 27 published members unchanged and 45/45 cutover tests verified; non-blocking corrections to PROMO-001, the token counts and the finding count applied | true | EVD-005 |

##### Resolution Links

EVD-006 resolves EVD-005.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002 | User decision of 2026-12-02 in this session accepting SPEC-0276 AC-0001 to AC-0003 | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-003 | User decision of 2026-12-02 in this session accepting SPEC-0276 AC-0001 to AC-0003 | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-004 | User decision of 2026-12-02 in this session accepting SPEC-0276 AC-0001 to AC-0003 | user | platform | none |

##### Remaining Conditions

P17 obligations, owner platform, resume at P17:

- Delete `scripts/cutover_renumber.py` and `tests/test_cutover_renumber.py` at
  P17 (`scripts/AGENTS.md` rule 3) or accept their failures in the renumbered
  tree.
- Update in the P17 change the 10 document-suite tests that assume the
  precutover state (3 failures and 5 errors in the document suite plus the
  tests of the same cause listed above).
- Exempt tokens that still read as local are known and read by nothing. Counting colliding orphans (uppercase, a kind
  that is renumbered, number at most that kind's new count, not an
  other-repository token) with the tool's functions on the staged tree: 61 in
  Archived Lineage, 18 in `CHANGELOG.md` and 4 in published m0004 and m0018.
- Review follow-ups, not fixed here (EVD-005): `CHANGELOG.md` holds 8 live
  identifiers that P17 renumbers and the tool does not warn about them; a
  lowercase stale form in a frozen file would refuse with no allowed repair;
  `lineage_spans` ignores code fences; the other-repository skip accepts one
  space or one newline only; a moved published member would keep its old
  identity; no test pins the AD-before-ADR tie; the registry bound
  `^ADR-(?:000[1-9]|00[1-5][0-9]|006[01])$` and its "sixty-one identities"
  text do not follow the renumbering. The registry `schema_version` stays
  22.2.0 for this text-only `migration` edit (NO_CHANGE under ADR-0061).
- The review ran in a native child with Bash available; it is not a verified
  read-only boundary and does not count as the high-risk independent review
  route. During it a stray `git commit` started in the real checkout and was
  interrupted in its pre-commit hook (exit 130); HEAD, the index and the lock
  were unchanged.

#### Handoff

##### Promotion Receipt

PROMO-001: no REQ-0003 rule changes; the guard and exemption rules are stated in the Spec and `scripts/cutover_renumber.py`, and AD-0006 cites REQ-0003-FR-0032; the user accepted the criteria on 2026-12-02.

##### Next Owner

The user accepted the criteria on 2026-12-02, and the Task is completed; the P17 owner works the obligations above.

## 적용과 확인

### 적용 방법

The P17 owner reads the recorded obligations before running the tool.

### 확인 기준

All evidence is repository-static; rehearsal r6 ran in a removed temporary
worktree.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0276 Plan](../plan.md) |
| verifies | [SPEC-0276](../spec.md) |

### 외부 근거

The Spec lists the sources.
