---
title: "Design in the Spec Package and Shared Form Standards"
version: "0.1.0"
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

The operator chose on `2026-12-31` to remove the empty stage, to keep designs in the
Spec package, and to share one standard for language, form and lifecycle across the
workspaces. The wording of that shared standard was still waiting for its independent
review on that day. This Spec states the contract for this repository in its own words.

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
form is a result of this very change, so the decisions stand in the table below. The
operator accepts them with this Spec, and the implementation records them as one new
workspace decision and in `WS-AD-0002`.

| Decision | Choice | Reason | Rejected |
| --- | --- | --- | --- |
| DEC-0001 | One optional `design.md` per package holds structure and decisions | A design serves one change, and one approval, update and removal then covers it | Keep Stage 02 empty for later; put structure into `spec.md`, which mixes contract and construction |
| DEC-0002 | Every new Spec answers whether a design is needed | A missing answer cannot be told from a forgotten design | Require a design for every Spec |
| DEC-0003 | The number 02 stays unused, and the codes `PROD-AD` and `PROD-ADR` stay reserved | Past records keep their meaning (`DOCLIFE-R022`) | Renumber the stages |
| DEC-0004 | Requirement, Spec, Plan and Task bodies stay English | The repository decided this already in its [form README](../../99.templates/README.md), and each kind has one language | Translate the forms and the documents |
| DEC-0005 | A design uses fenced Mermaid only; the workspace descriptions use checked diagrams only | A design leaves with its package, so a generated drawing would be thrown away | Draw an SVG for each design |

##### Consumers

- Operator, document authors and reviewers.
- Roles and Skills that route or check documents, above all `architect`, `doc-writer`,
  `docs-stage-routing` and `requirements-to-design`.
- The Registry, its schemas, the document validators, the validation routes and their
  tests; `CODEOWNERS` and the pull request labels.

#### Scope

##### In Scope

- A profile, a form and checks for `design.md`, and a `Design` answer in the Spec form.
- Removal of `docs/02.architecture/`, its two forms and profiles, and every current
  sentence, route or check that reads them.
- The rules for language, writing form, form shape and lifecycle, each at one owner.
- Prompts of every form in the language of the document that the form creates.
- The lifecycle domains of the table under Inputs and Outputs, and the status of the 17
  workspace decision records.
- A separate index table for the workspace structure and the platform structure in the
  workspace descriptions README.
- The seven fenced Mermaid diagrams of the workspace descriptions.

Open question, owner operator:

- **OQ-0001** (changes `AC-0005`): may the 17 workspace decision records change their
  status word from `accepted` to `active`, with no other change of their text? The
  recommended answer is yes, because the kind then shares the lifecycle of the policies
  and the descriptions. If the answer is no, `proposed`, `accepted` and `rejected` stay
  for that kind and `AC-0005` names the exception.

Assumptions:

- The shared standard passes its independent review without a change of meaning. The
  first work unit compares the reviewed wording with this Spec before any other work.
- No design is waiting. A design that appears before the implementation starts goes into
  the package of its own Spec.

##### Out of Scope

- Rewriting finished records, quotations or existing sentences only for style. The
  writing rules apply to new text and to text that is changed for another reason.
- The Korean and English split of the documents (`DEC-0004`).
- Kubernetes manifests, the live cluster, and the archive.
- The review of the whole document structure and SDLC by an agent that follows only the
  documents. It is the next, separate change.

#### Behavior Contract

##### Inputs and Outputs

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
Several Specs may share the design of the first one; that package then stays until the
last of them is implemented.

**Order.** The design is reviewed with its Spec and approved before the Plan. A Plan is
not `approved` while the design of its package is not. After the implementation the
meaning moves by the existing transfer table of the
[lifecycle policy](../../00.workspace/03.process/0003-document-lifecycle.md#stage-02-transfer), which then names the
design as its source. The approved design is not rewritten to match the result; the Task
records each departure. It leaves with its package.

**Lifecycle domains.** Each kind uses one row, and a new kind takes the closest row.

| Kind | States |
| --- | --- |
| Policy, role, Skill, operating document, workspace description and decision | `draft`, `in-review`, `active`, `deprecated`, `superseded`, `retired` |
| Requirement | `draft`, `in-review`, `approved`, `superseded`, `retired` |
| Spec, design, Plan | `draft`, `in-review`, `approved`, `cancelled`, `superseded` |
| Task | `draft`, `ready`, `in-progress`, `blocked`, `completed`, `cancelled` |
| Incident | `open`, `investigating`, `mitigated`, `resolved`, `closed` |
| Postmortem, audit, research, data | `draft`, `in-review`, `published`, `superseded` |

**Diagrams.** In `docs/00.workspace/` a diagram is a `DIAGRAM` block with its SVG. A
fenced Mermaid block is refused there and stays valid in a design. A diagram that only
repeats a table or another diagram is removed instead of redrawn.

##### Failure Behavior

- A missing `Design` answer, a wrong path, identity or parent, a second design in one
  package, a `DIAGRAM` block in a design, or a Plan approved before its design fails the
  document checks with a named diagnostic.
- A form with a prompt in the other language fails its check.
- A new file under `docs/02.architecture/` matches no profile and fails.
- If the reviewed shared standard differs in meaning, this Spec returns to `in-review`
  before any dependent work.
- Reverting the merge commits in reverse order restores the former stage and forms.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | No tracked file lies under `docs/02.architecture/`, and no current document, form, Registry entry, schema, route or check offers that stage. Only the archive, `CHANGELOG.md`, incident records and the reserved codes still name it. |
| AC-0002 | A valid `design.md` passes the document checks. Each refusal under Failure Behavior has a negative test. |
| AC-0003 | The Spec form asks the design question, and a Spec without an answer cannot leave `draft`. |
| AC-0004 | A Plan cannot become `approved` before the design of its package, and a package exit removes the design with the package. |
| AC-0005 | The Registry holds exactly the lifecycle domains above, every current document has a state of its row, and the decision on `OQ-0001` is applied. |
| AC-0006 | Every form has prompts only in the language of the document that it creates, and a check refuses a mixed form. |
| AC-0007 | Language, writing form, form shape and lifecycle each have one owner; other places link to it. No rule ID is reused or removed. |
| AC-0008 | The workspace descriptions hold no fenced Mermaid block. Each of the seven diagrams is either a checked diagram with at most nine nodes or is removed with a recorded reason, and no meaning is lost. |
| AC-0009 | The descriptions README lists the workspace structure and the platform structure in separate tables, and a check refuses a decision record that no description names. |
| AC-0010 | All contract suites pass, also those that a changed file does not select. |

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
| [REQ-0003-FR-0020](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [WS-ADR-0019](../../00.workspace/02.architecture/02.decisions/0019-package-exit-and-current-namespace-identity.md) | CHK-STATIC |
| [REQ-0003-FR-0020](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0004 | [WS-ADR-0019](../../00.workspace/02.architecture/02.decisions/0019-package-exit-and-current-namespace-identity.md) | CHK-STATIC |
| [REQ-0003-FR-0024](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | N/A — removal of a surface without a consumer | CHK-SUITES |
| [REQ-0003-FR-0027](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0004 | [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) | CHK-STATIC |
| [REQ-0003-FR-0027](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0005 | [WS-AD-0002](../../00.workspace/02.architecture/01.descriptions/0002-document-governance-and-lifecycle-architecture.md) | CHK-STATIC |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | N/A — test obligation of this change | CHK-SUITES, CHK-CI |
| [REQ-0003-FR-0028](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0010 | N/A — test obligation of this change | CHK-SUITES, CHK-CI |

## 적용과 확인

### 적용 방법

The operator answers `OQ-0001` and approves the Spec before the Plan. The implementation
starts after the shared standard has passed its review.

### 확인 기준

The Task records the evidence of each criterion. Static checks prove form and relation,
not that a design is good or that nothing was forgotten; the review covers that.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [REQ-0003](../../01.requirements/0003-workspace-agent-governance-platform.md) |

### 외부 근거

외부 자료는 채택하지 않았다.
