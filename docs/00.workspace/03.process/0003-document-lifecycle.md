---
title: "Document Lifecycle Policy"
version: "5.2.1"
type: "workspace/process-policy"
status: "active"
owner: "platform"
updated: "2026-12-31"
artifact_id: "WS-PRC-0003"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-13"
---

# Document Lifecycle Policy

## 문서 개요

### 책임과 적용 범위

<a id="purpose-and-scope"></a>

This policy governs document promotion, blocking, supersession, retirement,
withdrawal, and historical recovery across the repository.

<a id="applies-to"></a>

A new artifact ID must be higher than every ID of its kind in the comparison
base, so it never reuses a number that is still present. The base maximum is
the only memory of earlier numbers: once the highest document of a kind has
left, its number can return, and an emptied namespace starts again at 0001
([WS-ADR-0019](../02.architecture/02.decisions/0019-package-exit-and-current-namespace-identity.md) accepts this limit).
`LIFECYCLE-IDENTITY-REUSE` checks this. The final cutover finished on
2026-12-12 and leaves no admission path for restarting numbers. Mutable and current
documents may change only within their selected profile contract. Stage 90
evidence is not rewritten to satisfy a later profile.

- [Common Agent Governance](../../../.agents/README.md)
- [Archive Stage](../../98.archive/README.md)

The [Stage 99 registry](../../99.templates/registry.json) is the sole machine
owner for lifecycle states, directed transitions, and the internal `mutable`,
`current`, and `terminal` validation classes. Documents carry only their
profile status. This policy explains evidence obligations and does not repeat
the machine transition table.

- [Software Development Lifecycle](0001-sdlc.md)
- [Document Profile Registry](../../99.templates/registry.json)
- [Document Authoring Policy](0002-document-authoring.md)

## 내용 계약

### 본문과 규칙

#### 규범 규칙 표

<a id="rules"></a>

<a id="requirements"></a>

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| DOCLIFE-R001 | Always | A proposed status change must be one directed edge declared by the selected profile family. For a new Spec or Plan, `draft` states unreviewed intent, `in-review` is the review interval, and `approved` establishes the current authorized contract. Changed scope or contradicting evidence sends the affected contract back to `in-review`; approval is renewed against the revised target before dependent execution. `cancelled` requires a reason, actual authority and disposition of remaining criteria. Approval never asserts implementation completion, criterion acceptance, or integration. Current Spec and Plan use `draft`, `in-review`, `approved` and `cancelled`. Task owns `in-progress`, `blocked` and `completed` work. A historical comparison reads the states of its original Registry edition. | `document-lifecycle` | none |
| DOCLIFE-R002 | When a Plan is newly authored or revised for current scope | A newly authored Plan, or one revised for current scope, links the approved Spec's constraints in `Global Constraints`, an H4 of Overview > Constraints placed after that section's text, adds only execution constraints specific to the Plan, and keeps one promotion table under Promotion Map > Durable Owners. A Plan for in-progress Task work does not treat an intended promotion target as approval or completion evidence. When a Spec package is accepted as complete, the Plan's promotion table (Promotion ID, Target Owner, Acceptance, Evidence) links every durable contract to its current owner under `.agents/` governance or Stage 00 (`docs/00.workspace/`), 01, or 05, states the condition under which the promotion counts as done, and names the concrete location in that owner. If there is no durable contract, use exactly one row: `none \| none \| none \| No durable contract was introduced`. For a form implemented by the Registry, name the current rule that delegates the form to Stage 99, rather than Stage 99 itself as a separate policy owner. Neither a Task PASS nor the parent Spec's `approved` state substitutes for promotion. Do not rewrite a historical Plan to add a new record. | `markdown-profiles`, `document-lifecycle` (TASK-PROMOTION-RECEIPT) | none |
| DOCLIFE-R003 | Always | A Task carries actual work state: `draft` is proposed, `ready` means the approved inputs and execution prerequisites are assembled (it is no new approval or live-action permission), `in-progress` records started execution, and `blocked` names the obstacle and next owner. Resume requires evidence that the obstacle was resolved. `completed` requires completed work, applicable required checks, accepted criteria and durable owner handoff. `cancelled` keeps its observed results and assigns each remaining required criterion to a verified successor in the current Plan. A criterion becomes `not-required` only for a cancelled Task under a same-package cancelled Spec with actual criterion-specific scope and authorization proof. Both dispositions name the criterion, and the Task authorization references the Spec decision; a successor alone is no waiver. Active and completed Tasks cannot use that verdict. QA `NOT_APPLICABLE` describes a check without a target, not a criterion waiver. A required failure closes only by a later required PASS of the same criteria, work unit and command, or, when the operator has retired that route, by a required PASS row whose Command starts with `Route retirement:` and whose Location names earlier required PASS rows of the replacing route that together cover the same criteria; and a review failure also closes by a required PASS review row whose Command starts with `Review supersession:` and whose Location names earlier required PASS reviews of the same criteria; a receipt, a retirement or a supersession is no replacement. | `document-lifecycle` | none |
| DOCLIFE-R004 | For a newly recorded Task | For a newly recorded Task in this k8s regional adapter, the first Git version may carry an actual nonterminal `ready`, `in-progress` or `blocked` row when the current scoped user authorization and the Task's Inputs and Authority identify the owner, prerequisites and evidence of preparation, execution or obstacle. A new terminal Task is refused. Do not invent a draft-only commit to simulate an unobserved transition. Later transitions, required evidence, criterion acceptance and protected-action approval remain unchanged. This is an explicit local `shared_contract.extensions` rule, not a new WGOV-CORE 3.0.0 edition or, by itself, proof of full regional adoption. | `document-lifecycle` | none |
| DOCLIFE-R005 | When a scoped user request, actual batch review and approval are recorded | The `shared_contract.extensions` entry `Local candidate Spec/Plan direct draft-to-approved transition after actual batch review and approval` admits the direct edge for this k8s regional adapter when a scoped user request, actual batch review and approval are recorded. Ordinary new Spec and Plan creation remains draft-only, subject only to the separately defined first-record approval exception below; approval means the reviewed contract and plan are authorized, not execution completion, Task criterion acceptance. Do not create an intermediate Git state that was not observed solely to satisfy a transition reader. This local extension does not change WGOV-CORE 3.0.0 or, by itself, claim regional adoption; all later transitions retain their existing checks. | `document-lifecycle` | none |
| DOCLIFE-R006 | When a scoped request, actual batch review and user approval occurred before the first commit | The `shared_contract.extensions` entry `Local candidate Spec/Plan first-recording as approved after actual batch review and approval` admits a narrow first Git record at `approved` when a scoped request, actual batch review and user approval occurred before the first commit. The same-package Spec and Plan must be recorded together with their typed parent identities and Task link. The Task's Results table holds a separate `Independent semantic review` PASS row, which records the exact-byte checklist review by the approving owner or an optional separate reviewer, and a `Spec/Plan first-record approval` PASS receipt. Both rows identify SHA-256 hashes of the exact reviewed approved Spec and Plan bytes. The receipt names the user, trusted approval reference, review row, both document IDs, confirmed validity and no known revocation. Each row's `Input` is one JSON object: the review row has exactly `spec_sha256` and `plan_sha256`; the receipt has exactly `actor` (`user`), `approval_ref`, `review_ref`, `scope` (the Spec and Plan IDs), `reviewed_spec_sha256`, `reviewed_plan_sha256`, `validity` (`confirmed`) and `revocation` (`none`). A human confirms the approval source and scope; the local validator checks only receipt form, relationships and byte identity. This exception does not turn authoring permission or earlier QA into retroactive execution approval, Task criterion acceptance, ADR acceptance, protected-action authority or integration evidence. Do not fabricate a draft commit or remove observed Task evidence to satisfy the normal route. The shared WGOV-CORE edition and ordinary later transitions remain intact. | `document-lifecycle` | none |
| DOCLIFE-R007 | Always | Current rule documents under `.agents/`, `docs/99.templates/`, `.claude/` and `.codex/` name only the `shared_contract.version` the Stage 99 registry adopts; the registry validator refuses another edition as `REGISTRY_SHARED_EDITION_MISMATCH`. Spec packages, the archive and `CHANGELOG.md` are history and may name older editions. | `document-contract-registry` | none |
| DOCLIFE-R008 | Always | Stage 01, 02 and 03 documents have no `superseded`, `retired` or `deprecated` state and no older form. A finished Spec package leaves the tree with the README updated and its durable obligations already in current owners; it needs no `Archived Lineage` entry or `commit:path` recovery proof (WS-ADR-0019). A replaced or withdrawn document outside such a package leaves the same way but keeps the recovery proof DOCLIFE-R015 requires; the `Archived Lineage` tables were removed by the final cutover (2026-12-12) and no row is required. A successor names its predecessor in `supersedes` where the profile allows it and in Traceability. A `rejected` ADR is not current: once the manual disposition review below is satisfied, the change that records the rejection deletes it; otherwise that disposition is deferred. A temporary Stage 02 product design document holds no durable obligation: promote its durable facts to the owners named in the [Stage 02 transfer](#stage-02-transfer) table before it leaves. For a choice that is still current, those facts include why it was chosen and which alternatives were rejected and why, and any stated review condition. An implemented product ADR leaves as stated there. Permission to record a successor Task does not itself grant execution authority. Draft creation, revision, review and focused document checks may proceed within the writing scope. Drafts and QA results grant no implementation, operating or completion authority. Starting or resuming active work requires a current approved basis or a separately verified user authorization for that execution request. Record the original reference, actor, target, scope, request revision, reviewed inputs and current validity using [Approval and Safety](../04.quality/0002-approval-and-safety.md). Keep draft states intact when separately authorized work uses them as inputs. No status alone grants disposition, removal or new-execution authority. | `document-lifecycle` | none |
| DOCLIFE-R009 | Always | An SDLC stage identifies the artifact's responsibility and placement. Frontmatter status expresses the lifecycle of that artifact. Document approval, Task execution, criterion acceptance, QA result, publication, integration and archival disposition are separate claims. A Requirement's `approved`, an ADR's `accepted`, an operating document's `active`, an Incident's `resolved`, and a Postmortem's `published` retain their different role meanings; none is Task `completed`. A current Task keeps each work item's state in the core Work Items table and its result and evidence in the Lifecycle Traceability table (both under Execution Log, joined by Item; a Task recorded under the earlier header keeps the state in its Lifecycle Traceability row) and one frontmatter status marker. For one item, the marker is the human source; for multiple items, the row states are the human source, frontmatter `status` is omitted and the validators derive the summary from the rows. A multi-row Task that already carries `status` must equal the row-derived value, and earlier records are not rewritten. A table that cannot be read in the current column form yields no derived summary and fails as a missing status. The Registry owns state/result values and summary binding; the lifecycle checker reads the Git index for completion handoff. Each assigned criterion has one authored verdict in Criterion Decisions, and each factual Task evidence row records its required status and any earlier observation it resolves. A required `FAIL`, `ERROR`, `DEFER`, `NOT_RUN` or `CANCELLED` remains visible until a later matching PASS explicitly resolves its evidence ID. Unrelated PASS cannot satisfy the criterion. | `document-lifecycle` | none |
| DOCLIFE-R010 | When a document is cancelled | Nonrequired cancellation does not waive required work. A cancelled document records reason, authorization_ref and criteria_disposition. The reference leads to original approval evidence and does not authenticate it: verify the actual actor, target, action, time and revocation through the trusted approval route. Preserve all observed results, including failures, when cancelling. A resolved Incident records its actual zoned resolved_at and body evidence; a placeholder or date alone cannot establish resolution. | `document-lifecycle` | none |
| DOCLIFE-R011 | On supersession of an operations, governance, reference or evaluation document | A replacement Guide, Policy or Runbook names its predecessor artifact ID in `supersedes`. While a superseded document stays in the tree, the lifecycle checker derives its successors by ID and requires a path to an active successor of the same profile. A path rename keeps the ID relation. A disposition that removes a predecessor keeps its historical identifier. Governance, reference and evaluation domains retain their reciprocal evidence requirements in their applicable Registry edition. | `document-lifecycle` | none |
| DOCLIFE-R012 | Always | A mutable or current owner cannot disappear without replacement coverage and consumer disposition. | Semantic review | none |
| DOCLIFE-R013 | Always | These disposition rules govern repository development documents only. Service and operations data, backups, credentials, Vault records and the shared memory store keep their own owners and are never removed under them. DOCLIFE-R014 to DOCLIFE-R019 govern ordinary disposition. The final cutover reset commit and tag history on 2026-12-12 and kept no recovery copy for its removal targets; it granted no reusable exception and changes no recovery protection for other work. No current document or ordinary procedure may require history-only recovery as an input; a Git-history-only proof under DOCLIFE-R015 applies to ordinary disposition of the current history. | Semantic review | none |
| DOCLIFE-R014 | Before a current document is deleted or moved into `docs/98.archive/` | Before a current document is deleted or moved into `docs/98.archive/`, manually assess its current normative, historical, audit and recovery consumers; preservation value and access need; holds; and actual disposition authority. Record the target, basis, approval scope, disposition method and unresolved conditions in the existing Task's Inputs and Authority and Results; when `SDLC-R024` requires no Task and none exists, in the message of the commit that removes the document and in its pull request. Transfer current meaning to its canonical owner first. For Stage 01–03 documents, the current owner carries the durable obligation and no lineage entry is required; other document types use their existing relationships or disposition record. Do not impose a new table or field on every profile, or a separate Spec or permanent catalog for each simple disposition. When a completed Stage 03 package includes its own evidence-owning Task, freeze the package's consumer, hold, authority and method decision in that Task before its final source commit. The completed Spec, Plan and Task cannot each contain proof of restoring their own final committed bytes without changing those bytes. A finished package may leave the tree without a `commit:path` recovery proof or an `Archived Lineage` entry once its durable obligations are in current owners; every hold and authority condition still applies to every file in the retiring unit. After the final source commit, the frozen decision and evidence text is not reformatted, translated or normalized; a correction goes to a current document. | Semantic review | none |
| DOCLIFE-R015 | When Git-history-only disposition is chosen | For a document outside a finished Stage 03 package, choose Git-history-only disposition only after proving that the exact `commit:path` containing the bytes of the current source is reachable from the intended retained history and that a temporary restoration matches the current source byte for byte. An older Git object that loses uncommitted changes is not recovery evidence. An object reachable only through the reflog, absent from a shallow clone, or lost by squash, rebase or branch cleanup is not retained history, and its disposition is deferred. Git LFS, submodules and filters are not used here; if one is introduced, recovery covers its payload, not the pointer or gitlink. First identify the reason and consumer when original-body preservation is required. If a hold, authority, consumer transfer or applicable recovery evidence remains unresolved, defer that disposition without changing or deleting the source. Do not retrospectively rewrite completed records or rerun past dispositions under this procedure. | Semantic review | none |
| DOCLIFE-R016 | Always | Navigation READMEs carry an "active" routing constant without artifact identity or lifecycle binding. Stable reference pack anchors named README retain their IDs and publication lifecycle. | `markdown-profiles` | none |
| DOCLIFE-R017 | Always | Templates project their source profile, start no lifecycle of their own, and do not own a destination path. | `document-contract-registry` | none |
| DOCLIFE-R018 | Always | Material Stage 99 index/worktree drift fails staged validation; the staged registry is the commit claim. | `document-lifecycle` | none |
| DOCLIFE-R019 | Always | A governed document that is no longer current leaves its stage. A stage other than 01, 02 or 03 may delete it or move it into `docs/98.archive/`, directly under that directory. In ordinary disposition Git history is an optional record, never a required input. Stage 99 forms leave through Git history only, and a stage or collection index is retained in place. | `document-lifecycle` | none |
| DOCLIFE-R020 | Always | `docs/98.archive/` is a read-only record of formally deprecated durable documents that audit, security or history still needs (ISO 15489-1). It is outside the document inventory: no profile, lifecycle, link, catalog, retention, citation or migration check reads its bodies, and a body change runs only secret scanning plus the `ARCHIVE-METADATA` gate; its README keeps the existing formatting and Markdown-lint selection. Each archived Markdown record except a README, AGENTS or CLAUDE router carries `status: "deprecated"`, `archived_at` (YYYY-MM-DD), a concrete `archive_reason` and `superseded_by` (the successor artifact ID or `none`); the repository quality check refuses a record that lacks one (`ARCHIVE-METADATA`). A durable owner under `docs/00.workspace/`, `docs/05.operations/` or `.agents/` never links an archived record as a current rule (`LINK-DURABLE-EPHEMERAL`); the archive README stays linkable navigation. | `scripts/validation/archive_metadata.py`, `scripts/validate-links-and-owners.py` | `tests/test_archive_metadata.py`, `tests/test_documentation_link_boundary.py` |
| DOCLIFE-R021 | Always | A document that moves between active stages keeps no migration record. | Semantic review | none |
| DOCLIFE-R022 | When a policy document leaves its profile path | A policy document that leaves its profile path moves its registered code to `reserved_codes` in the same change, and only then may its rule IDs leave their Rules tables. The reserved list never shrinks within one baseline, so the code and its IDs are never issued again; only a user-approved change that raises the registry `policy_rule_ids.baseline` under the Q-07 contract may reset codes and rule IDs. | `document-lifecycle` | none |
| DOCLIFE-R023 | When a governed document moves to a new path | A move keeps the document when Git pairs the old and new paths, the old path's profile under the base commit's registry equals the new path's profile under the current registry, and the artifact ID is unchanged. The lifecycle comparison then reads the base document at its new path, so state, version, approval and Task evidence rules apply unchanged, and link destinations recomputed only for the move are not a body change. A registered policy code moves with its record, so DOCLIFE-R022 does not apply. A move that changes the profile or the artifact ID stays a rename and is refused. When one policy code is split between a workspace and an agent policy (SDLC-R036), each half lists its rule IDs in its registry record, each rule ID has one owner, and the new half continues the original policy for the comparison. A move never re-issues a document or rule ID and never rewrites historical bodies. | `document-lifecycle` | none |
| DOCLIFE-R024 | Before a non-current document leaves its stage | Archive and disposal are distinct. Only a formally deprecated durable owner that audit, security or history still needs moves to `docs/98.archive/` with its archive metadata. A finished product design under `docs/02.architecture/`, a finished Spec package under `docs/03.specs/` and a one-use `.workspace/` artifact are disposed of, not archived, once their durable knowledge is in a current owner, so redundant, obsolete and trivial records do not accumulate. A durable owner never links a product design under `docs/02.architecture/` (`LINK-DURABLE-EPHEMERAL`). The final cutover (2026-12-12) left `docs/98.archive/` with its README only; any formally deprecated durable record placed there afterward follows DOCLIFE-R020. | `scripts/validate-links-and-owners.py` | `tests/test_documentation_link_boundary.py` |

| Rule ID | Level | Status |
| --- | --- | --- |
| DOCLIFE-R001 to DOCLIFE-R024 | required | active |
| DOCLIFE-R025 | required | retired; none |

- `DOCLIFE-R008`

  For a changed executable Task, unchanged approved Spec and Plan bytes may
  carry the existing basis. Changed reviewed inputs, draft parents or a draft
  Requirement cited as a normative execution basis need the separately verified
  authorization. A writing check recorded as PASS does not activate a Task.
  In the existing Results table, `Scoped execution approval` records one JSON
  input with `actor`, `approval_ref`, `scope` (Spec, Plan, Task IDs in that order),
  `reviewed_spec_sha256`, `reviewed_plan_sha256`, `request_revision`, `validity`
  and `revocation`. The revision is the SHA-256 of UTF-8 Python JSON with
  `ensure_ascii=False` and default separators, containing the exact text under
  the Task's Scope heading, ordered work rows projected to `ID`,
  `Upstream criterion`, `Work item` and `Owner`, and sorted pairs of draft
  normative Requirement paths for those criteria and their text SHA-256 values.
  The latest receipt must match the current inputs and attest `user`, `confirmed`,
  `none` and PASS for the receipt check. Append a new record on withdrawal or
  reauthorization in chronological order. Recording a withdrawal without
  changing work state or scope does not resume that work. The checker verifies
  the receipt structure and input binding.
  The operator verifies the original approval and current revocation before
  executing or resuming. A receipt never supplies criterion acceptance.

<a id="stage-02-transfer"></a>

**Stage 02 transfer**

`DOCLIFE-R024`

`docs/02.architecture/` holds only design that is not implemented yet;
`docs/00.workspace/02.architecture/` holds only the structure that exists. The code
and settings decide what is implemented, not the status of a document. A product ADR
whose decision is implemented stays in Stage 02 only until this transfer is finished.

**When.** Transfer before the work that implements the design completes. Of a partly
implemented design, move the implemented part and keep the rest, an accepted clause
that is not implemented included. A withdrawn design is not moved; a rejected choice
that is likely to return is kept at the owner that the table names for its decision.

| Content of a Stage 02 document | Owner it moves to |
| --- | --- |
| Components, boundaries, dependencies, main flows, constraints and owners | [WS-AD-0005](../02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) |
| Invariants, trust boundaries, handling of an external failure or refusal, the source of record, accepted risk | WS-AD-0005 |
| How the structure meets a quality target | WS-AD-0005; the target itself stays in its [Requirement](../../01.requirements/README.md) |
| A control that operators or many files rely on, with its reason, rejected alternatives and any stated review condition | The policy that owns the control, in [Stage 05](../../05.operations/02.policies/README.md) or this stage |
| Any other decision in force, with its reason, rejected alternatives and any stated review condition | One row in WS-AD-0005, or a WS-ADR when it is hard to reverse, binds several components, guards a trust boundary or has interlocking parts |
| Promised behavior, interfaces and data formats | The Requirement or a durable contract file, never one inside a Spec package |
| Requirements that the structure answers | The Lifecycle Traceability table of WS-AD-0005 |
| Procedures and checks; configured values and versions | The [Stage 05 Runbook](../../05.operations/03.runbooks/README.md); the manifest or value file |
| Review history, replaced text | Not moved; Git history keeps it |

Move a statement only when it matches the implementation, constrains a later change and
is not already in a current document; a reason or a rejected alternative needs only the last two.
Resolve a statement that disagrees with the implementation under `SDLC-R034` before its source leaves.
Write it anew for its owner and keep each fact in one place. A changed artifact ID or
profile is no file move under `DOCLIFE-R023`.

**Order.** List the content by the table, compare each statement with the
implementation, write it at its owner, correct the consumers (checks that read the
design first), have a person or a separate agent that did not write it compare source and result, delete the source and
record its path, commit and what was not moved. One pull request is the normal case.
With many consumers, split it: move the meaning and name the current owner at the top of
the source; correct the consumers; delete and record. The split is one logical change, and the
new owner governs from its first part on, so the comparison comes before that part merges. Remove a
clause from a remaining ADR only after the comparison and with the operator's approval, and record its
`commit:path` as for a deleted source. An ADR moves together with its implemented
amendments; an unimplemented one stays and names the new owner of the decision it amends. The operator approves each deletion by ID.

Historical records (Incidents, Postmortems, completed Spec and Task evidence, the archive
and `CHANGELOG.md`) keep an old ID unchanged, so the record of the transfer names the `commit:path` beside each ID. A successor inside Stage 02 keeps the
predecessor ID in `supersedes` and Traceability. The review of `DOCLIFE-R014` and the
recovery proof of `DOCLIFE-R015` apply to every Stage 02 document that leaves.

#### 상태 전이 및 승인 절차

The decision for a document that is no longer current follows `DOCLIFE-R014`, `DOCLIFE-R015`, `DOCLIFE-R020` and `DOCLIFE-R024`. Only a formally deprecated durable owner that audit, security or history still needs is archived, and never one from Stage 01, 02 or 03 (`DOCLIFE-R019`). A Git-history-only disposition also needs the recovery proof of `DOCLIFE-R015`.

<!-- DIAGRAM:START id="document-disposition-decision" type="process"
mermaid:
flowchart LR
  OLD["Not current<br/>Document"]
  REVIEW["Manual review<br/>Holds, authority"]
  CLEAR{"All points<br/>resolved?"}
  MOVE["Move the meaning<br/>To its owner"]
  DEFER["Defer<br/>Keep the document"]
  NEED{"Durable owner<br/>still needed, not<br/>Stage 01 to 03?"}
  DISPOSE["Dispose<br/>Git-only needs<br/>recovery proof"]
  ARCHIVE["Archive<br/>docs/98.archive"]
  OLD ==> REVIEW
  REVIEW ==> CLEAR
  CLEAR ==>|"Yes"| MOVE
  CLEAR ==>|"No"| DEFER
  MOVE ==> NEED
  NEED ==>|"Yes"| ARCHIVE
  NEED ==>|"No"| DISPOSE
-->

![A document that is no longer current gets a manual review; unresolved conditions defer it, otherwise its current meaning moves to an owner; a formally deprecated durable owner outside Stages 01 to 03 that is still needed is archived with metadata, and any other document is disposed of, with recovery proof when only Git history keeps it](../02.architecture/03.diagrams/document-disposition-decision.svg)

<!-- DIAGRAM:END -->

Lifecycle validators use bounded regular-file reads, strict UTF-8, explicit
subprocess timeouts, and stage-zero Git bytes. Illegal edges, incomplete
reciprocal links, oversize or undecodable authority input, and material staged
drift are failures. In `staged` mode `LIFECYCLE-PACKAGE-EXIT` refuses a Stage
03 package exit in the wrong shape among the package's Markdown files: an
unfinished package, part of a package, or a Spec or Plan edit in a
package whose Tasks are all terminal (WS-ADR-0011). The README update in the
same commit is an exit condition checked in review, not by a validator. `LIFECYCLE-IDENTITY-REUSE`
checks the identity rule stated [above](#applies-to).
Holds, consumers and authority stay manual. Review this policy
whenever the registry lifecycle catalog changes.

#### 예외 처리 및 만료 규칙

Exception and escalation conditions are stated under [Requirements](#requirements).

**Approval and Review**

Approval and review conditions are stated under [Requirements](#requirements).

The lifecycle validators do not decide holds, consumers or authority, which stay manual. A placeholder or date alone cannot establish resolution, and the manual disposition review of a document's normative, historical, audit and recovery value is not performed by a validator.
