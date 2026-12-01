---
title: "Document Reference Contracts"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-02"
artifact_id: "SPEC-0258"
---

# Document Reference Contracts Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the change contract for prompt C06-CONTRACTS of package
`workspace_governance_precutover_3_2_0_20261201`: the local adoption of the
common document core is separated from the shared core, the reference
contract 1.0.0 is adopted and checked by the document link parser, and
durable documents stop linking temporary documents. The platform owner and
reviewers use it before the merge.

### 책임과 적용 범위

This Spec owns the behavior and acceptance criteria. The [Plan](plan.md)
owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-document-reference-contracts.md) owns execution and
evidence.

## 내용 계약

### 입력과 전제

The package design D06 states that the K8s copy of the common document core
1.1.0 differs from the shared core only by its `state`, that the adoption
belongs in the local binding, and that the reference contract 1.0.0 is
adopted with the same meaning. Its machine rule is classification first:
the registered router may link the exact stage roots without an anchor, and
durable documents must not link temporary `docs/02.architecture` or
`docs/03.specs` content. Before the final cutover, a reference that already
exists in a Spec package removed at P17 is reported as pending disposition,
not as a pass. Work starts at `main@9148d481`.

### 본문과 규칙

#### Overview

##### Goal

- The core file is byte-identical to the shared core, and the registry
  binding alone records the K8s adoption and its approval.
- The reference contract 1.0.0 is adopted in the registry, and the link
  parser enforces its rules on Markdown, HTML, wikilink, MDX and frontmatter
  references.
- Durable documents link no temporary content.
- Document versions stay exact `X.Y.Z`, and no SSH-only acceptance gate
  remains.

###### Owning Requirements

[REQ-0003-FR-0006](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns the document form, and
[REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md)
owns self-describing current documents.
[AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md)
stays the architecture owner.

##### Consumers

The consumers are the document validators, the staged QA route, and people
and agents who read durable documents.

#### Scope

##### In Scope

- The common core file, its registry binding and the binding reader.
- The reference contract file, its registry binding, the registry schema and
  the link parser with its tests.
- Durable documents that link temporary content.

##### Out of Scope

These are out of scope:

- the Archived Lineage requirement of package exit and the reservation of
  earlier IDs, which C11 replaces;
- plain-text mentions of temporary IDs, which the P17 renumbering handles;
- file moves, renames and renumbering, which P17 performs;
- other repositories.

#### Behavior Contract

##### Inputs and Outputs

The link parser classifies each reference by source role and normalized
target before it applies a rule. A protected target that cannot be classified
is an error. A pending entry matches one unchanged source line; an edited
line, a new reference, a stale entry or an entry outside a Spec package fails.

##### Failure Behavior

A rollback is a revert of the commit.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | The core file equals the shared core byte for byte; the earlier digest and the single `state` difference were verified first; the binding records the new digest and keeps the existing approval; the reader rejects a core that claims local adoption and reads adoption only from the binding. |
| AC-0002 | The reference contract 1.0.0 is adopted in the registry, and the link parser reports each forbidden reference by rule ID, lets the registered router link the exact stage roots without an anchor, rejects other READMEs, anchors and nested package READMEs, and reports pending entries as `PENDING_DISPOSITION`. |
| AC-0003 | No durable document links temporary content, and the full link check reports no reference error. |
| AC-0004 | Document versions stay exact `X.Y.Z` under the existing parser, and no SSH-only acceptance gate exists. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REG | Failing then passing regressions | Tests | Repository static | Once | Task Results |
| CHK-TREE | Full link, registry and lifecycle checks | Working tree | Repository static | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

D06 of the package and its reference contract define the rules.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0006](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression and file comparison |
| [REQ-0003-FR-0006](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression |
| [REQ-0003-FR-0022](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Full link check |
| [REQ-0003-FR-0006](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0004 | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) | Regression and search |

## 적용과 확인

### 적용 방법

The link parser applies the contract on every document check.

### 확인 기준

All evidence is repository-static.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Workspace agent governance requirements](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| designs | [AD-0006](../../00.workspace/02.architecture/01.descriptions/0006-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is adopted.
