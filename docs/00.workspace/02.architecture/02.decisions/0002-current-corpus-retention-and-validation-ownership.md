---
title: "Current Corpus Retention and Validation Ownership"
version: "2.0.5"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-30"
artifact_id: "WS-ADR-0002"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0002: Current Corpus Retention and Validation Ownership

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This accepted decision reduces the current document and validation control
planes to one owner per responsibility. It retains only current, distinct
authority in the active corpus; moves validation routing out of human
governance; removes execution-instance rosters and mutable branch identity
from permanent contracts; and makes Git the default terminal-history owner.

This decision is the successor to five former decisions (removed from the tree). It also makes exactly two scoped
amendments to WS-ADR-0001: validator tests and fixtures remain under top-level
`tests/` rather than `validation/tests/`, and module review follows
responsibility and risk rather than a mandatory above-800-line exception.
These are scoped normative amendments, not an ADR lifecycle supersession:
WS-ADR-0001 remains accepted and authoritative in every other respect.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The current repository expresses overlapping lifecycle and validation rules
through Stage 00 contracts, the Stage 99 document registry, program and
standalone execution rosters, validators, fixtures, workflow jobs, approval
sentence matchers, corpus counts, and branch-relative SHA evidence. A change
to one current document can therefore require unrelated registry, fixture,
digest, and gate updates even when no behavioral contract changed.

This overlap also obscures authority. Human governance and an executable
validation-surface registry share Stage 00; the document registry contains
point-in-time work-package relations; and terminal bodies are copied into
Stage 98 even though Git already preserves them. Existing validators can pass
while these structural ownership conflicts remain, so a green aggregate is
not by itself evidence that the control plane is coherent.

##### 결정 범위

[WS-ADR-0001](./0001-authority-first-sdlc-and-agent-governance-convergence.md)
already establishes authority-first convergence, a minimal active topology,
consumer-first deletion, bounded validation, and Git-backed recovery. This
decision applies those principles to the current corpus and validation
routing.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| One current owner per responsibility | Changes no longer fan out across rosters, approval maps, fixtures and digest ledgers; routing state leaves the policy prose | All consumers of the validation registry move atomically; package-local authority depends on reciprocal links; remote-dependent deletion stays deferred | **Chosen** |
| Keep execution rosters in the document registry | Not recorded | Each Spec activation becomes a registry schema concern | Profiles and work packages change at different rates |
| Copy the validation contract into `scripts/validation/` | Not recorded | Not recorded | A copied registry creates two routing authorities |
| Keep validation routing in Stage 00 | Not recorded | Obscures authority; mixes routing state with policy prose | Stage 00 is the human governance boundary |
| Preserve every terminal body or old path in Stage 98 | Not recorded | Larger corpus and redirect complexity | Git provides the full body |
| Pin the working branch and corpus | Not recorded | Normal edits fail for historical reasons | Sealed recovery objects and dependency pins serve reproducibility |

##### 대안 설명

**Keep execution rosters in the Stage 99 document registry**

Rejected because document profiles and current work-package instances change
at different rates. Combining them turns each Spec activation, approval
wording change, and terminal cleanup into a registry schema concern.

**Copy the Stage 00 validation contract into `scripts/validation/`**

Rejected because a copied registry creates two current routing authorities.
The source contract, schema, consumers, and validation move as one unit.

**Keep validation routing in Stage 00**

Rejected because Stage 00 is the human governance boundary. Executable
selection and CI routing belong beside the scripts that implement them.

**Preserve every terminal body or old path in Stage 98**

Rejected because Git already provides the full body and most old paths have no
immutable consumer. A record without a required lookup purpose increases
current corpus and redirect complexity without improving recovery.

**Pin the working branch and current corpus for reproducibility**

Rejected because mutable branch and corpus identities make normal edits fail
for historical rather than semantic reasons. Reproducibility is served by
sealed recovery objects and external dependency pins at the boundary where
byte identity is meaningful.

##### 비교와 배제 근거

Copying the registry gives routing two owners, and archive copies or pins keep history
as current state. Rosters and routing would sit with an owner that changes at another
rate or has another purpose. One owner per responsibility avoids each of these.

#### 선택과 근거

##### 결정 내용

**One current owner per responsibility**

The terminal ownership map is:

| Responsibility | Terminal owner | Boundary |
| --- | --- | --- |
| Architecture and long-lived governance decisions | Accepted ADRs | Stage 00 explains the approved model but does not create a parallel decision contract. |
| Document profiles, frontmatter, lifecycle domains, and document relations | `docs/99.templates/registry.json` | The registry describes document kinds and normalized lifecycle rules, not current execution instances. |
| Validation selection, routing, command arguments, and CI projection | `scripts/validation/registry.json` | The existing Stage 00 validation-surfaces contract and schema move atomically to this path and are reused rather than copied. |
| Agent role, permission, skill, and handoff topology | `.agents/roles/registry.json` | Provider projections consume this registry and do not redefine shared authority. |
| Terminal execution and content history | Git | Stage 98 is unvalidated and outside the corpus ([WS-ADR-0008](./0008-unvalidated-archive.md)), not an active-document dependency or recovery control plane. |

Stage 00 remains a human-readable governance stage. Executable contracts
under Stage 00 move to their machine-owner path or are retired after every
consumer has moved. The validation registry move includes its schema,
consumers, tests, and diagnostics in one transition; the old path is removed
in that same change and is not retained as a redirect or body copy.

**Current corpus retention**

A current document remains tracked only when it has a distinct current owner,
an active consumer, or a decision-log obligation. Conflicting predecessors,
duplicate-purpose documents, legacy compatibility forms, and completed work
packages leave the current corpus after lifecycle normalization, consumer-zero
proof, and Git recovery proof. Accepted work-system ADRs remain in
`00.workspace/02.architecture/` because the decision log itself is their
durable purpose. A product ADR or Architecture Description in Stage 02 is
transient design for the change in progress: once the change is complete, a
meaning that must stay true is promoted to its durable owner (Stage 05 for an
operating fact) and the Stage 02 file is retired by its own change. A superseded or withdrawn ADR is deleted in the same change once manual
disposition review (`DOCLIFE-R014`/`R015`) is satisfied, and the successor names
it in `supersedes` and Traceability; Archived Lineage tables were retired by
[WS-ADR-0019](./0019-package-exit-and-current-namespace-identity.md).

Historical status does not exempt a document from current governance. A
historical body that is not a decision record and has no current consumer is
removed rather than kept as a current rule source. A current index reports
semantic ownership and lifecycle; exact document, script, fixture, negative
case, role, adapter, or entrypoint counts are observations, not policy.

Current documents under Stages 00, 01, 02, 03, 05, and 90 neither cite nor
cross-link Stage 98 records. They link to a current semantic owner when one
exists and state the needed meaning directly; a current document is
understood without Git history or an archive path. Stage 98 is unvalidated, and its material never becomes a
prerequisite for understanding or validating the current corpus.

**Package-local execution authority**

The lifecycle-domain definitions are normalized as a top-level
`lifecycle_domains` registry section. `programLineage.programs`,
`referenceCurrentPacks`, and `standaloneExecutions` are removed from the
current document-contract control plane. Permanent registries do not enumerate
current Spec instances, exact approval sentences, active Task paths, or fixed
relation counts.

A directly human-approved Spec may proceed without a fabricated Requirement
or Architecture Description owner when the Spec records the approval boundary
and its Plan and Task records link reciprocally to that Spec. The approval is a
semantic fact, not an exact prose token. Delegated work records the parent and
delegate relationship in the affected Spec, Plan, and Task packages. Package
lifecycle rules and per-package execution constraints remain enforceable
without a repository-wide instance roster.

A delegated execution component is package-local: its Plan and Task link only
to each other and their own Spec for execution ownership. The child Spec and
its accepting parent Spec link reciprocally, and an accepted ADR authorizes the
delegation. The ownership gate admits that component only when those relations
are closed, lifecycle states agree, one parent acceptance package is
unambiguous, and no second standalone child row exists. Missing reciprocity,
an unaccepted decision, multiple candidate parents, cross-package Plan/Task
execution links, or duplicate roster authority fail closed.

These instance and roster clauses bar a copy of instance state and a competing
progress ledger of execution state. The work residue ledger of
[WS-ADR-0014](./0014-work-residue-ledger-amendment.md) holds residue pointers
only, never instance state, and is not one.

Router `README.md` files carry a governed identity-free envelope (`status: active`
as a routing constant, no `artifact_id` or lifecycle binding) as amended by
[WS-ADR-0003](./0003-common-document-contract-v9.md), while Stage 03 packages
carry no package-level `README.md` (`AUTHOR-R010`). Router creation and
updates are governed by the Markdown profile plus link and owner checks; they
are not lifecycle state-transition events, and no archive record is created
solely to admit navigation.

**Validation ownership and evidence**

The validation registry owns only the executable routing graph: responsibility
domain, canonical command, selection criteria, arguments, CI consumer, and
transition alias while one is necessary. A Task and its reviewable diff own
point-in-time disposition evidence. Independent tests and fixtures own
behavioral examples for the rule they test; they do not restate the repository
inventory. Their physical owner is the top-level `tests/` and
`tests/fixtures/` surface, while their semantic grouping and case selection
follow the responsible production module and independent failure families. No
exact path subdivision or case count is itself a governance invariant.

Aggregate runners and compatibility wrappers contain no rule semantics.
Obsolete wrappers are deleted after consumer-zero proof and a unique canonical
diagnostic exists. Validation remains fail-closed for bounded input, strict
UTF-8, subprocess timeouts, index/worktree drift, missing current executable
references, and unresolved transition aliases. A missing executable cannot be
treated as current merely because an active Spec proposes it.

Executable-reference ownership distinguishes four source states. Current
execution surfaces require a tracked regular target. A non-terminal Stage 03
package is a proposal and does not claim that its future path exists. Terminal
documents and Stage 90 evidence use reachable Git as the default recovery
owner. Stage 98 is unvalidated ([WS-ADR-0008](./0008-unvalidated-archive.md)) and is
never turned back into a current-path requirement. Executable extensions come from the
registry-owned argv graph rather than a single hard-coded extension.

Required hosted check names remain stable until authorized evidence confirms
that external branch-protection consumers can migrate safely. Internal job
steps and local routing may simplify without claiming that external settings
have changed.

**SHA and terminal-history boundary**

SHA identity is retained only for an external immutable dependency or sealed
recovery evidence. Third-party CI action pins and a reachable Git object used
to recover a deleted path are valid uses. A working branch, baseline branch,
current HEAD, ordinary document, validator, registry, template, line number,
or corpus snapshot must not be pinned as permanent current policy.

Git is the default full-body archive. Stage 98 is outside document-inventory
body validation ([WS-ADR-0008](./0008-unvalidated-archive.md)): only secret
scanning and `ARCHIVE-METADATA` (`DOCLIFE-R020`) apply to archived durable
records, and it holds no generated prior-body clone or redirect chain. Routine move, merge, supersession, and deletion rely on Git and
current links without generating one archival record per source document.

##### 권한과 효력

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under 결정 내용.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| N/A — five former decisions on instance rosters and validation routing; Git history keeps it | Supersedes their current instance-roster and validation-routing authority; scoped amendment, not lifecycle supersession, of the two identified WS-ADR-0001 validation-layout clauses | N/A — no current Spec package |
| [WS-ADR-0001](./0001-authority-first-sdlc-and-agent-governance-convergence.md) | Preserves WS-ADR-0001 as accepted while applying the reciprocal two-clause scoped amendment | N/A — no current Spec package |

#### 결정의 결과

##### 영향

**Explicit Non-goals**

- Changing the terminal stage topology, four-digit identity, consumer-first
  migration, or fail-closed recovery principles accepted by WS-ADR-0001.
- Changing live infrastructure, hosted branch protection, remote refs,
  credentials, provider accounts, or deployment state.
- Rewriting Git history.
- Treating every old path as an immutable historical link.
- Defining a permanent validator, fixture, file-size, command, or document
  count.
- Amending WS-ADR-0001 beyond the validator-test location and mandatory 800-line
  exception clauses identified by this decision.

**Positive**

- Each rule has one normative or executable owner, so changes no longer fan
  out across unrelated rosters, approval maps, fixtures, and digest ledgers.
- Stage 00 becomes easier for humans and agents to interpret because machine
  routing state is no longer mixed with policy prose.
- Current-document edits use semantic validation instead of mutable branch
  identity and exact-count rebaselines.
- Git recovery and Stage 98 isolation eliminate tracked full-body archive
  duplication and prevent historical records from becoming current control
  dependencies.

**Costs and trade-offs**

- The validation registry move must update all consumers atomically; a copied
  successor and compatibility redirect would create two current owners.
- Package-local execution authority depends on reciprocal links and lifecycle
  validation.
- Lifecycle validation does not treat frontmatter-free navigation projections
  as proof-backed events and fails closed for registry-classified authored
  lifecycle documents.
- Current green validators need focused ownership tests because their existing
  pass result does not detect every duplicated control plane.
- Remote durability for a recovery object cannot be inferred from a local
  branch. Deletion dependent on remote ancestry remains deferred until an
  authorized remote check proves it.

##### 후속 조치

No follow-up work or re-review condition is recorded in this decision; the work it excludes is listed under Explicit Non-goals in 영향.

## 관계와 출처

### 관련 문서

This ADR supersedes the current lineage and routing control-plane decisions of
five former decisions (retired from the tree; Git history retains them, and
Archived Lineage tables were removed at P17 under
[WS-ADR-0019](./0019-package-exit-and-current-namespace-identity.md)).
The agent topology owner is `.agents/roles/registry.json`.

[WS-ADR-0001](./0001-authority-first-sdlc-and-agent-governance-convergence.md)
remains the accepted topology and convergence authority. WS-ADR-0002 governs only
WS-ADR-0001's physical `validation/tests/` co-location requirement and mandatory
reviewed exception above 800 lines; those clauses become top-level independent
tests and responsibility/risk-based module review. WS-ADR-0001 keeps status
`accepted`, and no other WS-ADR-0001 clause is amended. This ADR preserves
WS-ADR-0001's single-owner, minimal-current-corpus, consumer-first deletion,
immutable external dependency and Git-recovery principles while defining the
narrower validation-routing and execution-instance boundaries.

- **Requirement**: [REQ-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md) — REQ-0003-FR-0010, REQ-0003-FR-0012, REQ-0003-FR-0015, REQ-0003-FR-0016, REQ-0003-FR-0020, REQ-0003-FR-0024
