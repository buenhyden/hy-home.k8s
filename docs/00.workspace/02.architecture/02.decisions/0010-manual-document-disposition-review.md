---
title: "Manual Document Disposition Review"
version: "2.0.3"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-23"
artifact_id: "WS-ADR-0010"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0010: Manual Document Disposition Review

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This accepted amendment adds manual review before disposing of a current
governed document. It replaces only the no-record/no-proof disposition clause
of [WS-ADR-0008](./0008-unvalidated-archive.md), including its unconditional
Git-recovery interpretation. WS-ADR-0008 keeps every other clause, including the
unvalidated archive and its README lint exception.
The same change adds a bounded local lifecycle exception for recording a new
Spec/Plan pair as approved when its actual batch review and user approval are
already evidenced.

The request owner accepted this decision on 2026-11-10. The approval,
review and acceptance are held by Git history; no current Spec package.
This accepted decision does not by itself authorize a different disposition.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

WS-ADR-0008 removed the former archive catalog, migration records and recurring
archive validation. Its Decision permits deletion or an archive move without
a record or proof, relying on Git for recovery. WS-ADR-0008 also keeps the
archive README formatted and linted.

[REQ-0003-FR-0015 and REQ-0003-FR-0020](../../../01.requirements/0003-workspace-agent-governance-platform.md)
require consumer succession and historical recovery. The existing document
lifecycle policy already assigns disposition to the owning work and lineage
to the current document. Neither a zero count of current consumers nor a
successful static check establishes that historical consumers are satisfied,
a preservation hold is resolved, or the exact original bytes are recoverable.

A new Spec and Plan may have actual batch review and scoped user approval
before their first Git version. The default draft-only creation rule cannot
represent that already observed approval without an additional historical
version. [REQ-0003-FR-0012 and REQ-0003-FR-0027](../../../01.requirements/0003-workspace-agent-governance-platform.md)
require one machine owner and bounded lifecycle checks. The later scoped
authorization permits a contextual exception at those existing owners while
preserving the normal draft initial state and the separate meaning of Task
execution and criterion acceptance.

##### 결정 범위

The approved first change concerns current documents and future dispositions.
It does not reassess earlier removals or restore the retired archive validation
system. The architecture can add a manual decision at the existing Task and
policy owners without introducing another registry or storage service.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| A manual pre-disposition review with one policy owner | The owner records why a document can leave and that Git can recover its original bytes | Relies on scoped manual review; a bypass is not rejected automatically | **Chosen** |
| Keep unconditional Git recovery | Not recorded | No evidence for holds, historical consumers or recovery of the exact source | Rejected for the current plan |
| Restore the full archive validation system | Not recorded | Restores the cost WS-ADR-0008 deliberately removed | Deferred; the user selected policy and manual procedure first |
| Supersede WS-ADR-0008 as a whole | Not recorded | Not recorded | Its remaining decisions still apply |
| Require a draft Git version after actual batch approval | Not recorded | An intermediate version only represents an observed decision | Rejected for the narrowly authorized case |
| Allow every new Spec or Plan to start approved | Not recorded | Not recorded | Ordinary creation remains draft-only |

##### 대안 설명

- **Keep unconditional Git recovery:** rejected for the current plan because
  it provides no pre-disposition evidence for holds, historical consumers or
  recovery of the exact source.
- **Restore the full archive validation system:** deferred; the user selected
  policy and manual procedure first, and recurring archive sweeps would
  restore the cost deliberately removed by WS-ADR-0008.
- **Supersede WS-ADR-0008 as a whole document:** rejected; its remaining
  decisions still apply. A scoped amendment identifies the changed clauses
  without replacing the record.
- **Require a draft Git version even after actual batch approval:** rejected
  for the narrowly authorized case because it requires an intermediate
  version solely to represent an already observed decision.
- **Allow every new Spec or Plan to start approved:** rejected; ordinary
  creation remains draft-only, and missing pair, review, scope, byte or
  approval context cannot obtain the exception.

##### 비교와 배제 근거

Recovery alone shows nothing about holds or consumers before a document leaves, and
the full system restores a cost that was removed on purpose. A manual review gives that
evidence without the archive sweeps.

#### 선택과 근거

##### 결정 내용

1. **One policy owner.** The
   [document lifecycle policy](../../03.process/0003-document-lifecycle.md)
   owns the manual pre-disposition requirements. Authoring guidance, operating
   procedures and stage navigation refer to that owner. Existing document-type
   disposition routes remain conditional on that review.
2. **Consumer and preservation review.** Before deleting a document or moving
   it into the archive, identify its current normative consumers, its
   historical, audit and recovery consumers, preservation needs, holds and
   the valid authority for the intended action. Transfer required current
   meaning to its current owner. Zero current consumers alone is insufficient.
3. **Git-only recovery evidence.** Before choosing Git-only
   disposition, identify the exact committed source as `commit:path`, verify
   that the source commit and blob are available through a reachable Git
   reference, restore that source into an authorized temporary location, and
   compare its bytes with the original being disposed of. Uncommitted source
   differences cannot be covered by an older Git object. A missing source,
   failed recovery or byte mismatch defers that disposition.
4. **Existing evidence owners.** Record consumer and hold findings,
   disposition authority, source identity and recovery results in the owning
   Task's existing Inputs, Approval and Safety Boundaries, and Evidence
   sections for every document type. For Stage 01-03 documents, record a
   completed disposition in the current semantic owner's existing Archived
   Lineage. Other types keep their profile's existing reciprocal lifecycle or
   disposition relationships; this amendment does not require them to add an
   Archived Lineage table. A routine disposition belongs to its existing
   work item and does not require a new Spec or a separate retention ledger.
   When a completed Stage 03 package includes its own evidence-owning Task,
   freeze the package's consumer, hold, authority and method decision in that
   Task before its final source commit. After that commit and before deleting
   any package file, record the actual reachable source and temporary byte
   comparison for each retired Spec, Plan and Task file in the surviving
   requirement owner's existing Archived Lineage, linked to the Task decision.
   Recording a file's final-byte proof inside itself would change the bytes
   being proved. This owner-location rule preserves every recovery condition.
5. **Local deferral.** Missing evidence, unknown or unresolved holds,
   unsatisfied consumers, or unavailable authority defer only the affected
   disposition. Preserve the source in place, name the missing condition and
   next owner, and continue independent authorized work. The continued
   presence of a non-current source during that deferral grants it no current
   authority.
6. **Manual control.** These requirements are a human/agent procedure and
   independent review obligation. Existing validators do not enforce them or
   authenticate authority. Stage 98 remains outside document-content
   validation; existing secret checks and the README's formatting and
   Markdown lint continue. No archive-content or historical-cutover gate is
   introduced.
7. **Evidence-bound first-record approval.** The local extension
   `Local candidate Spec/Plan first-recording as approved after actual batch review and approval`
   admits only a new, correctly related Spec and Plan recorded together as
   `approved` in the same package. The Registry's ordinary `spec-plan`
   initial states remain `draft`. The contextual lifecycle reader requires
   an owning Task approval receipt that identifies the user, the trusted
   approval reference, independent batch-review evidence, the pair's scope,
   the exact reviewed Spec and Plan byte hashes, and confirmed validity with
   no revocation. The receipt format belongs to the
   [document lifecycle policy](../../03.process/0003-document-lifecycle.md),
   Stage 99 Registry and existing lifecycle consumer; this ADR does not duplicate that
   schema. Missing, mismatched or unavailable context fails closed, including
   a standalone lifecycle comparison with no receipt context. A recorded
   receipt is checked for structure, relationships and byte identity; the
   validator does not authenticate an external user or approval source.

##### 권한과 효력

The first-record exception does not widen other initial states or transitions,
alter Task PASS/completion requirements, or authorize past execution
retroactively. Earlier authoring and QA observations retain their original
scope. Criterion acceptance, ADR acceptance and protected actions each keep
their existing authority and evidence boundaries. This is a local adapter
extension, not a new shared-contract edition or proof of another repository's
adoption.

Any individual disposition still requires its own applicable authority and
evidence.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [WS-ADR-0008](./0008-unvalidated-archive.md) | Replaces only the permission to dispose of a document without a record or proof and its unconditional Git-only recovery; preserves archive exclusion and the existing disposition routes | N/A — no current Spec package |
| [WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md) | Adds the bounded local first-record Spec/Plan approval exception at the existing policy, Registry and lifecycle reader owners | N/A — no current Spec package |

#### 결정의 결과

##### 영향

**Explicit Non-goals**

- Disposing of any document by this decision itself, or restoring and
  reassessing the historical deleted corpus.
- Rewriting accepted ADRs, completed Task evidence, published research, or
  historical numbering.
- Adding a retention catalog, frozen-body store, tombstone, migration ledger,
  automated archive-disposition or archive-content gate, historical-cutover
  gate, or CI job. The scoped Spec/Plan approval receipt and its lifecycle
  validation are the only added machine contract in this change.
- Applying development-document disposition rules to service data, backups,
  credentials or the shared memory store, or changing another repository.
- Treating this accepted ADR, a static PASS or the original plan implementation
  request as permission for an unrelated destructive or external action.

- **Positive:** the current owner records why a document can leave the tree
  and demonstrates that Git can recover the intended original bytes.
- **Trade-off:** disposition still relies on scoped manual review. A bypass
  of those disposition prerequisites is not automatically rejected; its
  enforcement requires a separately designed follow-up. The separate
  first-record approval exception adds a bounded contextual reader and
  negative regressions without authenticating user authority.
- **Operational:** an unresolved hold or recovery failure retains the source
  until its next owner resolves the affected disposition. No live service or
  external publication changes are required by this amendment.

##### 후속 조치

The only follow-up recorded is the separately designed enforcement named in the Trade-off item under 영향; no further work or re-review condition is stated.

## 관계와 출처

### 관련 문서

- **Requirements:** [REQ-0003-FR-0012, REQ-0003-FR-0015, REQ-0003-FR-0020 and REQ-0003-FR-0027](../../../01.requirements/0003-workspace-agent-governance-platform.md).
- **Architecture:** [WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md).
- **Change and acceptance:** N/A — no current Spec package.
  The 2026-11-10 acceptance of `VAL-DISP-001`, `VAL-DISP-002`
  and `VAL-DISP-003` and the exact source are held by Git history;
  no current Spec package.
- **Policy and procedure:** [document lifecycle](../../03.process/0003-document-lifecycle.md)
  and [reference maintenance](../../06.maintenance/0001-reference-maintenance-runbook.md).
- **First-record approval ownership:** the
  [Stage 99 local extension](../../../99.templates/registry.json),
  [document lifecycle reader](../../../../scripts/validate-document-lifecycle.py)
  and the owning Task's actual approval and independent-review receipts;
  criterion `VAL-DISP-003` covers their agreement and failure boundaries.
