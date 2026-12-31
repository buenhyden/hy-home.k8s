---
title: "Design in the Spec Package and Shared Form Standards"
version: "0.3.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-31"
artifact_id: "SPEC-0007"
---

# Design in the Spec Package and Shared Form Standards Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec gives the operator, document authors and reviewers one contract for three
related changes of the document system: a design that is not implemented yet moves into
the package of its Spec, forms and lifecycles follow one standard, and the last seven
fenced Mermaid diagrams of the workspace descriptions become checked diagrams.

### 책임과 적용 범위

This Spec owns what changes and how each criterion is observed. Work order, risks and
rollback stay in [SPEC-0007-PLAN-0001](plan.md); execution and evidence stay in
[SPEC-0007-TSK-0001](01.tasks/tsk-0001-design-in-spec-package-and-form-standards.md).

## 내용 계약

### 입력과 전제

Observed on `2026-12-31` at `main` `7edcf7fd2`:

- `docs/02.architecture/` holds no design and no decision, only its READMEs and agent
  instructions. The implemented records left it on the same day.
- 78 tracked files outside the archive and `CHANGELOG.md` name that stage, its two forms
  or their identity prefixes; 18 of them are tests and 7 are scripts.
- No form asks whether a change needs a design.
- 34 of the 44 Markdown forms with author prompts mix Korean and English prompts.
- The five architecture descriptions hold seven fenced Mermaid diagrams. Five of them
  have 12 to 19 nodes, more than the nine that `AUTHOR-R024` allows; one is a state
  diagram.
- All 17 workspace decision records are `accepted` and named by a description.

The operator chose on `2026-12-31` to remove the empty stage, to keep designs in the Spec
package, and to give language, writing form, forms and lifecycles one standard. The
operator confirms the wording of this Spec before approval.

### 본문과 규칙

#### Overview

##### Goal

An author finds one place for each meaning: the intended change in `spec.md`, the
structure and the reasons in `design.md` of the same package, and what exists in the
workspace architecture. Every form has prompts in one language and every document kind
has one lifecycle.

###### Owning Requirements

This Spec serves [REQ-0003](../../01.requirements/0003-workspace-agent-governance-platform.md): `REQ-0003-FR-0012`, `REQ-0003-FR-0013`,
`REQ-0003-FR-0014`, `REQ-0003-FR-0020`, `REQ-0003-FR-0024`, `REQ-0003-FR-0027` and
`REQ-0003-FR-0028`. [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md)
constrains it.

This change removes a stage and adds a document kind, so it needs a design. The design
form is a result of this very change. One new workspace decision therefore holds the
decisions below. The operator accepts it before the first change of a policy, form or
check (`SDLC-R002`), and `WS-AD-0002` names it from the same pull request on.

| Decision | Choice | Reason | Rejected |
| --- | --- | --- | --- |
| DEC-0001 | One optional `design.md` per package holds structure and decisions | A design serves one change, and one approval, update and removal then covers it | Keep Stage 02 empty for later; put structure into `spec.md`, which mixes contract and construction |
| DEC-0002 | Every new Spec answers whether a design is needed | A missing answer cannot be told from a forgotten design | Require a design for every Spec |
| DEC-0003 | The stage number 02 and the identity prefixes `PROD-AD` and `PROD-ADR` stay unused | Past records keep their meaning | Renumber the stages |
| DEC-0004 | Requirement, Spec, design, Plan and Task are English; the other kinds keep the default of the Registry | The repository decided this already in its [form README](../../99.templates/README.md) | Translate the forms and the documents |
| DEC-0005 | A design uses fenced Mermaid only; the workspace descriptions use checked diagrams only | A design leaves with its package, so a generated drawing would be thrown away | Draw an SVG for each design |

The same workspace decision records the exception to `LIFECYCLE-PACKAGE-EXIT` for a
superseded Spec, Plan or design, and names `WS-ADR-0011` as the decision that it amends.

##### Consumers

- Operator, document authors and reviewers.
- Roles and Skills that route or check documents, above all `architect`, `doc-writer`,
  `docs-stage-routing` and `requirements-to-design`.
- The Registry, its schemas, the document validators, the validation routes and their
  tests; `CODEOWNERS` and the pull request labels.

#### Scope

##### In Scope

- A profile, a form and checks for `design.md`, and a `Design` answer (H5
  under Overview) in the Spec form.
- Removal of `docs/02.architecture/`, its two forms and profiles, and every current
  sentence, route or check that reads them.
- The rules for language, writing form, form shape and lifecycle, each at one owner.
- Prompts of every form in the language of the document that the form creates.
- The lifecycle changes of the table under Inputs and Outputs, with the documents that
  they move.
- A separate index table for the workspace structure and the platform structure in the
  workspace descriptions README.
- The seven fenced Mermaid diagrams of the workspace descriptions, and the stage flow
  diagram of the SDLC policy.

These rules change: `SDLC-R002`, `SDLC-R005`, `SDLC-R009`, `SDLC-R010`, `SDLC-R020`,
`SDLC-R029`, `SDLC-R032`, `SDLC-R033`, `SDLC-R034` and the layer table of `SDLC-R036`; `DOCLIFE-R001`, `DOCLIFE-R003`,
`DOCLIFE-R005`, `DOCLIFE-R006`, `DOCLIFE-R008`, `DOCLIFE-R009`, `DOCLIFE-R011`,
`DOCLIFE-R019`, `DOCLIFE-R020`, `DOCLIFE-R024` and the Stage 02 transfer; `AUTHOR-R006`, `AUTHOR-R007`, `AUTHOR-R008`, `AUTHOR-R010`, `AUTHOR-R013`,
`AUTHOR-R016` and `AUTHOR-R024`. Each keeps its ID. A rule that the implementation finds
beyond this list is added here before it changes.

Open question, owner operator:

- **OQ-0003** (changes `AC-0005` and `AC-0013`): does the operator accept two more changes?
  (a) Evaluation records use the states of a trial, as the last row of the table says.
  (b) A `superseded` or `retired` Requirement goes to `docs/98.archive/` instead of leaving
  through Git history. Recommended: yes for both. No document is affected today. A part
  that the operator refuses leaves this Spec, and the present rule stays.

Questions that the operator answered on `2026-12-31`:

- **OQ-0001** (`AC-0005`, `AC-0013`): yes. The 17 present workspace decision records, and
  the one that `WORK-001` adds, change `accepted` to `active`, with no change except
  `status`, `version` and `updated`.
- **OQ-0002** (`AC-0005`, `AC-0013`): yes. The rows from Workspace description to Audit,
  research, data and their packs, their changed state classes, and the exception to
  `LIFECYCLE-PACKAGE-EXIT` for a superseded Spec are accepted. The evaluation row belongs
  to `OQ-0003`.

These answers settle the content of the draft. They do not approve this Spec.

Assumptions:

- No design is waiting. A design that appears before the implementation starts goes into
  the package of its own Spec.

##### Out of Scope

- Rewriting finished records, quotations or existing sentences only for style. The
  writing rules apply to new text and to text that is changed for another reason.
- The Korean and English split of the documents (`DEC-0004`).
- Kubernetes manifests, the live cluster, and the archive except its README.
- The review of the whole document structure and SDLC by an agent that follows only the
  documents. It is the next, separate change.

#### Behavior Contract

##### Inputs and Outputs

**What each document carries.**

| Document | Description | Decision |
| --- | --- | --- |
| Spec | Behavior and scope | Choices about the contract, and every choice when it needs no design |
| Design | Structure and runtime | Structural choices with reason and rejected alternatives |
| Plan | Order and risk | Choices about order only |
| Task | What happened | A decision during the work, linked to the document that was amended for it |
| Workspace description and decision | What exists | Implemented choices that are hard to reverse or bind several parts |

**Design document.** The path is `docs/03.specs/<package>/design.md`, the identity
`SPEC-<number>-DESIGN-0001`, and the only parent the Spec of the package. Its core
sections are context and boundaries, structure, runtime behavior, quality scenarios, and
decisions and adoption. The last one gives each decision an identity inside the package,
its choice, reason, rejected alternatives and review condition, and names where each part
goes after the implementation. An unchanged part says so in one line.

**Answer in the Spec.** A Spec links its design, or states `None:` with the reason. A
design is needed when the change decides a component boundary or the owner of an
interface, a dependency direction, a technology or external dependency at a boundary, a
trade-off of an approved quality, or a new instruction surface, document kind or stage.
A Spec that uses the design of another package names the identity of that design and the
decisions it uses, without a link, because that package leaves. The Plan check follows the
identity. The package that holds a shared design leaves together with the last package that
uses it, or after it. While a shared design waits for a new approval, every open Spec that
uses it waits too. The question
applies to a Spec that leaves `draft` after the pull request that adds it; this Spec
follows the rules in force at its own approval.

**Order.** The design is reviewed with its Spec and approved before the Plan. A Plan is
not `approved` while the design that its Spec uses is not. Direct approval
(`DOCLIFE-R005`), first-record approval (`DOCLIFE-R006`) and a scoped execution approval
name the ID and the SHA-256 of the design beside those of the Spec and the Plan. A design
starts as `draft`, or as `approved` only together with its Spec and Plan. A changed design
returns itself, its Spec and the Plan to `in-review`.

**End.** The meaning moves by the transfer table of the
[lifecycle policy](../../00.workspace/03.process/0003-document-lifecycle.md#stage-02-transfer) before the implementing
Task completes; the table then names the design as its source. When a boundary, an interface or
a decision changes during the work, the dependent work stops until the design is amended
and approved again together with its Spec, or the implementation is corrected. The Task
alone records a smaller difference; `SDLC-R034` names this case.
After the implementation the content of the design is not changed; only its status may
still become `superseded`. A part of a design that is not
implemented but still wanted is written again as the design of the package that will build
it, and the Task names that package; a part that the operator withdrew is recorded as such.
Only then does the package leave. The design follows the exit rule of its package, so it needs no recovery proof of its
own. That is less than the proof which a Stage 02 document needs today.

**Lifecycle changes.** A kind that this table does not name keeps its present states and
edges. New edges lead forward only.

| Kind | Present states | New states | Added edges | Documents to move |
| --- | --- | --- | --- | --- |
| Workspace decision | `proposed`, `accepted`, `rejected` | Those of a policy | Those of a policy; `accepted` to `active` for the move only | 18 (17 present, 1 from `WORK-001`) |
| Workspace description | `draft`, `in-review`, `active` | Those of a policy | Those of a policy | 0 |
| Requirement | `draft`, `in-review`, `approved` | Also `superseded`, `retired` | `approved` to each new state | 0 |
| Spec and Plan; design the same | `draft`, `in-review`, `approved`, `cancelled` | Also `superseded` | `approved` to `superseded` | 0 |
| Incident | `detected`, `investigating`, `mitigated`, `resolved` | `open` instead of `detected`; also `closed` | `open` to `investigating`; `resolved` to `closed` | 0 |
| Postmortem | `draft`, `in-review`, `published` | Also `superseded` | `published` to `superseded` | 0 |
| Audit, research, data and their packs | `draft`, `in-review`, `published`, `superseded`, `retired` | Without `retired` | None | 0 |
| Evaluation task, score and results | Those of a policy | `draft`, `approved`, `active`, `completed`, `cancelled` | `draft` to `approved`; `approved` to `active`; `active` to `completed`; each open state to `cancelled` | 0 (one present record is `active`) |

The states of a policy are `draft`, `in-review`, `active`, `deprecated`, `superseded` and
`retired`. A refused decision is not kept as a record; it stays as a rejected alternative
where the choice is recorded. New states and edges come first, then the documents move,
and an old state leaves in a later pull request, after a search on `main` finds no
document in it.

The class of some states changes too. Incident `resolved` and Postmortem `published` are
`terminal` today and become `current`, because an edge now leaves them; their recorded
facts stay unchanged. `open` is `current`; `closed` and each new `superseded` or `retired`
state are `terminal`. For an evaluation record `approved` and `active` are `current`, and
`completed` and `cancelled` are `terminal`. A document becomes `superseded` only when a current successor of the
same kind names it. A Spec becomes `superseded` only when its Tasks are terminal, and an
open criterion goes to the successor first.

A Requirement that is `superseded` or `retired` moves to `docs/98.archive/` with its archive
metadata. There it carries `status: "deprecated"`, as `DOCLIFE-R020` requires, and
`archive_reason` says which of the two it was. The disposition text and diagram of the
lifecycle policy change with this rule. By contrast, a Spec, design, Plan and Task leave with their package through Git history.

`LIFECYCLE-PACKAGE-EXIT` today refuses a Spec or Plan edit in a package whose Tasks are all
terminal. `WORK-004` admits one exception: the change of a Spec, Plan or design from
`approved` to `superseded` that changes only `status`, `version` and `updated`, while a
current successor names it. A negative test proves that every other edit is still refused.

**Language.** The Registry gives each profile one language for new text. The prompts of a
form use the language of the document that it creates. The check reads the prompt text
only and ignores the registered marker, headings and keys. Existing text stays valid.

**Diagrams.** Under `docs/00.workspace/` a diagram is a `DIAGRAM` block with its SVG. A
fenced Mermaid block is refused there and stays valid in a design. A diagram that only
repeats a table or another diagram is removed instead of redrawn.

##### Failure Behavior

- The document checks refuse, each with a named diagnostic: a missing answer, `None:`
  without a reason or beside an existing design, a missing design, a wrong path,
  identity or parent, a second design in one package, a `DIAGRAM` block in a design, a Plan
  approved before its design, an approval receipt without the present hash of the design,
  the exit of a package whose design another current Spec uses, a link to the design of
  another package, a fenced Mermaid block
  under `docs/00.workspace/`, and a new use of the prefixes in `DEC-0003`.
- A form with a prompt in the other language fails its check.
- A new file under `docs/02.architecture/` matches no profile and fails.
- A revert restores the stage and the forms. Issued rule IDs stay as retired rows, versions
  move forward, and a status returns only by a declared edge.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | No tracked file lies under `docs/02.architecture/`, and no current document, form, Registry entry, schema, route or check offers that stage. Only historical records, workspace decisions, this package until its exit, the archive, `CHANGELOG.md`, the negative tests and the sentence that reserves the number and the prefixes still name it. A negative test proves that a new file under that path and a new use of a reserved prefix are refused. |
| AC-0002 | A valid `design.md` passes the document checks. Each refusal under Failure Behavior that concerns a design, its answer, its approval or its exit has a negative test. |
| AC-0003 | The Spec form asks the design question, and a Spec without an answer cannot leave `draft`. |
| AC-0004 | A Plan cannot become `approved` before the design that its Spec uses, a changed design loses its approval, and a package exit removes the design with the package. |
| AC-0005 | The Registry holds the accepted lifecycle changes and no other, no document is in a removed state, and the policies name the same states. |
| AC-0006 | Every form has prompts only in the language of the document that it creates, and a check refuses a mixed form. |
| AC-0007 | Language, writing form, form shape and lifecycle each have one owner; other places link to it. No rule ID is reused or removed. |
| AC-0008 | No file under `docs/00.workspace/` holds a fenced Mermaid block. Each of the seven diagrams is either a checked diagram with at most nine nodes or is removed with a recorded reason, and no meaning is lost. A negative test proves that a new fenced block is refused there. |
| AC-0009 | The descriptions README lists the workspace structure and the platform structure in separate tables, and a description names every decision record. |
| AC-0010 | All contract suites pass, also those that a changed file does not select. |
| AC-0011 | The authoring policy states once what each document carries, and the forms of Spec, design, Plan and Task agree with it. |
| AC-0012 | The workspace decision that holds `DEC-0001` to `DEC-0005` and the exception to `LIFECYCLE-PACKAGE-EXIT` is `accepted`, and `WS-AD-0002` names it, before a policy, form or check changes. |
| AC-0013 | The Registry holds every accepted new state and edge, the policies name them, and each document that the table moves is in its new state. A Spec with terminal Tasks can become `superseded`, and any other edit of it is refused. When `WORK-004` ends, no old state has left yet; `AC-0005` covers the later removal. The lifecycle policy and its disposition diagram send a `superseded` or `retired` Requirement to `docs/98.archive/`. |

##### Verification Strategy

Every check runs on synthetic fixtures or on the working tree. A real document is never
the fixture of a test, so that a later deletion breaks nothing.

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-STATIC | Forms, identities, lifecycles, links and routes agree | Working tree and exact index | Local static checks only | Before each commit | Command, exit code and gate count |
| CHK-SUITES | No unselected regression is broken | Working tree | Local static checks only | Before each pull request leaves draft | Result of all 14 suites |
| CHK-REVIEW | Meaning is kept, and policy, form and check say the same | Diff with the deleted sources | A reviewer who did not write it, in the write-denied environment | Before each merge | Findings and verdict |
| CHK-CI | The hosted checks pass at the merged head | Pull request head | Hosted runner | Before each merge | Pull request, SHA and check result |

###### Normative and Evidence

[Document authoring](../../00.workspace/03.process/0002-document-authoring.md), [document lifecycle](../../00.workspace/03.process/0003-document-lifecycle.md),
[SDLC](../../00.workspace/03.process/0001-sdlc.md) and [Stage 99](../../99.templates/README.md) are the owners that change.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0012](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0005 | [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) | CHK-STATIC, CHK-REVIEW |
| [REQ-0003-FR-0012](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0007 | [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) | CHK-STATIC, CHK-REVIEW |
| [REQ-0003-FR-0013](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) | CHK-STATIC, CHK-SUITES |
| [REQ-0003-FR-0013](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) | CHK-STATIC, CHK-SUITES |
| [REQ-0003-FR-0013](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0006 | [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) | CHK-STATIC, CHK-SUITES |
| [REQ-0003-FR-0014](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) | CHK-STATIC, CHK-REVIEW |
| [REQ-0003-FR-0014](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0008 | [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) | CHK-STATIC, CHK-REVIEW |
| [REQ-0003-FR-0014](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0009 | [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) | CHK-STATIC, CHK-REVIEW |
| [REQ-0003-FR-0014](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0011 | [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) | CHK-REVIEW |
| [REQ-0003-FR-0014](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0012 | [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) | CHK-STATIC, CHK-REVIEW |
| [REQ-0003-FR-0020](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [WS-ADR-0019](../../00.workspace/02.architecture/02.decisions/0019-package-exit-and-current-namespace-identity.md) | CHK-STATIC |
| [REQ-0003-FR-0020](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0004 | [WS-ADR-0019](../../00.workspace/02.architecture/02.decisions/0019-package-exit-and-current-namespace-identity.md) | CHK-STATIC |
| [REQ-0003-FR-0024](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | N/A — removal of a surface without a consumer | CHK-SUITES |
| [REQ-0003-FR-0027](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0004 | [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) | CHK-STATIC |
| [REQ-0003-FR-0027](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0005 | [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) | CHK-STATIC |
| [REQ-0003-FR-0027](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0013 | [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) | CHK-STATIC, CHK-REVIEW |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | N/A — test obligation of this change | CHK-SUITES, CHK-CI |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0010 | N/A — test obligation of this change | CHK-SUITES, CHK-CI |

## 적용과 확인

### 적용 방법

The operator answers `OQ-0003` and approves the Spec, then the Plan, and
accepts the workspace decision before the first change of a policy, form or check.

### 확인 기준

The Task records the evidence of each criterion. Static checks prove form and relation,
not that a design is good or that nothing was forgotten; the review covers that.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [REQ-0003](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

No external source was adopted.
