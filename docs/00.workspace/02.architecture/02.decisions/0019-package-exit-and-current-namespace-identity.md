---
title: "Package Exit and Current Namespace Identity"
version: "2.0.1"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-15"
artifact_id: "WS-ADR-0019"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0019: Package Exit and Current Namespace Identity

## 문서 개요

### 목적과 독자

This ADR lets maintainers and architecture reviewers inspect the durable choice about how a finished Stage 03 package leaves the tree and how a new document identifier is checked. The chosen option and rationale remain in [Decision](#decision).

### 책임과 적용 범위

platform maintains this decision record. Its affected boundary is [Decision Scope](#decision-scope); options and consequences remain in the role payload.

## 내용 계약

### 입력과 전제

Inputs are the operator's request of 2026-12-02 that entered package prompt
C11-PREPARE-CUTOVER and its design D11, accepted WS-ADR-0010 and WS-ADR-0011,
REQ-0003-FR-0020 and REQ-0003-FR-0023, and the rules the lifecycle validator
enforces. The final cutover (P17) is a separate later change; this record
prepares its checks and performs none of it.

### 본문과 규칙

#### 현재 맥락과 결정 동인

##### Problem and Drivers

Three readers made history a required input of ordinary work:

- WS-ADR-0010 Decision 4 records a completed Stage 01–03 disposition, and the
  `commit:path` recovery proof of each retired Spec, Plan and Task file, in the
  surviving owner's Archived Lineage.
- WS-ADR-0011 Decision 1 turned part of that into a check. Its R3 refuses a
  package deletion unless a Requirement changed in the same commit names the
  package path in an Archived Lineage section.
- `LIFECYCLE-IDENTITY-REUSE` read the first column of every Archived Lineage
  table and refused any identifier a row named.

REQ-0003-FR-0023 lets an approved final-baseline allocation restart numbering,
and the final cutover keeps no lineage. Under the three readers that candidate
cannot pass: its new 0001 is a reserved number, and a removed package must be
summarized in a table the cutover deletes. The operator's request of
2026-12-02 asks for checks that read current documents, the current namespace
and live owners, while ordinary work stays protected against deleting
unfinished work and against identifier collision.

<a id="decision-scope"></a>

##### Decision Scope

In scope: the exit conditions of a finished Stage 03 package, the comparison a
new artifact identifier must pass, the one admitted restart of numbering, and
the standing of existing Archived Lineage tables. Consumers are the lifecycle
validator (`LIFECYCLE-PACKAGE-EXIT`, `LIFECYCLE-IDENTITY-REUSE` and
`--cutover-candidate`), the document lifecycle and authoring policies, the
Stage 01–03 agent rules and READMEs, REQ-0003 and WS-AD-0001.

Excluded: performing the cutover, renumbering any document, and deleting any
package or lineage table; the manual consumer, hold and authority review of
WS-ADR-0010; the recovery proof of a Git-history-only disposition outside a
finished Stage 03 package; policy codes and rule IDs, which keep their own
baseline rule; and WS-ADR-0010's first-record approval exception.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Keep permanent reservation | A number that ever named a document never names another, even after its namespace empties. | Ordinary work depends on history rows, and the approved cutover's new 0001 is refused. | Rejected: it blocks the final-baseline allocation REQ-0003-FR-0023 approves. |
| Keep lineage at package exit | One table summarizes every removed package with its recovery command. | The exit check demands a table that P17 removes, and every exit rewrites an approved Requirement. | Rejected: P17 keeps no lineage. |
| Current owners and current namespace, with one exact cutover candidate | Ordinary work needs no history input; unfinished work, partial deletion and collisions stay refused; the restart is explicit and reviewable. | A removed package has no in-tree summary, and a number above the base maximum can repeat one whose document left. | Selected by the operator's 2026-12-02 request. |

##### Considered Options

Keep permanent reservation of every identifier a lineage row names; keep the
lineage entry at package exit and change only the identity check; or check
current owners and the current namespace and admit one exact cutover
candidate.

##### Trade-offs

The benefit, cost and risk of each option are stated in the option table above.

#### 선택된 결정과 이유

<a id="decision"></a>

##### Chosen Option

This decision records boundaries implemented under the operator's separate
current authorization:

1. **Package exit without lineage.** A finished Stage 03 package leaves the
   tree in one change, with the Stage 03 README updated and its durable
   obligations already in their current owners. No Archived Lineage entry and
   no `commit:path` recovery proof is required for it; Git history keeps the
   bytes. `LIFECYCLE-PACKAGE-EXIT` keeps its other refusals in `staged` mode:
   deleting a package that is not finished at the base, deleting only some of
   a package's Markdown files, and editing the Spec or Plan of a package whose
   Tasks are all terminal. "Finished" keeps the meaning of WS-ADR-0011 Decision 2.
   Consumer, hold and authority review stay manual, and the package Task still
   freezes that decision before its final source commit.
2. **Current-namespace identity.** `LIFECYCLE-IDENTITY-REUSE` compares a new
   identifier with the comparison base only. No other base document may hold
   it, and a top-level identifier must number above every identifier of its
   kind in the base. AD and ADR stay one kind, so they keep one sequence across
   workspace and product architecture. Archived Lineage rows no longer reserve
   identifiers. Identity uniqueness and path correspondence are unchanged. In
   a staged merge, a path whose identifier equals the one the merged-in commit
   holds at that path is inherited, not new.
3. **One approved restart.** Numbering restarts only through the one-time
   cutover candidate checked by
   `validate-document-lifecycle.py --cutover-candidate`. The candidate is
   admitted only when the comparison base is the recorded snapshot, the
   deleted paths and the rename map equal the operator-approved record
   exactly, every kind is numbered continuously 1..N, no Task is active or
   deleted while active, and the work residue ledger is empty. A missing or
   malformed record, including one with a repeated key, is a refusal. A
   renumbered document is admitted only when its text equals the old text with
   the record's identifiers and paths mapped, so no other content enters under
   a new number. The record admits only the renumbered identifiers it names,
   each child identifier included, and suspends no other check. This candidate is the approved final-baseline
   allocation that REQ-0003-FR-0023 names.
4. **Lineage is optional history.** Existing Archived Lineage tables are
   history that no check reads. No disposition of a Stage 01–03 document
   requires a new row, a row grants no authority and reserves nothing, and the
   tables are removed at the final cutover (P17). Until then they stay as
   they are.

Known limit: the base maximum is the only memory of earlier numbers. A number
above it can repeat one whose document already left, and a namespace emptied
by ordinary deletion would restart at 0001. This is accepted, not checked:
package exit stays one package at a time and visible in review. The record is
operator input that the validator checks only for exact agreement with the
change: `approved_by` and `approval_ref` are not verified, the record binds the
base snapshot but not the candidate commit, and the option is never run in
hosted CI or hooks. The current AD and ADR numbers already overlap, so the
cutover renumbers both sequences together. The content mapping fails closed: it maps
identifiers case-sensitively and whole paths and path tails, so a renumbered
document that keeps an old identifier as history, carries a lowercase anchor of
one, or shares a folder tail with another rename is refused and has to be
adjusted in the candidate before the cutover.

##### Authority and Effect

The operator's request of 2026-12-02, which entered package prompt
C11-PREPARE-CUTOVER and its design D11, is the authority for this decision and
separately authorizes its implementation; the owning Task records that
authorization. This record is `proposed`, the only state the ADR profile
admits at creation, and is not execution authority by itself. The operator
accepted it on 2026-12-02 in that session, after the independent review's
findings were fixed and re-reviewed.
Implementation, static checks, merge and acceptance are separate outcomes.
Compliance is confirmed by the lifecycle validator's package-exit, identity
and cutover-candidate regressions and by the strict profile, link and
lifecycle checks on the changed documents. Those confirm the repository
contract only; they neither perform nor approve the cutover.

**Current-state clarification (2026-12-15).** This record is accepted, not
proposed. P17, the final cutover (Git history reset, document renumbering and
package exit), finished on 2026-12-12, so the cutover is a past fact and no
reusable restart exception remains: a new identifier numbers above every
identifier of its family in the comparison base, and numbering restarts
through no admission path. A02B gave the workspace (`WS-`) and product
(`PROD-`) families separate numbering from 0001, so the single AD/ADR sequence
across both areas in Decision 2 no longer holds; each family numbers
separately. The Archived Lineage tables are removed, so Decision 4's
"until then they stay" is past. The `--cutover-candidate` option named in
Decision Scope and Decision 3 is being removed from the lifecycle validator and
is no longer an admission path. Every other clause stays.

**Sources**

- [REQ-0003-FR-0020 and REQ-0003-FR-0023](../../../01.requirements/0003-workspace-agent-governance-platform.md)
  state the disposition conditions and the identity rule, including the
  approved final-baseline allocation.
- [WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md) owns
  the work-system view of terminal disposition and identity.
- The [document lifecycle policy](../../03.process/0003-document-lifecycle.md) owns
  the operative rules and the description of each check.

**Supersession**

This record amends named clauses only. Every amended ADR keeps its body and
stays accepted for all other clauses.

- [WS-ADR-0011](0011-package-exit-shape-check.md) Decision 1, R3 (a whole-package
  deletion needs a Requirement that names the path in an Archived Lineage
  section) is superseded by Decision 1 above. R1, R2 and R4 and its Decisions
  2 and 3 stay.
- [WS-ADR-0010](0010-manual-document-disposition-review.md) Decision 4's two
  lineage clauses are superseded. Recording a completed Stage 01–03
  disposition in the current semantic owner's Archived Lineage becomes
  optional, and recording each retired Spec, Plan and Task file's reachable
  source and byte comparison there is not required for a finished Stage 03
  package. Decision 3's recovery evidence no longer applies to a finished
  Stage 03 package and stays for every other Git-history-only disposition.
  Decisions 1, 2, 5, 6 and 7 and the Task-owned record of Decision 4 stay.
- [WS-ADR-0001](0001-authority-first-sdlc-and-agent-governance-convergence.md),
  [WS-ADR-0002](0002-current-corpus-retention-and-validation-ownership.md) and
  [WS-ADR-0009](0009-governance-decision-current-state-amendment.md) Decision 2
  repeat the lineage summary of a replaced or withdrawn ADR. That step reads
  through Decision 4 above: the summary is optional, while deletion in the
  same change, `supersedes` and Traceability stay. WS-ADR-0001's sentence that
  identifiers are never reused and gaps are kept remains the rule of ordinary
  work as Decision 2 checks it, with Decision 3 as its one approved exception.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [WS-ADR-0011](0011-package-exit-shape-check.md) | Supersedes only Decision 1's R3 lineage requirement; every other clause stays | N/A — a durable decision keeps no link into the temporary Spec stage; the owning Task records the change |
| [WS-ADR-0010](0010-manual-document-disposition-review.md) | Supersedes only Decision 4's Archived Lineage recording and Decision 3's recovery proof for a finished Stage 03 package; every other clause stays | N/A — a durable decision keeps no link into the temporary Spec stage; the owning Task records the change |
| [WS-ADR-0001](0001-authority-first-sdlc-and-agent-governance-convergence.md) | Narrows the replaced-ADR lineage summary to optional and reads the never-reused sentence against the current namespace; every other clause stays | N/A — a durable decision keeps no link into the temporary Spec stage; the owning Task records the change |
| [WS-ADR-0002](0002-current-corpus-retention-and-validation-ownership.md) | Narrows only the replaced-ADR lineage summary to optional; every other clause stays | N/A — a durable decision keeps no link into the temporary Spec stage; the owning Task records the change |
| [WS-ADR-0009](0009-governance-decision-current-state-amendment.md) | Narrows only Decision 2's lineage summary to optional; every other clause stays | N/A — a durable decision keeps no link into the temporary Spec stage; the owning Task records the change |

#### 긍정적·부정적 영향 및 후속 조치

##### Impacts

- **Positive:** a finished package leaves without rewriting an approved
  Requirement, identifier checks need no history, and the cutover's new 0001
  can be validated before it happens. Unfinished packages, partial deletions,
  edits to a finished package's Spec or Plan and identifier collisions stay
  refused.
- **Given up:** the in-tree summary and recovery command of a removed package,
  and permanent reservation of a number whose document left, as the known
  limit states. A reader combines the amended ADRs with this record.
- **Operational:** a removed package is found through Git history, not a
  table. No validator proves that a durable obligation reached its current
  owner; that stays review. A withdrawal still takes two commits, the
  cancellation and then the deletion.

##### Follow-up

The owning Task records implementation, checks, review, delivery and the
pending acceptance of this decision. The lifecycle and authoring policies and
the Stage 01–03 agent rules and READMEs are aligned by their owners in the
same change. P17 owns the cutover itself: the approved candidate record, the
renumbering and the removal of the lineage tables; none of it is performed
here. If the decision fails or is rejected, a corrective change restores the
lineage requirement in the validator and the policy; the existing tables are
untouched until P17, so nothing is lost before then. Verification is the
focused regressions named under Authority and Effect and an isolated rehearsal
of the candidate that shows continuous numbering and a new Spec 0001.

## 적용과 확인

### 적용 방법

Apply the four decisions when a Stage 03 package exits, when a new document identifier is issued and when the cutover candidate is prepared. Read WS-ADR-0010 and WS-ADR-0011 together with the Supersession clauses above.

### 확인 기준

Check the staged package-exit shape, the identifier comparison and the candidate record with the lifecycle validator, and report holds, consumers, authority and obligation transfer as manual review. A static pass is not acceptance of this decision.

## 관계와 출처

### 관련 문서

Follow the current upstream and downstream links in the role payload.

### 외부 근거

No external source is used. The operator's request and the cited repository documents are the basis of this decision.
