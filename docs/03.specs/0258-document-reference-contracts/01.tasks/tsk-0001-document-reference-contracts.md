---
title: "Document Reference Contracts Task"
version: "0.1.0"
type: "sdlc/task"
status: "completed"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0258-TSK-0001"
parent_ids: ["SPEC-0258-PLAN-0001"]
---

# Task: Document Reference Contracts

## 문서 개요

### 목적과 독자

This Task records the C06-CONTRACTS work and its evidence for the
[Plan](../plan.md) and [Spec](../spec.md). The operator and reviewers use it
before the merge.

### 책임과 적용 범위

WORK-001 serves AC-0001 through AC-0004. This Task owns the work state,
results and criterion decisions.

## 내용 계약

### 입력과 전제

On 2026-12-02 the operator entered prompt `prompts/k8s/C06-CONTRACTS.md` of
package `workspace_governance_precutover_3_2_0_20261201`, authorizing bounded
work, verification and commit, push, pull request and merge. Work starts at
`main@9148d481` on branch `claude/c06-contracts`.

### 본문과 규칙

#### Scope

##### Objective and Parent

WORK-001 executes the [Plan work unit](../plan.md#work-units) for the four
[Spec criteria](../spec.md#criteria).

##### Inputs and Authority

The operator's message is the scoped request reference, and EVD-001 records
the execution receipt. The design's instruction to adopt the reference
contract 1.0.0 is the adoption authority the registry binding cites. The Spec
and Plan stay `draft`; the receipt grants no formal approval or criterion
acceptance.

- **Allowed Paths**: the Plan WORK-001 write scope.
- **Forbidden Paths**: completed Task evidence; `docs/98.archive`; other
  repositories.
- **Approval Required**: none beyond the current request for ordinary Git
  delivery.
- **Static Validation**: focused regressions, registry, links, profiles,
  lifecycle, governance, Markdown lint and staged QA.
- **Live Validation**: none.
- **Secret / Vault Handling**: no secret is read or printed.
- **Rollback Plan**: revert the commit.
- **Evidence Location**: this Task's Results.

#### Execution Log

##### Work Performed

Four native children of this session changed disjoint sets in parallel:

- Child A (`a27e6b3b3cccd3e3f`) added the reference checker to the link
  parser with its registry binding, schema entry and 35 tests, and recorded
  110 line-pinned pending entries for references in Spec packages that P17
  removes.
- Child B (`ad95f3c260859cf1f`) verified the earlier core digest and the
  single `state` difference, replaced the core with the shared bytes, and
  made the binding reader take adoption only from the binding.
- Child C (`aa340c240fcd49b88`) removed 93 links from 41 durable documents
  under `docs/`.
- Child D (`ac616ffcb0cde2bb4`) removed 15 links from `.agents`, the Claude
  provider note and the GitOps and infrastructure READMEs, and removed the
  Git-history citations from the main protection record.

The parent wrote this package, set the new core digest in the binding,
removed the last forbidden links, let the Stage 03 index link its own
scaffold files, and restored relation rows that the link removal had
emptied.

##### Blockers and Decisions

No blocker is open. These decisions were taken:

- The whole `docs/02.architecture` tree is one architecture bundle, and
  `docs/README.md` is the only navigation router.
- The Stage 03 index keeps folder navigation: it links package folders and
  its own scaffold files without an anchor, never package files.
- A pending entry pins one source line, so append-only Task rows keep older
  entries valid while an edited line or a new reference fails.
- Stage 90 is reference evidence, not a durable source of the contract: a
  published research note may keep the source revision it observed, while
  its links into temporary documents are denied. Two published notes keep
  their observed-revision links unchanged.
- No SSH-only acceptance gate exists; nothing was replaced.
- Plain-text identifiers of temporary documents stay for the P17
  renumbering; the Archived Lineage requirement stays for C11.

##### Lifecycle Traceability

| Item | Upstream criterion | Result | Evidence |
| --- | --- | --- | --- |
| WORK-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | PASS | Regressions (EVD-002), tree checks (EVD-003), searches (EVD-004), native observation (EVD-005) |

#### Verification Evidence

##### Results

| Evidence ID | Criteria | Work Unit | Method | Input | Tool and Config | Command | Exit | Result | Location | Required | Resolves |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EVD-001 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | observation | {"actor":"user","approval_ref":"Current human request of 2026-12-02 in this conversation entering prompts/k8s/C06-CONTRACTS.md of package workspace_governance_precutover_3_2_0_20261201; bounded work, verification and commit/push/PR/merge","scope":["SPEC-0258","SPEC-0258-PLAN-0001","SPEC-0258-TSK-0001"],"reviewed_spec_sha256":"ae396495b620c06236caa0785bd7a08582f1d5cc2a9b8cf9cf32984572ef2e35","reviewed_plan_sha256":"c548a97682f6ca44ce301c50b311d933d59ab74bb601f7b2bd2a85254306558c","request_revision":"f9d7bbcb36c9e68e221fc283bd5c7739c957cdfd9bec91ef7d99aee2b5508602","validity":"confirmed","revocation":"none"} | Current trusted human request; request revision is the validator-defined digest of this Task's scope and work items; exact draft parent hashes | Scoped execution approval | none | PASS | Records the current execution scope only; no formal Spec or Plan approval or criterion acceptance follows | true | none |
| EVD-002 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria) | WORK-001 | automated | New regressions in `tests/test_common_document_contract.py` and `tests/test_reference_policy.py` | Pinned validation venv, `unittest` | Before the reader and checker changes, then after | 0 | PASS | Before: the core module ran 22 with 3 failures and 1 error, the reference module failed 108 subtests, the scaffold case failed twice and the Stage 90 cases failed 4 times; after: the six modules for the core, references, link boundary, README navigation, envelope and versions all pass | true | none |
| EVD-003 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | automated | Working tree | Pinned validation venv | `validate-links-and-owners.py`; `validate-document-contract-registry.py --mode strict`; `validate-markdown-profiles.py --mode strict`; `validate-document-lifecycle.py`; `validate-agent-governance.py`; `validate-work-residue-ledger.py`; `validate-affected-surfaces.py`; `ruff check scripts tests` | 0 | PASS | No reference, link, registry, profile, lifecycle, governance, ledger, surface or lint error; the link check reports `PENDING_DISPOSITION 110 references (remove_at P17)` | true | none |
| EVD-004 | [AC-0001](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | review | Working tree and the package's shared core | `sha256sum`, `cmp`, JSON comparison and `git grep` | Earlier digest against the binding; parsed difference of the two cores; byte comparison after the copy; searches for SSH or signature gates and for numeric version readers | 0 | PASS | The earlier digest `f5a36f93…` matched the binding and only `state` differed; the new core equals the shared core with digest `08972ca9…`; no SSH-only or signature acceptance gate exists; frontmatter versions are read by the exact `X.Y.Z` reader | true | none |
| EVD-005 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria) | WORK-001 | observation | Claude Code session `7ee93fb0-68d8-4fad-ac9b-8c7ce7fcb9cc` on 2026-12-01; the provider's subagent transcripts | Claude Code native Agent delegation | Four units delegated; first and last record times read from the provider's `subagents/agent-<id>.jsonl` | 0 | PASS | Children ran 20:47:32Z to 21:12:29Z, 20:47:47Z to 20:53:04Z, 20:48:05Z to 20:50:30Z and 20:48:18Z to 20:49:08Z, all four together for 50.414 s; each changed only its own set and the parent integrated them | false | none |
| EVD-006 | [AC-0003](../spec.md#criteria) | WORK-001 | review | The durable lines where PR #409 replaced a temporary link with a plain identifier, after the operator asked on 2026-12-02 to restore the lost information | `git diff 9148d481 eaf41fdf`, file reads and the link parser | Each bare product identifier on those lines gained its document title; the k3d subnet contract was restated in the incident; the SPEC-0223 Task citations in REQ-0003 and ADR-0065 now name the ledger entry's owning Task; the eight glossary policy owners link the SDLC flow or the document lifecycle policy; stage lists name their folders; `validate-links-and-owners.py` | 0 | PASS | 32 identifiers titled, two subnet statements restated, three Task citations reworded, eight owner links and four folder names restored; the link check still reports no reference error and 110 pending references; the main protection record keeps the risk statement without its first-recording Task, which is provenance only | true | none |
| EVD-007 | [AC-0001](../spec.md#criteria), [AC-0002](../spec.md#criteria), [AC-0003](../spec.md#criteria), [AC-0004](../spec.md#criteria) | WORK-001 | observation | Pull requests #409, head `fca9689b`, and #410, head `52c55d26` | GitHub Actions CI runs 46751105402 and 46754733076; GitGuardian | Hosted pull request checks | 0 | PASS | ci-summary, style-pr, label, greeting and GitGuardian passed on both | true | none |

##### Resolution Links

No row resolves another.

#### Acceptance Decision

##### Criterion Decisions

| Criterion | Intent | Acceptance | Evidence | Decision | Accepted By | Current Owner | Reassigned To |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [AC-0001](../spec.md#criteria) | accept | accepted | EVD-002, EVD-004, EVD-007 | User answer of 2026-12-02 in this session accepting the SPEC-0258 criteria | user | platform | none |
| [AC-0002](../spec.md#criteria) | accept | accepted | EVD-002, EVD-003, EVD-007 | User answer of 2026-12-02 in this session accepting the SPEC-0258 criteria | user | platform | none |
| [AC-0003](../spec.md#criteria) | accept | accepted | EVD-003, EVD-006, EVD-007 | User answer of 2026-12-02 in this session accepting the SPEC-0258 criteria | user | platform | none |
| [AC-0004](../spec.md#criteria) | accept | accepted | EVD-004, EVD-007 | User answer of 2026-12-02 in this session accepting the SPEC-0258 criteria | user | platform | none |

##### Remaining Conditions

These remain:

- The 110 pending references leave with their Spec packages at P17; C11
  checks the final candidate in phase `current` with zero forbidden
  references, and C12 reviews the pending list.
- The information-loss follow-up (EVD-006) keeps every durable statement
  readable without a temporary link; the identifiers it titled still leave
  with the P17 renumbering.
- Plain-text identifiers of temporary documents in durable files leave with
  the P17 renumbering; C11 replaces the Archived Lineage requirement and the
  reservation of earlier IDs.

#### Handoff

##### Promotion Receipt

The registry binding and the link parser carry the adopted reference
contract; the binding carries the local core adoption.

##### Next Owner

The operator accepted the four criteria on 2026-12-02. The next input is
`prompts/k8s/C07-QUALITY.md`.

## 적용과 확인

### 적용 방법

The link parser applies the contract on every document check.

### 확인 기준

EVD-005 is a native runtime observation of this Claude session; the rest is
repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [SPEC-0258 Plan](../plan.md) |
| verifies | [SPEC-0258](../spec.md) |

### 외부 근거

The Spec lists the sources.
