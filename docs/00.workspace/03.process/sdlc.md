---
title: "Software Development Lifecycle"
version: "5.2.0"
type: "governance/rule"
status: "active"
owner: "platform"
updated: "2026-12-11"
---

# Software Development Lifecycle

## 문서 개요

### 목적과 독자

Workers and reviewers use Software Development Lifecycle for the rules in its stated scope.

### 책임과 적용 범위

The policy's coverage is defined in [Purpose and Scope](#purpose-and-scope) and [Applies To](#applies-to).

## 내용 계약

### 입력과 전제

Read the current request, owner and rule conditions before applying this policy.

### 본문과 규칙

#### Purpose and Scope

##### Objective

This document owns the human flow from durable requirements through
architecture, Spec-driven implementation, operations, and historical recovery.
Authors, agents and reviewers consume it to choose the responsible document
owner. It guarantees one owner per kind of knowledge; stage numbers express
ownership and navigation rather than a one-way approval waterfall.

##### Applies To

Work begins with repository evidence and a testable Requirement Package or a
directly approved package-local work unit. Architecture Descriptions record
current structure; ADRs record durable choices. A Stage 03 work unit owns its
Spec, Plan, and independently reviewable Tasks. Stable operating knowledge
moves to Stage 05, and reusable evidence to Stage 90; Stage 98 is
unvalidated history. Product design under Stage 02 is temporary working
material, and a product fact it settles lives in its durable Stage 05 owner.

The common flow is Clarify → Spec → Plan → Tasks → cross-artifact analysis →
Implement → Verify → promote durable meaning → Complete or retire. GitHub
Spec Kit informs that flow without replacing this repository's per-Task
records. Diátaxis informs Operations reader intent, C4 and arc42 inform
proportional Architecture Description views, ADR practice preserves decision
lineage, and Google SRE informs factual incidents and blameless postmortems.

[Common Agent Governance](../../../.agents/README.md) is the common agent governance entry point.

###### Exclusions

Provider and agent-roster authority is excluded and stated under Owner; if another subject is excluded, name it and its owner here.

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| SDLC-R001 | Always | Establish the problem, acceptance boundary, and complete requirement IDs. | Semantic review | none |
| SDLC-R002 | When the change affects system boundaries or important trade-offs | Record structural views and durable decisions before implementation when the change affects system boundaries or important trade-offs. | Semantic review | none |
| SDLC-R003 | Before dependent execution | Review the Stage 03 Spec's change and acceptance contract and the Plan's intended order, risks and verification before dependent execution. An approved basis or separately verified scoped user execution request establishes current authority, not an implementation result; a draft alone does neither. Implement through Task records in that package. Changed executable behavior uses a focused failing case followed by a passing case; narrative changes use selected document checks. A single-item Task's frontmatter status or a multi-item Task's Work Items rows own current work state under [DOCLIFE-R009](document-lifecycle.md#requirements); Lifecycle Traceability owns result and evidence, Results owns factual checks, and Criterion Decisions owns each criterion verdict. | `document-lifecycle` | none |
| SDLC-R004 | Always | Promote stable operator controls to Guide, Policy, or Runbook owners and preserve incident learning in Incident and Postmortem records. | Semantic review | none |
| SDLC-R005 | Before a current document is deleted or moved | Before a current document is deleted or moved, complete the manual consumer, preservation, hold and authority review in [document lifecycle](document-lifecycle.md#requirements). A Git-history-only disposition also needs the exact recovery proof. Defer the affected disposition if any condition is unresolved. Replace or withdraw a Stage 01, 02 or 03 document by summarizing it in the owning current document's Archived Lineage table and deleting it; supersede or retire other documents only through registry-owned lifecycle edges and their reciprocal links. | Semantic review | none |
| SDLC-R006 | Always | Keep release procedure in a Runbook when one is needed, local execution evidence in Tasks and Git, the committed main `CHANGELOG.md` as release history, and tag, GitHub Release, hosted, provider or live evidence in its actually observed lane. Use these owners for all release documentation. | Semantic review | none |
| SDLC-R007 | Always | The terminal Stage 04 slot remains unused. This workspace carries no user interface, so it has no design-system authority and no root design document; if one is ever introduced it takes that authority and does not become a Stage 03 technical-design artifact. | Semantic review | none |
| SDLC-R008 | Always | Requirement | `markdown-profiles` | none |
| SDLC-R009 | Always | Architecture Description / Architecture Decision Record | `markdown-profiles` | none |
| SDLC-R010 | Always | Spec / Plan / Task | `document-lifecycle` | none |
| SDLC-R011 | Always | GitHub Issue / Project | Semantic review | none |
| SDLC-R012 | Always | Policy / rule / contract / control | `document-contract-registry` | none |
| SDLC-R013 | Always | Provider / Role / Agent | `agent-governance` | none |
| SDLC-R014 | Always | Skill | `agent-governance` | none |
| SDLC-R015 | Always | Hook / Gate / validator / Fixture | Semantic review | none |
| SDLC-R016 | Always | QA / CI / CD | `ci-python-contract` | none |
| SDLC-R017 | Always | Deployment / release | Semantic review | none |
| SDLC-R018 | Always | Guide / Runbook | `markdown-profiles` | none |
| SDLC-R019 | Always | Evidence / archive | Semantic review | none |
| SDLC-R020 | At the Need to design transition | Need to design | Semantic review | none |
| SDLC-R021 | At the Design to execution transition | Design to execution | `document-lifecycle` | none |
| SDLC-R022 | At the Execution to handoff transition | Execution to handoff | `document-lifecycle` | none |
| SDLC-R023 | At the Handoff to operations or retention transition | Handoff to operations or retention | `document-lifecycle` | none |
| SDLC-R024 | Always | The kind of change sets the minimum records, checks and authoring approval. A change that fits several rows takes the union. Push, pull request and merge follow the [Git policy](git.md) for every row. | Semantic review | none |
| SDLC-R025 | For a small correction | Small correction: wording, link or typo | `document-contract-tests` | none |
| SDLC-R026 | For a document content change | Document content: README, guide, reference | `document-contract-tests` | none |
| SDLC-R027 | For an executable behavior change | Executable behavior | Semantic review | none |
| SDLC-R028 | For a governance, provider, Stage 99 form, schema or registry change | Governance, provider, Stage 99 form, schema or registry | `document-lifecycle` | none |
| SDLC-R029 | For an architecture boundary or durable choice | Architecture boundary or durable choice | Semantic review | none |
| SDLC-R030 | For a live cluster change or incident fix | Live cluster change or incident fix | Semantic review | none |
| SDLC-R031 | Before a Spec leaves draft | Before a Spec leaves `draft`, its author reads the Requirement and the Architecture Descriptions and ADRs that own the affected boundary, and the Spec's Lifecycle Traceability `Architecture` column links the ones that constrain each criterion or states why none applies. The validator checks that the cell is present and non-empty; reviewers judge its content. | `markdown-profiles` | none |
| SDLC-R032 | When an open question changes an acceptance criterion | An open question that changes an acceptance criterion keeps the Spec out of `approved`; a Plan is not approved against an unapproved Spec. | Semantic review | none |
| SDLC-R033 | When a Spec or Plan needs to depart from a current Architecture Description or ADR | A Spec or Plan that needs to depart from a current Architecture Description or ADR returns to `in-review` under the [lifecycle policy](document-lifecycle.md), and dependent work stops until a new or amended ADR is accepted or the departure is removed. | `document-lifecycle` | none |
| SDLC-R034 | When implementation and an approved Requirement, Architecture or Spec disagree | When implementation and an approved Requirement, Architecture or Spec disagree, resolve in the order current user requirement, approved contract, implementation and tests. Record the divergence in the active Task, then either amend the owning document through its own review or correct the implementation, changing producer, reader, schema, current guidance and tests in one change set. An unapproved test expectation never becomes policy, a test is never edited alone to make a violation pass, and a requirement is never relaxed by editing a downstream document alone. This order never authorizes a protected action: [approval and safety](../04.quality/0002-approval-and-safety.md) still binds, and no package or agent message counts as user approval. | Semantic review | none |
| SDLC-R035 | Always | Three separate axes describe where work stands, and one never implies another. The document STAGE (Stage 01 to 99) names the owner and place of a document. The SDLC phase (Clarify to Complete above) names the work step. The Git point names before, during or after commit, push, pull request or merge. Status, acceptance, promotion and exit per document role follow the [lifecycle policy](document-lifecycle.md). | Semantic review | none |
| SDLC-R036 | Always | Each governance policy and each approval and safety rule has one responsibility-layer owner from the [Responsibility layers](#responsibility-layers) table. A meaning shared by people and agents (W) and an agent's execution difference for it (A) are never two sources: W states what a protected action is, what an approval binds and that the operator verifies it through the original trusted interaction, and A states only how an agent compares its intended call with that bound approval before execution and on resume, delegates, keeps context and stops. Machine-read inputs such as hook configuration and native permissions stay with I and the provider adapters; they never move as prose. | Semantic review | none |
| SDLC-R037 | Always | The operator's current request selects and orders work. An Issue, a Project, a package prompt, a residue ledger entry or a memory candidate proposes work and never selects it. When work is done is owned by [QUAL-R022](../04.quality/0001-quality.md#requirements) and the [work lifecycle](../../../.agents/workflows/work-lifecycle.md) Completion steps, applied to the records the change kind requires (SDLC-R024); a merge, a check PASS or a status edit alone is not done. | Semantic review | none |
| SDLC-R038 | When a Plan or Task states a duration forecast | A duration forecast is a planning reference, never an approval, a deadline, a timeout or a reason to skip or shorten a required check or to cut a required feature or scope. Runtime timeouts, retries, queue and capacity limits and loop bounds are separate technical limits that their runners own. Record it with `scripts/work_forecast.py` before the work starts, and record the run's start and outcome there; the Task cites the record ID and its digest. The tool fixes every time with its own clock and refuses a clock that moves backwards, a start before its forecast and a second forecast for one task reference. It never rewrites a number: only an unstarted forecast is superseded, by a new revision. The start is the caller's declaration, so the Task's own history shows whether the forecast came first. Verification, runner wait and user wait stay apart, a cancelled, failed or incomplete run stays censored, and unstarted and open records are counted beside the completed ones. P30, P50 and P80 are quantiles of one task type, time basis and unit; P30 to P80 is not an 80% interval, and quantiles of parallel work are never summed, so a parallel run is forecast as one record by convention. P80 is the time within which the run completes with probability 0.80, not 80% progress. The task reference names the work unit and the request whose brief it serves, so the brief, the forecast and the Task's measured result meet on one key. The tool labels every forecast uncalibrated; any calibration claim rests on the observed coverage, pinball loss and N. A final cutover sets the store aside and starts a new one, so its trial runs are no reference sample and the new baseline starts at N=0. | Semantic review | none |

| Rule ID | Level | Status |
| --- | --- | --- |
| SDLC-R001 | required | active |
| SDLC-R002 | required | active |
| SDLC-R003 | required | active |
| SDLC-R004 | required | active |
| SDLC-R005 | required | active |
| SDLC-R006 | required | active |
| SDLC-R007 | required | active |
| SDLC-R008 | required | active |
| SDLC-R009 | required | active |
| SDLC-R010 | required | active |
| SDLC-R011 | required | active |
| SDLC-R012 | required | active |
| SDLC-R013 | required | active |
| SDLC-R014 | required | active |
| SDLC-R015 | required | active |
| SDLC-R016 | required | active |
| SDLC-R017 | required | active |
| SDLC-R018 | required | active |
| SDLC-R019 | required | active |
| SDLC-R020 | required | active |
| SDLC-R021 | required | active |
| SDLC-R022 | required | active |
| SDLC-R023 | required | active |
| SDLC-R024 | required | active |
| SDLC-R025 | required | active |
| SDLC-R026 | required | active |
| SDLC-R027 | required | active |
| SDLC-R028 | required | active |
| SDLC-R029 | required | active |
| SDLC-R030 | required | active |
| SDLC-R031 | required | active |
| SDLC-R032 | required | active |
| SDLC-R033 | required | active |
| SDLC-R034 | required | active |
| SDLC-R035 | required | active |
| SDLC-R036 | required | active |
| SDLC-R037 | required | active |
| SDLC-R038 | required | active |

###### Stage 04 slot

`SDLC-R007`

###### Ownership and placement

The meaning of each term below is owned by the
[Repository Vocabulary](../../../.agents/knowledge/glossary.md); local Kubernetes
meanings belong to the [workspace glossary](../01.project/glossary.md). This table owns only where
each artifact lives and the rules that govern it.

| Rule ID | Owner and placement rule |
| --- | --- |
| SDLC-R008 | Stage 01. |
| SDLC-R009 | Stage 02. |
| SDLC-R010 | One Stage 03 package. Approval is not execution completion. |
| SDLC-R011 | Link to a Spec and Task by ID or URL; do not copy their full contract or evidence or synchronize status in both directions. Remote state requires observation. |
| SDLC-R012 | Common behavior belongs to `.agents/governance/`, executable enforcement to scripts, document shape to Stage 99. These terms do not create parallel policy directories. The Stage 99 profile `governance/rule` names the shape those policy documents share, from the retired directory they once sat in; it is a stable identity rather than a claim that such a document carries one obligation. Policy is one document role with one common form, placed as `governance/rule` under `.agents/governance/` or `operation/policy` in Stage 05; a Rule is a normative unit with a stable ID inside a Policy, not a document role. |
| SDLC-R013 | Native configuration is not evidence of runtime enforcement. |
| SDLC-R014 | Lives under `.agents/skills/`; native discovery depends on the provider contract. A plain procedure reference is not a native registration. |
| SDLC-R015 | A hook need not run QA, and a test fixture is never production policy input. |
| SDLC-R016 | This public repository runs selected repository-static QA locally. The hosted `ci-summary` job checks branch and commit metadata. On a main-targeting PR, `style-pr` runs selected style and affected purpose checks, including applicable document content, implementation regressions and static GitOps consumers, against the cumulative merge candidate. It reports selected leaves as one fail-closed aggregate under [QUAL-R006](../04.quality/0001-quality.md#requirements) and the P01 amendment of ADR-0041; it does not replay the local repository-quality aggregate. Argo CD reconciles declared GitOps state only under the operating boundary. |
| SDLC-R017 | Neither follows automatically from local validation or a commit. |
| SDLC-R018 | Stage 05. |
| SDLC-R019 | Task and Git own change evidence. Stage 98 is unvalidated history. |

###### Proportional transitions

| Rule ID | Entry and output | Approval and evidence | Failure or rollback |
| --- | --- | --- | --- |
| SDLC-R020 | Requirement or direct scoped request; structural views or decision only when boundaries change | Request owner approves scope; design approval when required | Clarify an unresolved boundary before dependent implementation |
| SDLC-R021 | Current approved change contract and ordered Plan, or separately verified scoped user authorization; Task records work and checks | Bind approval to the reviewed inputs and current request revision; draft authoring and focused document checks remain within writing scope | Re-review affected authority when scope or evidence contradicts it; preserve unrelated work. A same-request branch or worktree move follows the [Git policy](git.md#same-request-handoff-and-dependency-cooldown) |
| SDLC-R022 | Reviewed final bytes, resolved required checks, accepted criteria and Task handoff; scoped Git commit only when authorized | Local, index, hosted, provider, and live evidence remain distinct | Unresolved required checks block completion; missing external permission is DEFER |
| SDLC-R023 | Stable operating knowledge or terminal work record | Promote only durable meaning; apply the Stage 99 lifecycle contract; keep each durable obligation in its current owner, never in a removed document | Keep failures factual; do not keep a second active owner |

###### Change kinds

`SDLC-R024`

| Rule ID | Minimum records | Checks | Authoring approval |
| --- | --- | --- | --- |
| SDLC-R025 | The current owner; no new package | Ordinary document selection in [quality](../04.quality/0001-quality.md) | The operator's request |
| SDLC-R026 | The current owner, or the Task of the package that changes it | Ordinary document selection | The operator's request |
| SDLC-R027 | A Stage 03 package; a failing case then a passing case in its Task | Focused regressions and affected purpose gates | Approved Spec and Plan, or the separately verified scoped user execution request of [DOCLIFE-R008](document-lifecycle.md#requirements) while parents remain draft; final completion still needs approved contracts and criterion acceptance |
| SDLC-R028 | A Stage 03 package; durable meaning promoted to its owner | The contract-change selection in [quality](../04.quality/0001-quality.md) | Approved Spec and Plan, or the separately verified scoped user execution request of [DOCLIFE-R008](document-lifecycle.md#requirements) while parents remain draft; final completion still needs approved contracts and criterion acceptance |
| SDLC-R029 | An Architecture Description or ADR; a package when it is implemented | Document checks and forward links | The operator approves the ADR, whose status becomes `accepted` |
| SDLC-R030 | A Task, and an Incident record for an incident; Runbook steps | Observation in the approved live lane | The operator approves the live action; approved bootstrap and break-glass actions stay operator-bound under [approval and safety](../04.quality/0002-approval-and-safety.md) |

Security checks follow their existing owners: [quality](../04.quality/0001-quality.md) selects
the security unit regressions for continuing guarantees, and a reviewer who
finds secret exposure, RBAC risk or an isolation failure escalates to the
security auditor role. Operations learning that would change a need is
considered for an amended Requirement, which then follows that
Requirement's own review and approval.

A small correction reuses its current work owner and proportional checks. It
need not create a Requirement, ADR, or a new Spec package merely to edit a file.
An Issue can initiate work and a Project can display its progress without
becoming a second execution record; the active Task alone records actual work.

###### Cross-artifact conformance

These rules apply to the Executable behavior and Governance, provider, Stage 99
rows, and to an Architecture row once it is implemented; a small correction or
document content change does not trigger them.

###### Three axes

`SDLC-R035`

These axes classify placement, workflow phase and Git position. Record design
document state, implementation state, check result and user acceptance as four
independent claims under [DOCLIFE-R009](document-lifecycle.md#requirements).
For example, a merged implementation with passing static checks can still have
unobserved native behavior and pending criterion acceptance; neither the merge
nor a draft document supplies those missing results.

###### Responsibility layers

`SDLC-R036`

The layers classify responsibility; they are not seven directories. On
2026-11-18 the operator adopted `docs/00.workspace/` as the physical owner of
W, and on 2026-11-19 the path cutover moved the W rows there together with the
category renumbering of `docs/`. P03 retains that physical separation
and gives common terms their own owner; the current architecture decision is
listed in the [workspace decision index](../02.architecture/02.decisions/README.md).

| Layer | Meaning owned | Current owner |
| --- | --- | --- |
| W, workspace | Purpose, responsibility, work selection, change kinds, document, quality and Git rules, and done in quality | This policy, [document authoring](document-authoring.md), [document lifecycle](document-lifecycle.md), [quality](../04.quality/0001-quality.md), [formatting and linting](../04.quality/0003-formatting-and-linting.md), [Git](git.md) except its agent delivery commands, and the W rules of [approval and safety](../04.quality/0002-approval-and-safety.md): SAFE-R001 to SAFE-R010, SAFE-R013 to SAFE-R016, SAFE-R020 and SAFE-R021 |
| P, product | Durable requirements, structure, quality scenarios, operating procedures | Stage 01 and Stage 05 hold durable requirements and operating facts; Stage 02 product design is temporary and its durable facts move to a Stage 05 owner |
| R, request | Change scope, normal and failure behavior, acceptance, work, evidence | One Stage 03 package: Spec, Plan and Tasks |
| C, events | Deployment, incident, retrospective and observation facts | Task evidence, Stage 05 Incident and Postmortem records, Git, `CHANGELOG.md`, tags and GitHub Releases |
| A, agent | Role selection, delegation, approval-source and revocation checks, context, stop | [Agent execution](../../../.agents/governance/agent-execution.md), [context and memory](../../../.agents/governance/context-and-memory.md), [model selection](../../../.agents/governance/model-selection.md), the [agent safety execution policy](../../../.agents/governance/approval-and-safety.md) (SAFE-R011 and SAFE-R012 (delegation) and SAFE-R017 to SAFE-R019), the [agent delivery policy](../../../.agents/governance/git.md) (GIT-R011 to GIT-R013), `.agents/roles/`, `.agents/skills/`, `.agents/workflows/`, the root and folder gateways and the provider adapters |
| I, enforcement | Validators, hooks, CI, tests and permission enforcement | `scripts/`, `tests/`, `.github/workflows/`, native settings and hook files |
| T, form | Common sections, tables, types, states and path bindings | `docs/99.templates/` registry, schema and templates |

The cutover moved only the W rows and split approval and safety and Git
along the rule lists above, so SAFE-R011 left the SAFE-R008 lead-in list that
W keeps. A split code keeps its rule IDs: the registry `policy_rule_ids`
record of each half lists the rule IDs it owns, and the registry check refuses
a rule ID with two owners. The A, I and T rows and every machine-read input
stayed where they were.

###### Work selection and done

`SDLC-R037`

###### Request intake and questions

Work runs in this order: read, then show the user the understood goal, scope,
allowed change, checks and the real open points, then ask only the questions
that remain, then admit the confirmed scope, then write. Context injected into
a session is not proof that the user saw the brief.

A question counts once per independent point actually sent to the user. A
resend or an already answered point spends nothing and is never asked again.
The budget belongs to the task: a child, a resume, a provider switch, a new
brief or a branch move adds to it and never resets it. When the budget is
spent, only the changes that depend on the open point stay blocked; reads and
independent work go on. Each item counts, even several in one tool call:
`scripts/request_brief.py question reserve` takes every item of one emission
or none, `emit` records that the user saw them, `answer` closes one, and
`release` returns only an item confirmed never shown. A reservation whose
emission is not confirmed stays counted as unknown; nothing is refunded by
guess. The ceiling, its scope and these behaviours are machine values in
[the interaction policy](../../../.agents/config/interaction-policy.json)
(schema 2.0.0); a malformed or permissive policy is an error, never an
unlimited budget. A plain-text question outside the ledger is not allowed,
but no provider here can intercept free text before it is shown, so that rule
is enforced by review, not by the write guard.

A normal move of the same request to an owned task worktree needs no new
request: before the first change, `scripts/request_brief.py handoff` keeps the
request and its authority, binds the destination snapshot and a one-time
nonce, and the brief is shown and recorded again there, never wider in scope,
change or keep. Changes are then admitted only inside that worktree. A foreign
workspace, the trunk, a branch without the `claude/` or `codex/` task prefix, a
branch checked out elsewhere, a stale, superseded or already admitted request
and a wider brief are refused. One session is one task, so a later prompt in
the session resumes its question budget. Two limits remain: an exhausted
question blocks its dependent changes by policy, not by the write guard, and
an answer's source is recorded by the agent, not verified.

##### Exceptions

This policy defines no exception condition of its own; exceptions follow the approval and safety policy's operator approval route. If this policy needs its own, state it here.

###### Approval and Review

This policy defines no exception approval or review step of its own; the approval and safety policy's operator approval route applies. If it needs its own, state it here.

#### Enforcement

##### Mechanisms

Run the registry, Markdown profile (`scripts/validate-markdown-profiles.py`),
link/owner, lifecycle (`scripts/validate-document-lifecycle.py`),
affected-surface, and repository quality gates selected by the changed paths. Treat repository
static results separately from hosted, provider-runtime, remote, or live
evidence. Review this flow when a stage, the change-kind table or the
lifecycle catalog in the Stage 99 registry changes.

The checks are owned by the [Quality Policy](../04.quality/0001-quality.md), the [Git Policy](git.md) and the Document Profile Registry (docs/99.templates/registry.json).

##### Limits

Repository static results are kept separate from hosted, provider-runtime, remote or live evidence. Native provider configuration is not evidence of runtime enforcement (SDLC-R013), and remote GitHub Issue or Project state requires observation rather than being inferred (SDLC-R011).

#### Ownership

##### Owner

This flow selects the responsible document stage. Exact paths, profile IDs,
frontmatter, sections, relationships, status classes, and lifecycle edges come
only from the Stage 99 registry (`docs/99.templates/registry.json`). Provider and
agent-roster authority is outside Stage 99 and is not defined here.

This document is a Policy on the `governance/rule` profile because it owns an
invariant that other owners consume rather than a procedure: each change kind
sets a minimum record set, check set and authoring approval (the change-kind
table under Requirements).

- [Document Lifecycle Policy](document-lifecycle.md)
- [Document Authoring Policy](document-authoring.md)
- [Approval and Safety](../04.quality/0002-approval-and-safety.md)

###### Responsibilities

The [Ownership and placement](#ownership-and-placement) table states the owner and placement rule of each artifact.

##### Review Triggers

This policy changes as a governed-document change under the work lifecycle and the document lifecycle policy, with no adoption step of its own; if it needs one, state it here.

## 적용과 확인

### 적용 방법

Apply the rule, enforcement and exception clauses in the payload together.

### 확인 기준

Check named enforcement on actual input and report its evidence level accurately.

## 관계와 출처

### 관련 문서

The ownership and related documents in the payload link adjacent owners.

### 외부 근거

Repository decisions and cited sources support these rules; external sources alone grant no authority.
