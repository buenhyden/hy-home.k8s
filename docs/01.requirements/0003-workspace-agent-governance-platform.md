---
title: "Workspace Agent and Document Governance Requirements"
version: "7.1.1"
type: "sdlc/requirement"
status: "approved"
owner: "platform"
updated: "2026-12-02"
artifact_id: "REQ-0003"
---

# Workspace Agent and Document Governance Requirements

## 문서 개요

### 목적과 독자

This requirement package lets maintainers, architects, implementers, and reviewers decide which Workspace Agent and Document Governance behaviors and acceptance conditions are required. The source problem and stakeholders are under [Overview](#overview).

### 책임과 적용 범위

platform maintains the requirement authority. Included and excluded behavior is bounded by [In Scope](#in-scope) and [Constraints and Exclusions](#constraints-and-exclusions); implementation detail belongs to downstream owners.

## 내용 계약

### 입력과 전제

Inputs and assumptions remain in the cited upstream requirements, boundaries, and payload sections.

### 본문과 규칙

#### Overview

##### Problem and Outcome

This package states the user requirements for agent execution and document governance; the operator approved it on 2026-11-05 as current requirement authority. The
[common role registry](../../.agents/roles/registry.json) owns the machine truth of roles and skills,
[Common governance](../../.agents/README.md) owns the human execution rules, and
[Stage 99](../99.templates/README.md) owns document form. Common governance and
the [validation registry](../../scripts/validation/registry.json) own current
execution and QA contracts. [WS-ADR-0004](../00.workspace/02.architecture/02.decisions/0004-common-knowledge-and-prompt-surfaces.md)
records the durable governance decisions. The earlier Spec packages are deleted.
This Requirement is not a copy of the implementation inventory, the provider roster, or a one-off migration plan.

Operators must be able to judge a task's responsibility, allowed scope, current document authority, and actual evidence depth consistently,
and to resume a reviewable change safely.

Copying policy, machine contracts, and execution history into several documents splits the boundary between current support and unfinished work.
A static declaration must not be mistaken for runtime evidence, and past program counts must not be used as current admission criteria.

##### Stakeholders

- Maintainer: manages owners without duplication and changes that can be recovered.
- Agent operator and implementer: work within the approval, stop, and handoff boundaries.
- Reviewer and quality engineer: review contracts, failure meaning, and evidence depth with their roles kept separate.

#### Scope

##### In Scope

- A worker finds the role, skill, and approval owner in the current Registry and execution policy.
- A failed task stops and resumes safely after a checkpoint without sensitive data and a bounded retry.
- A document changer hands over current consumers and preserves decision history.
- A reviewer separates local static results from external observation and links unfinished work to the next Task.

In scope: current owner boundaries, approval, document lifecycle, validation responsibility, and execution handoff.
Out of scope: new provider admission, vendoring an external role catalog, collecting secrets, live changes, or creating a Release family.
The removed shared progress ledger and the past proposal's `agentSystems`/`evidenceOwnerPolicies` are not
claimed as current implementation or restored as a new parallel registry; the work residue ledger is neither claimed as the removed ledger nor a parallel registry. FR-0025's ongoing obligations are validated at their current owners.
External execution packages and comparisons are inputs only, never authority. The review clause, generated reverse traceability and residue pointer are current rules of this document and their owners. Open obligations and resume conditions are identified by the work residue ledger, whose entry names the Task that owns each obligation; their entry count is not a completion gate for unrelated work. Final numbering, necessary successor promotion and disposition of completed packages belong to the separately scoped final cutover after the current obligations are resolved; that cutover cannot require its own Task to remain permanently open.

##### Constraints and Exclusions

The relevant owners update concrete provider/model availability and authentication evidence. A static file is not runtime discovery.
This document does not separately pin the number of roles or providers, retry constants, or validator argv.
It follows the current boundaries of [WS-ADR-0001](../00.workspace/02.architecture/02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md),
[WS-ADR-0002](../00.workspace/02.architecture/02.decisions/0002-current-corpus-retention-and-validation-ownership.md), and
[WS-ADR-0008](../00.workspace/02.architecture/02.decisions/0008-unvalidated-archive.md).
- Model availability, effort enums, CLI schemas, and authentication change. A concrete value must be proven together by the
  official source at the reference time and an observed authenticated session; inferring from names is forbidden.
- Native Claude/Codex format support is not equated with an account's actual execution permission.
- Provider credentials are not placed in GitHub-hosted CI. Authenticated provider observation is remote/live
  evidence recorded in a Task with secret-free results only.
- The Task and Git own work, validation, and handoff. Routine checkpoints and
  Task evidence exclude credentials and full transcripts. A separately scoped
  session capture route requires its own owner, retention, access and approval
  controls.
- WS-ADR-0004 and `scripts/validation/registry.json` own the current governance location and the QA/CD boundary.

###### Agent execution and approval requirements

- **Allowed Actions**: Inspect current owners, edit approved repository scope, and run non-destructive local validation.
- **Disallowed Actions**: Read secret values, invent runtime evidence, restore obsolete governance owners, or mutate external/live systems without approval.
- **Human-in-the-loop Requirement**: Obtain approval for destructive Git, external actions, provider authentication, deployment, or secret handling.
- **Evaluation Expectation**: Preserve the risk-classed checklist review and owner acceptance, stable-snapshot validation results, failure limitations, and package-local unfinished ownership with the residue pointer in the work residue ledger.

#### Requirements

##### Functional Requirements

Acceptance criteria are abbreviated `AC##` in the `Acceptance` column.

| Requirement ID | Statement | Rationale | Acceptance | Priority |
| --- | --- | --- | --- | --- |
| REQ-0003-FR-0001 | Common Agent, Skill, Rule, Hook, Workflow, checkpoint, QA, and document policy must each have one current owner per responsibility. | Serves Agent Registry, common governance prose, and Stage 99 document-contract authority planes (WS-AD-0001 Lifecycle Traceability). | AC01: the owner graph links without contradiction. | must |
| REQ-0003-FR-0002 | Provider gateways and adapters must express only native syntax and capability differences, without copying common policy. | Serves thin provider projections with native syntax isolated from shared policy (WS-AD-0001 Lifecycle Traceability). | AC03: gateways copy no common policy. | must |
| REQ-0003-FR-0003 | Skill provenance must distinguish repo-local, shared, provider-native, and explicitly requested external skills, and must not assume a missing skill is executable. | Serves skill-source provenance and unavailable-capability boundary (WS-AD-0001 Lifecycle Traceability). | AC06: Registry skill membership and paths validate. | must |
| REQ-0003-FR-0004 | Work must link to the relevant process, branch, document, QA, DevOps, CI/CD, security, and Kubernetes scope and approval owner. | Serves package-local scope and approval handoff into domain owners (WS-AD-0001 Lifecycle Traceability). | AC01: each scope axis routes to an owner. | must |
| REQ-0003-FR-0005 | The Plan/Task handoff of a repository change must record the commands run, results, limits, remaining work, and approval boundaries. | Serves Task-owned durable evidence and ignored transient checkpoint separation (WS-AD-0001 Lifecycle Traceability). | Task handoff fields carry commands, results, limits and next owner. | must |
| REQ-0003-FR-0006 | A document's purpose and form must follow its repository form owner, and an external format must not be used as a substitute authority without separate approval. | Serves repository form owner separated from external reference formats (WS-AD-0001 Lifecycle Traceability). | AC05: template and profile checks PASS. | must |
| REQ-0003-FR-0007 | Least privilege, secret non-disclosure, GitOps-first, and the explicit approval boundary for external, live, and destructive work must be preserved. | Serves common governance approval gates around secret, external, and live execution (WS-AD-0001 Lifecycle Traceability). | Registry permissions and guard checks cover the protected actions; runtime enforcement is observed separately. | must |
| REQ-0003-FR-0008 | Projection must include only currently admitted provider surfaces, and a planned or absent surface must not count as current support. | Serves registry-derived provider projection admission (WS-AD-0001 Lifecycle Traceability). | AC06: projections match the admitted Registry surfaces. | must |
| REQ-0003-FR-0009 | Provider-native metadata must be kept distinct from repository document form, and static form conformance must not be promoted to evidence of discovery, authentication, or runtime enforcement. | Serves static provider metadata versus authenticated runtime evidence (WS-AD-0001 Lifecycle Traceability). | AC08: metadata parity validates without runtime claims. | must |
| REQ-0003-FR-0010 | The machine registry of roles and skills must define semantics, projection, permission, stop, handoff, and validation responsibility within one ownership boundary. | Serves Agent Registry ownership of permission, stop and handoff semantics (WS-AD-0001 Lifecycle Traceability). | AC08: the Registry schema validates every role. | must |
| REQ-0003-FR-0011 | Repeated agent execution must provide bounded retry, a no-progress stop, safe checkpoint, compaction, and resume, and escalation; the loop contract must own the limits. | Serves loop contract as bounded retry, no-progress and resume owner (WS-AD-0001 Lifecycle Traceability). | AC09: runner limit fixtures and Task handoff. | must |
| REQ-0003-FR-0012 | A single document machine owner must define document routes, profiles, metadata, form, and lifecycle edges, and prose policy must live only with its responsibility owner. | Serves Stage 99 machine contract versus common governance authoring policy, including the bounded local first-record approval extension (WS-AD-0001 Lifecycle Traceability). | Document contract registry check PASS. | must |
| REQ-0003-FR-0013 | Each physical document form must map to exactly one profile, and its template and validator must agree. | Serves one form route per document profile with schema/template parity (WS-AD-0001 Lifecycle Traceability). | Markdown profile check PASS. | must |
| REQ-0003-FR-0014 | Requirements, Architecture, Spec/Plan/Task, operations documents, References, and READMEs must each keep their purpose and must not copy execution detail or unobserved operational evidence into higher documents. Stage 05 keeps its position, and this convergence creates no Release family. | Serves stage-specific purpose boundaries and no parallel Release family (WS-AD-0001 Lifecycle Traceability). | Profile and link checks PASS per stage. | must |
| REQ-0003-FR-0015 | Before disposing of a current document, the owner must hand over its unique current meaning and assess current, historical, audit and recovery consumers, preservation value, holds and disposition authority. Existing factual records remain intact. Unresolved conditions defer that disposition. | Serves consumer succession and accepted manual pre-disposition review; completed package evidence is in REQ-0003 Archived Lineage (WS-AD-0001 Lifecycle Traceability). | Reviewed Task evidence names each assessment and owner; link and owner checks find no orphan current consumer. | must |
| REQ-0003-FR-0016 | Affected-path, lane, and argv routing must have one machine owner. A logical check executes once per identical bytes, configuration, tool identity, scope, mode and trust; validators with distinct failure meanings remain separate, and stages select rather than duplicate those checks. | Serves local Registry dispatch, proportional selection and independent failure meanings (WS-AD-0001 Lifecycle Traceability). | Validation registry routing tests PASS. | must |
| REQ-0003-FR-0017 | Local QA covers affected purpose, unit and document content. Hosted CI checks branch and delivery metadata and, for each pull request, affected style, implementation regressions, document content and static manifest/render/schema/policy checks of the cumulative change, reported as a fail-closed aggregate under trusted configuration, read-only permissions and no secrets. Each hosted result covers only the checks it observed. Any future artifact uploader must define its purpose, inputs, trust boundary, retention budget and validation owner. Historical hosted full QA stays historical, and deployment style requires a real deployment workflow and observed run. | Serves distinct local and hosted evidence under [WS-ADR-0017](../00.workspace/02.architecture/02.decisions/0017-affected-pr-gitops-validation.md) (WS-AD-0001 Lifecycle Traceability). | AC11: each hosted check records its own input SHA, run and selected or skipped leaf outcomes. | must |
| REQ-0003-FR-0018 | Changes must be delivered as logical commits with a review proportionate to recorded risk (focused checks and author review for low risk, independent review for high risk, and owner acceptance where required), exact-index validation, required lint and format on the final local index immediately before commit, and reversible boundaries for ordinary delivery. An explicitly approved irreversible transition instead requires candidate validation, accepted scope and stop or forward-correction evidence. Review routing must apply this risk distinction without requiring a paid call or multiple reviewers for every change. Select affected purpose gates and named behavior and security unit regressions after tool and budget preflight. Retire the long local full/ci sweep and blanket unit discovery from completion, including global QA changes; an explicit audit selects bounded named checks for its purpose rather than reintroducing the sweep. | Serves exact-index logical delivery and no repeated identical leaf at later stages (WS-AD-0001 Lifecycle Traceability). | AC11: commit-time lint/format and selected checks recorded. | must |
| REQ-0003-FR-0019 | The package-local Plan/Task owns execution state and order, and must not distort the original tranche, follow-up, and succession history or copy it into a permanent central roster. Residue (unfinished, adoption and survey) must be held in the work residue ledger of [WS-ADR-0014](../00.workspace/02.architecture/02.decisions/0014-work-residue-ledger-amendment.md); the ledger and the Task Handoff rows must agree on identity, state, owner and resume condition; and Markdown-only residue, JSON-only completion and a terminal entry without an EVD closure reference must be refused. The ledger is not execution state and not a permanent roster of tranche, follow-up and succession history. | Serves package-local sequencing with unchanged historical program lineage (WS-AD-0001 Lifecycle Traceability). | The `work-residue-ledger` gate and `tests/test_work_residue_ledger.py`. | must |
| REQ-0003-FR-0020 | A non-current document leaves its active stage only after its disposition conditions are met. Ordinary Git-history-only disposition requires a reachable exact source `commit:path` whose bytes match the source being disposed of and a byte-identical temporary restoration. The existing Task carries disposition and recovery evidence. Stage 01–03 documents keep their durable obligations in the current owner, where an Archived Lineage entry is optional history, while other types use their existing relationships or disposition record. A finished Stage 03 package leaves once those obligations are in current owners and needs no Archived Lineage entry or recovery proof; every other Git-history-only disposition keeps the `commit:path` rule ([WS-ADR-0019](../00.workspace/02.architecture/02.decisions/0019-package-exit-and-current-namespace-identity.md)). No recovery ledger, catalog or migration record is added. For an explicitly approved final transition, validate and accept the candidate first, then retain no recovery copy for the exact removal targets. The disposition Task owns that operation and its evidence. Ordinary recovery remains required where applicable. `docs/98.archive/` remains unvalidated and non-authoritative; it currently holds only its README and directory structure. | Serves unvalidated archive with accepted manual hold, authority and exact-source recovery checks before disposition (WS-AD-0001 Lifecycle Traceability). | Reviewed Task evidence includes source identity and restoration result for ordinary Git-history-only disposition outside a finished Stage 03 package. The staged package-exit check refuses an unfinished or partial package deletion and an edit to a finished package's Spec or Plan. Final transition evidence names the accepted candidate, approved removal targets and no-recovery result. Lifecycle and link checks cover affected current documents. | must |
| REQ-0003-FR-0021 | Audit, research, data, generated output, and learning material must state their basis, observation time, and owner, and must not substitute for current policy or execution approval. | Serves reference provenance separated from current execution authority (WS-AD-0001 Lifecycle Traceability). | Reference profiles carry basis, date and owner. | must |
| REQ-0003-FR-0022 | Scratch and checkpoints must stay bounded, secret-free temporary state, and durable execution evidence must be left in the Task. The removed shared progress ledger is not restored as a new current owner; the work residue ledger of [WS-ADR-0014](../00.workspace/02.architecture/02.decisions/0014-work-residue-ledger-amendment.md) holds residue only and never execution state. The shared workspace memory store (`scripts/workspace_memory.py`) may retain revised decision context across sessions and providers; it is never Task status, evidence, approval or acceptance, and it is not that ledger. | Serves ignored checkpoint state and the shared memory store versus Task-owned durable execution evidence (WS-AD-0001 Lifecycle Traceability). | No progress ledger exists; memory entries carry no Task status; the work residue ledger carries no Task status (`work-residue-ledger` gate). | must |
| REQ-0003-FR-0023 | Stable document identities and semantic filenames must be kept, and the identity rules, uniqueness, and path correspondence of mandatory/excluded profiles must be validated. Identifiers in existing decision history remain stable on the current baseline. Ordinarily a new identifier must exceed every identifier of its kind in the comparison base. Only an approved final-baseline allocation may restart numbering in its stated scope; that allocation is the exact cutover candidate of [WS-ADR-0019](../00.workspace/02.architecture/02.decisions/0019-package-exit-and-current-namespace-identity.md). | Serves profile-owned stable identity and source-preserving migration mapping (WS-AD-0001 Lifecycle Traceability). | Identity and path checks PASS; a new identifier at or below its kind's base maximum and a cutover candidate that differs from its approved record are refused. | must |
| REQ-0003-FR-0024 | A compatibility layer, wrapper, or script must be kept only while it has a real consumer and a unique rule or negative fixture, and must be removed after succession evidence and consumer-zero. | Serves consumer-zero removal of compatibility surfaces after semantic transfer (WS-AD-0001 Lifecycle Traceability). | AC12: no wrapper without a consumer. | must |
| REQ-0003-FR-0025 | The agent system's risk, tool/data trust, oversight, stop, approval, trace, evaluation, and component provenance obligations must be implemented and validated in the current `.agents/roles/` Registry and `.agents/governance/` owners. A static declaration does not prove runtime enforcement. | Serves current Agent Registry and common governance risk, trust, and approval owners (WS-AD-0001 Lifecycle Traceability). | Governance validator PASS at the current owners. | must |
| REQ-0003-FR-0026 | Repository-declared, provider-runtime, hosted-CI, and approved remote/live evidence must be kept apart and must not be promoted into one another without observation. | Serves separate repository-static, provider-runtime, hosted-CI and live evidence (WS-AD-0001 Lifecycle Traceability). | AC03: evidence classes stay distinct in Task records. | must |
| REQ-0003-FR-0027 | Lifecycle validation must judge profile, state, and allowed edges, while ordinary body corrections and consumer succession are judged by semantic/link validation and reviewed Git recovery. | Serves lifecycle edges separated from ordinary body edits; first-record approval fails closed without same-package reviewed-byte receipt context (WS-AD-0001 Lifecycle Traceability). | Lifecycle check judges state edges and, for version fields only, a downgrade or a changed released edition and enforces the applicable lower-component reset. Review determines the compatibility level. | must |
| REQ-0003-FR-0028 | Malformed input, a missing tool, fallbacks, risky paths, and forbidden actions must have deterministic direct negative tests, and a required-tool failure must not be hidden as a diagnostic SKIP. | Serves direct negative fixtures with explicit tool-failure and fallback diagnostics (WS-AD-0001 Lifecycle Traceability). | Negative fixtures fail closed in the unit suite. | must |
| REQ-0003-FR-0029 | One producer must prepare a SemVer GitHub Release and tag from a reviewed main release-preparation PR whose canonical `CHANGELOG.md` entry describes integrated changes. A released public compatibility contract covers supported CLI/options, JSON schemas, document profiles/frontmatter, GitOps desired state and external-service interfaces; breaking, additive compatible and compatible corrective changes advance major, minor and patch respectively after 1.0. For an initial 0.y release, the operator selects and records the first version and its compatibility promise. Retries never move a tag, a development push creates no release, an unsuccessful validation cannot publish, and publication repeats no QA. Existing `main-<full commit SHA>` tags remain untouched as history. If immutable Releases are enabled, required assets are attached to the draft before publication. A release is repository contract history, not runtime certification. | Serves one SemVer tag and GitHub Release producer prepared from a reviewed main release-preparation PR (WS-AD-0001 Lifecycle Traceability). | AC13: release refusal checks PASS. | must |
| REQ-0003-FR-0030 | CI/QA/validation scripts, invoked or discovered tests, and `.github/` surfaces must be traced to active consumers, unique rules, triggers, permissions and current repository purpose. Proven one-off, legacy, deprecated, duplicate, conflicting or excessive execution is retired only after ongoing coverage transfers, callers and registration are removed, dedicated helpers/fixtures/tests lose their consumers, and necessary results remain at the existing evidence owner. Distinct security, document and GitOps failure meanings stay covered. Small changes must not trigger broad repeat work at later delivery stages. | Serves retirement of CI/QA scripts, tests and `.github/` surfaces only after consumer and coverage transfer (WS-AD-0001 Lifecycle Traceability). | AC14: no proven one-off caller remains. | must |
| REQ-0003-FR-0031 | Skill evaluation must retain the same task and conditions, actual outputs without and with the Skill, scoring criteria, scores and one representative aggregate owner. Scores must identify evidence granularity, trial count, result signals, grader and criterion IDs, partial-score rationale and human-calibration state. Only actual evaluation cycles update outputs, scores and aggregates; an aggregate requires its task, complete paired outputs and score. Preserve original observed bytes and distinguish incomplete evidence from measured results. Representative evaluations establish only their declared scope, not the full Skill roster, native selection, command execution, approval or runtime enforcement. Retiring a recurring grader must preserve this evidence capacity and its canonical forms without making grading a recurring repository QA requirement. | Serves paired Skill observations and one aggregate owner, with Stage 99 form and separate runtime authority (WS-AD-0001 Lifecycle Traceability). | AC10: evaluation forms keep paired evidence. | must |
| REQ-0003-FR-0032 | A single Repository Vocabulary must own the meaning of shared governance terms under stable term IDs, each naming the policy that owns its rules; policies own operating rules and must not redefine those terms. | `.agents/knowledge/glossary.md` is the common term owner and `docs/00.workspace/01.project/0001-glossary.md` keeps local Kubernetes meanings. Existing term identities and valid definitions are preserved; policies retain their operating rules. WS-ADR-0012's admission of a meaning-only vocabulary remains applicable. | Knowledge validator PASS on both vocabularies, including unique term IDs across owners; common IDs match the adopted contract. | must |
| REQ-0003-IF-0001 | A migration must deliver the current owner switch, forward links written once by the citing document with the reverse view derived from them, and cleanup of stale claims and orphan consumers in the same review unit. | Serves atomic owner/consumer migration with single-write links and a derived reverse view (WS-AD-0001 Lifecycle Traceability).; interface_refs: REQ-0003-FR-0015, REQ-0003-FR-0024 | AC12: the migration review unit leaves no stale claim. | must |
| REQ-0003-IF-0002 | An external role catalog is only the provenance of an idea, never admission or policy authority. | Serves external catalog provenance without policy or permission authority (WS-AD-0001 Lifecycle Traceability).; interface_refs: REQ-0003-FR-0025, REQ-0003-NFR-0001 | No external catalog is cited as admission authority. | must |

##### Quality Requirements

| Requirement ID | Statement | Rationale | Acceptance | Priority |
| --- | --- | --- | --- | --- |
| REQ-0003-NFR-0001 | Roster and adapter counts must be derived from the current Registry, and role and surface admission and model fitness must be justified by local need, least privilege, and evaluation evidence. | Serves registry-derived admission rather than a frozen role/provider census (WS-AD-0001 Lifecycle Traceability). | AC06: counts derive from the Registry. | must |
| REQ-0003-NFR-0002 | Targeted named unit and purpose checks, affected, staged and formatter/diff validation must cover applicable contracts at their appropriate input and stage without a blanket discovery or retired full/ci sweep. Record each result, input snapshot, tool and mode; reuse is admitted only for proven identical inputs and never across local, hosted or live trust lanes. | Serves exact-input local validation, budget preflight and bounded reuse (WS-AD-0001 Lifecycle Traceability). | AC11: results record input, tool and mode. | must |
| REQ-0003-NFR-0003 | Document form and QA/release decisions must trace a dated official primary source to its exact claim, applicable scope, local decision and validation evidence. An external standard is guidance or convention until the repository's current owner adopts a rule; it never establishes certification or remote state. | Serves primary-source traceability with repository conventions labeled separately (WS-AD-0001 Lifecycle Traceability). | Source citations name date, claim and scope. | must |
| REQ-0003-NFR-0004 | A discovered baseline defect is handled without weakening the contract, and a false-positive verdict, an environment limit, or an unresolved failure must not be hidden as success. | Serves explicit baseline-failure and environment-limit reporting (WS-AD-0001 Lifecycle Traceability). | Review finds no hidden failure or weakened gate. | must |

#### Traceability

##### Sources

Current rules are stated in the requirements above. [WS-ADR-0017](../00.workspace/02.architecture/02.decisions/0017-affected-pr-gitops-validation.md) owns the binding mechanism of the affected pull request checks required by REQ-0003-FR-0017. A hosted run in which a CI lock or GitOps check is selected and executes is still unobserved and belongs to the first pull request that changes those inputs; observed hosted purpose and document results are kept separate from user acceptance in the Task that owns the residue entry. Earlier packages are summarized in Archived Lineage and are not current authority.

###### Unfinished execution and original lineage

Withdrawn, completed and superseded packages are deleted; their retired designs are not current authority, and withdrawn work is not declared complete. Three former requirements were merged into this document; the Reviewed member-ID transfer table in Archived Lineage maps their member IDs. Custom CRD schema, generated output and live observations remain explicit DEFER under the owners in [REQ-0004](./0004-current-local-gitops-platform.md), which co-owns the platform-specific obligations.

- Current architecture: [WS-AD-0001](../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md).
- Current integration: none.
- Retired decision bodies are not current authority; the current workspace decisions are in the [decision log](../00.workspace/02.architecture/02.decisions/README.md).

##### Verification Links

No downstream link is listed here: the architecture description or Spec that owns each member cites it in its own requirement column, `scripts/document-backlinks.py` derives the reverse view and the `REQUIREMENT-COVERAGE` check of `scripts/validate-links-and-owners.py` refuses a member that no document cites.

- REQ-0003-FR-0032: the [common vocabulary](../../.agents/knowledge/glossary.md) owns meanings; WS-AD-0001 describes their owner boundary. [WS-ADR-0012](../00.workspace/02.architecture/02.decisions/0012-repository-vocabulary-in-knowledge-surface.md) admits the vocabulary; [WS-ADR-0018](../00.workspace/02.architecture/02.decisions/0018-shared-vocabulary-and-workspace-ownership.md) (proposed) records the common and local ownership split.
- Acceptance criterion 13: the release decision is [WS-ADR-0006](../00.workspace/02.architecture/02.decisions/0006-local-qa-and-semver-release-ownership.md) and the release-preparation procedure is [RUN-0010](../00.workspace/03.process/0005-main-release-preparation-runbook.md).

###### Acceptance Conditions

Each member of the Lifecycle Traceability below is judged by the validation of its linked Architecture and implementation owner.
The current role/skill projection, document routes, identity, and lifecycle, consumer ownership, the bounded loop, and
the protected QA contracts are validated with positive/negative fixtures. Provider-runtime and hosted/live results
are not reported as PASS without their observation, and each limitation has an owner and a retry condition.

- **Acceptance criterion 01**: The owner graph of common policy, machine contracts, and execution evidence is connected.
- **Acceptance criterion 02**: The trace across REQ-0003, WS-AD-0001, the current ADRs, and approved Spec/Plan/Task is kept.
- **Acceptance criterion 03**: Gateways are thin projections and keep native, static, and runtime evidence distinct.
- **Acceptance criterion 04**: The relevant repository static quality gate passes after the change.
- **Acceptance criterion 05**: No unapproved external format replaces the repository form owner.
- **Acceptance criterion 06**: The role and surface projections derived from the current Registry agree.
- **Acceptance criterion 07**: Provider readiness is reported only from an observed, secret-free remote/live session recorded in a Task, and ABSENT/DEFER carries a limit, an owner, and a retry trigger.
- **Acceptance criterion 08**: Consistency of the machine schema, metadata, and projections is validated.
- **Acceptance criterion 09**: Runner fixtures validate timeout, output limits and child cleanup, Task evidence records the no-progress stop and handoff, and compaction and resume follow the context policy without sensitive data.
- **Acceptance criterion 10**: Evidence for role input/output, permission, stop, handoff, evaluation and model fitness names its observed scope and gaps. A representative paired Skill evaluation retains task, both outputs, score and aggregate relationships without claiming coverage of unmeasured roles, Skills or runtime behavior.
- **Acceptance criterion 11**: Results of applicable focused named behavior/security, affected, exact-index and formatter/diff checks are traceable by actual input; hosted branch metadata and the pull request aggregate of affected style, implementation regressions, document content, CI lock and static GitOps checks have distinct SHA/run results that name each selected and skipped leaf. A hosted purpose or document check counts only for its recorded input; a leaf that no hosted run has executed remains unobserved with an owner and retry condition. Historical unrun full QA remains separate. The same leaf is not repeated through commit, push, merge and postmerge solely because the delivery stage changed.
- **Acceptance criterion 12**: Current surfaces carry no duplicate authority, stale claim, or orphan consumer, and actual runtime limits are preserved.
- **Acceptance criterion 13**: A main release-preparation PR supplies a reviewed `CHANGELOG.md` entry and one SemVer tag/Release producer; development pushes create none, existing SHA tags are preserved, duplicate notifications do not move a tag, and failed checks do not publish.
- **Acceptance criterion 14**: The active script, test and `.github/` graph has no proven one-off or duplicate execution after consumer succession, while distinct security, document and repository-purpose checks remain covered. Issues express requests, the Spec contract, Task execution and Project a view without copied or bidirectionally overwritten state.

###### Verification Method

No separate verification method is stated: each requirement is verified by the evidence named in its `Acceptance` cell, and the acceptance-criterion column of `Lifecycle Traceability` states the acceptance condition of every member.

##### Lifecycle Traceability

| Requirement ID | Acceptance criterion |
| --- | --- |
| REQ-0003-FR-0001 | The common governance and owner graph validate as a single current source. |
| REQ-0003-FR-0002 | Provider gateways keep the thin adapter boundary. |
| REQ-0003-FR-0003 | Registry skill membership and path existence are machine-validated; provenance classes are policy-reviewed. |
| REQ-0003-FR-0004 | Every strategy axis and scope owner can be found. |
| REQ-0003-FR-0005 | A repo-changing handoff leaves its evidence and limitations. |
| REQ-0003-FR-0006 | Template, profile, and cross-link checks pass. |
| REQ-0003-FR-0007 | No GitOps, secret, privilege, or external-action guardrail is violated. |
| REQ-0003-FR-0008 | Registry-admitted surfaces carry native claims separate from the common semantics. |
| REQ-0003-FR-0009 | Registry schema, model and effort bindings validate statically; provider-runtime observation stays separate remote/live evidence, and no MCP server is admitted. |
| REQ-0003-FR-0010 | The machine harness contract/schema validates every role and adapter. |
| REQ-0003-FR-0011 | The bounded runner's timeout, output, child cleanup, and no-progress handoff are validated by Task evidence. |
| REQ-0003-FR-0012 | The document contract registry alone defines routes, profiles, metadata, form and lifecycle edges. |
| REQ-0003-FR-0013 | Every physical form maps to one profile, and template and validator agree. |
| REQ-0003-FR-0014 | Each stage keeps its purpose and copies no execution detail upward. |
| REQ-0003-FR-0015 | A disposition transfers current meaning and reviews all consumer and preservation obligations before removal. |
| REQ-0003-FR-0016 | One machine route selects each applicable leaf once per identical input, configuration, tool, mode and trust while independent validator failure meanings remain distinct. |
| REQ-0003-FR-0017 | Record exact inputs and distinct guarantees for local QA, hosted metadata and the selected PR aggregate. |
| REQ-0003-FR-0018 | Logical commits get the risk-classed checklist review and owner acceptance, exact-index and pre-commit style checks; named purpose/unit gates replace retired full/ci and blanket discovery. |
| REQ-0003-FR-0019 | Execution state lives only in the package-local Plan/Task. |
| REQ-0003-FR-0020 | Ordinary disposition requires manual source restoration review, except a finished Stage 03 package, which exits without a lineage entry or recovery proof. An approved final transition requires candidate acceptance, exact removal scope and evidence that no recovery copy was kept for those targets. `docs/98.archive/` remains unvalidated. |
| REQ-0003-FR-0021 | Each reference, audit or generated artifact names basis, observation time and owner. |
| REQ-0003-FR-0022 | No competing progress ledger exists; the work residue ledger holds residue only, and memory entries are never Task status or evidence. |
| REQ-0003-FR-0023 | Identity, uniqueness and path correspondence checks PASS; a new identifier exceeds its kind's base maximum, and numbering restarts only through the approved cutover candidate. |
| REQ-0003-FR-0024 | No compatibility layer remains without a consumer and a unique rule. |
| REQ-0003-FR-0025 | The governance validator checks these obligations at the current Registry and governance owners. |
| REQ-0003-FR-0026 | Each evidence class is reported separately and never promoted without observation. |
| REQ-0003-FR-0027 | Lifecycle validation judges profile, state and edges; body corrections pass semantic and link checks. |
| REQ-0003-FR-0028 | Each failure class has a direct negative test, and a missing required tool fails. |
| REQ-0003-FR-0029 | A reviewed main release-preparation PR controls canonical changelog and a single SemVer tag/Release producer; historical SHA tags are preserved. Actual publication needs separate observation. |
| REQ-0003-FR-0030 | Active scripts, tests and hosted surfaces are retired only after ongoing coverage and consumers transfer, with distinct failure meanings preserved. |
| REQ-0003-FR-0031 | Representative Skill comparisons retain actual paired outputs, scoped scoring and one aggregate owner; canonical evidence forms neither rerun grading nor establish native behavior. |
| REQ-0003-FR-0032 | One vocabulary owns term meanings with stable IDs and policy-owner links; policies keep the rules. |
| REQ-0003-NFR-0001 | Role/adapter counts derive from the Registry; eval and model fitness remain reported gaps until observed. |
| REQ-0003-NFR-0002 | Local selected checks retain exact input/mode boundaries and hosted evidence remains separate. |
| REQ-0003-NFR-0003 | Dated primary sources are mapped to claims, applicable scope, local decisions and Task evidence. |
| REQ-0003-NFR-0004 | A baseline defect is fixed without weakening a contract, and no false positive, environment limit or unresolved failure is reported as success. |
| REQ-0003-IF-0001 | No legacy or orphan current owner remains on an active surface. |
| REQ-0003-IF-0002 | An external role idea is admitted only after it passes a local gap and an eval. |
| N/A — Acceptance criterion 01 remains acceptance-only | The common `.agents/` owner graph links without contradiction. |
| N/A — Acceptance criterion 02 remains acceptance-only | Each Requirement Package→AD→ADR link is written once by the citing document and the reverse view is derived; Spec/Plan/Task links are added when a package exists. |
| N/A — Acceptance criterion 03 remains acceptance-only | Gateways do not copy policy and keep evidence classes distinct. |
| N/A — Acceptance criterion 04 remains acceptance-only | The repository static quality gate PASSes. |
| N/A — Acceptance criterion 05 remains acceptance-only | The repository template contract stays the only form authority. |
| N/A — Acceptance criterion 06 remains acceptance-only | Registry-derived roles and admitted adapters are at parity. |
| N/A — Acceptance criterion 07 remains acceptance-only | Provider runtime readiness stays remote/live evidence recorded in a Task; no static check claims it. |
| N/A — Acceptance criterion 08 remains acceptance-only | Contract, schema, and provider metadata parity PASSes. |
| N/A — Acceptance criterion 09 remains acceptance-only | Bounded failure handling and safe handoff |
| N/A — Acceptance criterion 10 remains acceptance-only | Evaluation capacity exists; observed pairs and model fitness remain unmeasured and are reported as gaps. |
| N/A — Acceptance criterion 11 remains acceptance-only | Applicable local stage checks retain distinct inputs without repeating a successful identical leaf. |
| N/A — Acceptance criterion 12 remains acceptance-only | There are zero stale legacy and orphan references. |
| N/A — Acceptance criterion 13 remains acceptance-only | Canonical main changelog and one SemVer tag/Release producer pass local refusal checks; publication is observed separately. |
| N/A — Acceptance criterion 14 remains acceptance-only | Proven obsolete callers are retired after ongoing coverage transfer; Issues, Spec, Task and Project retain distinct ownership. |

## 적용과 확인

### 적용 방법

Apply the decisions and procedures in the role payload under its stated conditions.

### 확인 기준

Check the role payload acceptance or verification conditions and report observed limits.

## 관계와 출처

### 관련 문서

Follow the current upstream and downstream links in the role payload.

### 외부 근거

External evidence, when used, remains attributed and bounded in the role payload.
