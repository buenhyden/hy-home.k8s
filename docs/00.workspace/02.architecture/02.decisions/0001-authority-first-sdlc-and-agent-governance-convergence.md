---
title: "Authority-First SDLC and Agent Governance Convergence"
version: "2.0.6"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "WS-ADR-0001"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0001: Authority-First SDLC and Agent Governance Convergence

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This accepted decision establishes the terminal ownership model for SDLC
documents, Spec-driven execution, operations, references, Archive evidence,
templates, scripts, and AI-agent governance. It selects **authority-first
incremental convergence**: establish one canonical authority for a concern,
migrate its consumers, remove touched duplication in the same work package,
and then delete obsolete owners with bounded recovery evidence.

The decision keeps the approved four-digit identity and lowercase Incident
grammar, work-unit co-location, transition fail-closed behavior, and explicit
Git recovery. It replaces conflicting document-family, Archive-census,
provider-cardinality, script-census, and mutable-SHA designs in its accepted
predecessors.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The repository has repeatedly encoded the same policy in prose, registries,
templates, validators, aggregate shell blocks, fixtures, current-document
digests, and historical snapshots. Those controls made earlier migrations
auditable, but many transition contracts became permanent current owners.
This produced conflicting terminal shapes, large mutation matrices, exact
corpus counts, and branch-relative SHA pins that require validator changes for
ordinary current-document edits.

[ISO/IEC/IEEE 29148](https://www.iso.org/standard/72089.html),
[ISO/IEC/IEEE 42010](https://www.iso.org/standard/74393.html), and
[ISO/IEC/IEEE 15289](https://www.iso.org/standard/74909.html) distinguish
requirements, architecture descriptions, decisions, and lifecycle information
items while allowing organization-appropriate packaging. GitHub Spec Kit
co-locates Spec, Plan, and Tasks; OpenSpec treats change artifacts as enabling
workflow rather than permanent gate accumulation. AWS ADR guidance keeps
accepted and superseded decisions in a linked decision log. Google SRE
separates incident response facts from blameless postmortem learning. Git
history provides recoverable prior content while reachable objects exist.
OpenAI and Anthropic document different native project instruction and
subagent surfaces.

Those sources support the separation of responsibilities below. They do not
mandate the exact local paths, IDs, status labels, or work-package order; those
are repository governance decisions.

##### 결정 범위

The active corpus also retains separate PRD, SRS, and Interface forms for a
small workspace; prefixed architecture and reference paths; one monolithic
`tasks.md`; optional Stage 03 design/test families; provider-specific agent
policy copies; a four-surface agent harness including Gemini and Antigravity;
and an Archive that mirrors full historical bodies. These surfaces overlap in
purpose and disagree with the final user-approved ownership boundaries.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Authority-first convergence on one canonical owner per concern | Each concern has one human owner, one machine owner where needed and one validator; ordinary edits need no count rebaseline | Compatibility wrappers and reviewed aliases stay until all consumers move; several independently green commits; provider breadth is reduced | **Chosen** |
| Keep the current taxonomy with more transition exceptions | Not recorded | Every ordinary change re-authorizes old transitions | Keeps duplicated owners |
| One repository-wide mechanical rewrite | Not recorded | Recovery evidence would lag deletions | Partial states would be unreviewable |
| Keep four provider surfaces with Gemini/Antigravity marked dormant | Not recorded | Tracked adapters, fixtures and gates remain maintenance obligations | The upkeep stays even without runtime support |
| Preserve full-body Archive records and exact corpus counts | Not recorded | Count pins are mutable current state | Git already stores the prior bodies |
| Merge Spec, Plan and Tasks into one file | Not recorded | Not recorded | Behavior, strategy and evidence have different lifecycles and reviews |

##### 대안 설명

**Preserve the current taxonomy and add more transition exceptions**

Rejected because it keeps duplicated PRD/SRS/Interface, provider, Archive,
fixture, and validator owners and makes every ordinary change re-authorize old
transitions.

**Perform one repository-wide mechanical rewrite**

Rejected because partial states would be unreviewable and recovery evidence
would lag deletions.

**Keep four provider surfaces but mark Gemini/Antigravity dormant**

Rejected because tracked adapters, contracts, fixtures, and gates remain
current maintenance obligations even when runtime support is absent. Antigravity
is instead supported as the third provider and gets a native surface only when
it is implemented.

**Preserve full-body Archive records and exact corpus counts**

Rejected because Git already stores the prior bodies, count pins are mutable
current state, and the extra copies do not improve recovery once a reachable
commit and bounded mapping are proven.

**Merge Spec, Plan, and Tasks into one file**

Rejected because behavior, implementation strategy, and execution evidence
have different lifecycle and review responsibilities even when co-located.

##### 비교와 배제 근거

The problem is several owners for one concern. Exceptions, dormant surfaces and copies
keep them, and a single rewrite cannot be reviewed. Converging one concern at a time
removes the duplicates in reviewable steps.

#### 선택과 근거

##### 결정 내용

**Authority-first convergence**

For each concern, implementation proceeds in this order:

1. approve the human design and identify its canonical machine owner;
2. add the terminal schema, semantic contract, and a focused failing test;
3. migrate current content and all consumers atomically;
4. remove duplicate prose, gate logic, fixtures, and mutable digest pins
   touched by the work package;
5. prove consumer-zero and Git recovery before deleting the old owner;
6. close the complete ownership graph before declaring the repository
   converged.

**Terminal document topology and ownership**

- Stage 00 (`docs/00.workspace/`) contains workspace governance shared by people
  and agents (W layer, `SDLC-R036`), the workspace work-system ADs
  (`WS-AD-0001`~`0004`), the implemented local k3d GitOps platform baseline AD
  (`WS-AD-0005`), and workspace ADRs (`WS-ADR-*`). Common agent execution
  policy, roles and skills live under `.agents/governance/`, `.agents/roles/`
  and `.agents/skills/`.
- Stage 01 contains one flat `####-<slug>.md` Requirement Package per durable,
  solution-independent requirement set. It replaces separate PRD, SRS, and
  human Interface Requirement documents.
- Stage 02 (`docs/02.architecture/`) contains numbered
  `01.descriptions/####-<slug>.md` (`PROD-AD-####`) for transient product design
  and `02.decisions/####-<slug>.md` (`PROD-ADR-####`) for product platform
  decisions; the workspace counterpart is `00.workspace/02.architecture/`
  (`WS-AD-####`, `WS-ADR-####`). The retired `02.architecture/requirements/`
  route has no active owner and is not restored.
- Stage 03 packages contain `spec.md`, `plan.md`, and append-only
  `01.tasks/tsk-####-<slug>.md` records (no package-level `README.md`, per
  `AUTHOR-R010`). There is no permanent `design.md`, `tests.md`,
  `agent-design.md`, `data-model.md`, or monolithic `tasks.md` family.
- Stage 05 contains Guide, Policy, Runbook, Incident, and Postmortem families.
  There is no local Release family; deployments use Spec Tasks or Runbooks and
  publication uses Git tags and GitHub Releases.
- Stage 90 contains only Research, Audit, and Data packages, with learning
  material routed to a Stage 05 Guide or Research. References cannot override
  active policy.
- Stage 98 (`docs/98.archive/`) is outside the document inventory for body
  validation, keeps its `README.md` and formally deprecated durable records
  directly under that directory with mandatory `ARCHIVE-METADATA` and secret
  scanning (`DOCLIFE-R020`, [WS-ADR-0008](./0008-unvalidated-archive.md)).
- Stage 99 (`docs/99.templates/`) is the sole document-contract machine
  authority through `registry.json` and the schemas under `01.contracts/`; its
  templates under `02.templates/` are copyable projections, not parallel rule
  owners.

**Stable identity and lifecycle**

Numeric authored document identities use exactly four digits. Type is inferred
from the parent route, while stable frontmatter retains typed IDs. Requirement
members use complete package-scoped IDs:

```text
REQ-0001-FR-0001
REQ-0001-NFR-0001
REQ-0001-IF-0001
```

Task identity is `SPEC-<number>-TSK-<sequence>`. IDs are never reused, and gaps in a number
space are kept rather than closed by renumbering. Cross-document traceability uses full
IDs. Path numbers, parent package numbers, frontmatter IDs, and internal
member IDs must agree.

Lifecycle is profile-specific. Requirement/AD, ADR, Spec/Plan, Task,
governance/operations, Incident/Postmortem, Research/Audit/Data,
and Template/Profile each use their own transition domain
in the document registry. The document registry maps statuses to internal mutable/current/
terminal validation classes; documents do not repeat that class. Router
READMEs have no artifact identity or lifecycle. Replacement is recorded by `supersedes`
where the profile permits it; the registry has no `superseded` state, and
Archived Lineage tables were retired by [WS-ADR-0019](./0019-package-exit-and-current-namespace-identity.md)
(removed at P17 on 2026-12-12).

Dates remain in frontmatter or evidence metadata. The only path partition
exception is `04.incidents/<year>/inc-####-<slug>/` with fixed `incident.md` and
`postmortem.md` siblings.

**Spec-driven content boundary**

The Spec owns goals, observable behavior, Technical Approach, Acceptance
Contract, interfaces, and failure conditions. The Plan owns implementation
order, test strategy, risk, rollback, and recovery. Task records own execution
and evidence. Executable OpenAPI, GraphQL, and Protobuf contracts belong to the
implementing Spec Package; Stage 01 contains only solution-independent
interface requirements.

A work-system structure that stays valid moves from a removed Stage 03 design
document to a Stage 00 Architecture Description, and its important choice to a
Stage 00 ADR. A product Architecture Description or ADR in Stage 02 is
transient design material for the change in progress; a product fact that must
stay true after the change is promoted to its durable owner (`DOCLIFE-R024`) and does not
depend on a Stage 02 file for its meaning.
Tests remain with their responsible production module.

**AI-agent governance boundary**

`.agents/governance/` owns human policy and responsibilities.
`.agents/roles/registry.json`, validated by `.agents/roles/registry.schema.json`,
is the sole machine owner for role IDs, permission classes, handoff edges, and
skill references. `.agents/roles/` and `.agents/skills/` are provider-neutral
executable surfaces; governance owns skill lifecycle policy, not skill
bodies.

Claude, Codex and Antigravity are the three supported providers; the runtime
provider ID is `antigravity`, and a Gemini model name is separate metadata.
Each native surface is a thin projection holding only the metadata and
configuration its runtime requires, and none duplicates common policy.
`.claude/`, `.codex/`, and Antigravity's native surface (`.agents/hooks.json`,
`.agents/agents/`, `.agents/providers/antigravity/`) are the three tracked
provider surfaces; runtime capabilities and observations stay in each
provider's note. Gemini CLI is a different product and is not a target. Unsupported hook graphs are not kept as compatibility
policy.

Permanent static validation has three responsibilities: agent registry/schema,
provider projection/config, and semantic/permission integrity. No validator
hard-codes role or adapter cardinality. Point-in-time model/provider evidence
belongs to Stage 90 Data; execution progress and closure evidence belongs to a
Spec Task or Git. Repository-static presence never proves runtime
discovery, authentication, hosted execution, or live effectiveness.

Tracked provider configuration is secret-free. Agent tooling does not collect
or mutate user/private authentication configuration, credential paths, tokens,
or raw transcripts. Hosted CI contains no provider credentials and uses least
privilege. Authenticated canaries are explicit local/manual work and persist
only redacted, secret-free results. Checkpoint and handoff state contains only
bounded task and validation summaries. Third-party CI actions retain full
commit identity where that supply-chain identity is the security contract.

**Scripts, fixtures, gates, and byte identity**

`scripts/` stays flat with `scripts/validation/` for the registry-owned
validation graph. Independent validator tests and fixtures live under top-level
`tests/` and `tests/fixtures/`; application and infrastructure tests stay
there too. Module review follows semantic responsibility and risk, with no
mandatory size exception.

Compatibility entrypoints are temporary thin wrappers. Production validators
do not embed `--self-test`; the aggregate invokes canonical validators without
reimplementing their semantics. Fixtures contain one representative positive
per profile or contract and one independent negative per semantic family,
with bounded generated mutations for combinatorial coverage.

Historical script counts are evidence, not terminal invariants. The terminal
inventory follows the closed owner/consumer graph. All file and subprocess
input is bounded, strict UTF-8 is enforced, timeouts are explicit, and staged
commit claims read the index and reject material worktree drift.

SHA pins remain only for external supply-chain identity, sealed evidence
payloads, or Git-reachable Archive recovery objects. Current HEADs, ordinary
documents, validators, registries, templates, line numbers, and corpus counts
use semantic validation rather than byte pins.

**Archive and migration boundary**

Git is the default full-content archive. Stage 98 is outside document-inventory
body validation and enforces only secret scanning plus `ARCHIVE-METADATA` on
formally deprecated durable records ([WS-ADR-0008](./0008-unvalidated-archive.md),
`DOCLIFE-R020`); no Migration, Tombstone or recovery catalog exists, and a
document that left its stage is recovered from Git. Routine moves and merges
create no redundant full-body copies. Secret-bearing history is excluded from
ordinary preservation and follows incident handling, credential rotation, and
approved secret-removal procedure.

A superseded or withdrawn ADR is deleted in the same change once manual
disposition review (`DOCLIFE-R014`/`R015`) is satisfied; the successor names it
in `supersedes` and Traceability, and Archived Lineage tables are no longer
used ([WS-ADR-0019](./0019-package-exit-and-current-namespace-identity.md)).
Active documents link a current owner, not an archived file.
Deletion remains atomic with consumer-zero proof.

##### 권한과 효력

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under 결정 내용.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| N/A — a former decision on provider-specific shared surfaces; Git history keeps it | This decision replaces its provider-specific shared surfaces and custom-hook model while preserving its historical decision body and stable identity. | N/A — no current Spec package |
| N/A — a former decision on the metadata baseline and profile inventory; Git history keeps it | Partially supersedes its fixed metadata baseline and old profile inventory; preserves the declarative document registry as sole document machine authority. | N/A — no current Spec package |
| N/A — a former decision on full-body, per-source and Tombstone records; Git history keeps it | Supersedes mandatory full-body, one-record-per-source, and no-Tombstone clauses; preserves explicit recovery and non-authoritative history. | N/A — no current Spec package |
| N/A — a former decision on providers, the role and adapter census and the harness machine owner; Git history keeps it | Supersedes four-provider, Gemini/Antigravity, fixed 12/48, and harness-machine-owner clauses; preserves provider-native deltas, evidence classes, bounded execution, and least privilege. | N/A — no current Spec package |
| N/A — a former decision on `tasks.md`, the agent contract and the ArchiveEnvelope; Git history keeps it | Partially supersedes `tasks.md`, old agent-contract, and ArchiveEnvelope clauses; preserves Stage 03 co-location, retired Stage 04, stable Stage 05, no Release, and consumer-first migration. | N/A — no current Spec package |
| N/A — a former decision on the terminal form split, prefixed AD path and script inventory; Git history keeps it | Supersedes its terminal form split, prefixed AD path, mandatory child forms, exact Archive/census/SHA design, and fixed script inventory; preserves AD/ADR meaning, stable identity integrity, native interface contracts, consumer-zero, provenance, and recovery intent. | N/A — no current Spec package |
| N/A — a former decision on the identity family table; Git history keeps it | Partially supersedes only its old family table; preserves four-digit identity, lowercase Incident package, atomic migration, and immutable historical paths. | N/A — no current Spec package |
| [WS-ADR-0002](./0002-current-corpus-retention-and-validation-ownership.md) | Scoped amendment only: top-level independent tests/fixtures and responsibility/risk-based module review replace the two validation-layout clauses named above; WS-ADR-0001 remains accepted. | N/A — no current Spec package |

#### 결정의 결과

##### 영향

**Explicit Non-goals**

- Rewriting Git history or deleting evidence whose recovery is unproven.
- Claiming ISO, NIST, SRE, OpenAI, or Anthropic conformance from local path
  choices or repository-static checks.
- Adding a local Release document family.
- Retaining a dormant adapter that is not maintained as a supported provider, or targeting Gemini CLI, which is a different product.
- Treating exact script, role, adapter, Archive, fixture, or document counts as
  permanent policy.
- Changing live infrastructure, credentials, provider accounts, hosted
  settings, or external services.

**Positive**

- Each permanent concern has one human owner, one machine owner where needed,
  and one validator implementation.
- Requirement, architecture, change, operations, reference, and historical
  evidence purposes are explicit and smaller.
- Claude, Codex and Antigravity consume the same provider-neutral role system
  without common-policy copies.
- Ordinary current-document edits no longer require mutable SHA or corpus-count
  rebaselines.
- Git replaces tracked full-body snapshot duplication.

**Costs and trade-offs**

- Authority-first convergence temporarily preserves compatibility wrappers and
  reviewed transition aliases until all consumers move.
- Stage 01, Stage 03, agent, operations, reference, Archive, template, and
  script changes require multiple independently green commits rather than one
  mechanical rename.
- Dropping the dormant adapters and Gemini CLI reduces provider breadth
  deliberately; Antigravity is the third supported provider with its tracked
  native surface under `.agents/hooks.json`, `.agents/agents/` and
  `.agents/providers/antigravity/`.

##### 후속 조치

**Operational implications**

- Each deletion is recoverable by its own logical commit.
- Push, merge, release publication, and worktree cleanup remain explicit human
  handoff actions.

## 관계와 출처

### 관련 문서

Later accepted decisions amend parts of this topology without superseding the
whole record. [WS-ADR-0002](./0002-current-corpus-retention-and-validation-ownership.md)
amends exactly two validation-layout clauses (tests and fixtures stay under
top-level `tests/`, and module review follows responsibility and risk rather
than a mandatory above-800-line exception); every other WS-ADR-0001 clause and its
`accepted` status remain authoritative. [WS-ADR-0003](./0003-common-document-contract-v9.md)
governs the router envelope, and the agent-governance owners are
`.agents/governance/` and `.agents/roles/registry.json`.

- **Requirement**: [REQ-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md) — REQ-0003-FR-0001, REQ-0003-FR-0010, REQ-0003-FR-0012, REQ-0003-FR-0013, REQ-0003-FR-0014, REQ-0003-FR-0015, REQ-0003-FR-0020, REQ-0003-FR-0023
