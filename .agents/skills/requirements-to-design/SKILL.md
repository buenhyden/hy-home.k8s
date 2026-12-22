---
name: "requirements-to-design"
description: "Use when tracing Requirement Package members to relevant Architecture Descriptions, ADRs, and Spec contracts."
metadata:
  title: "Requirements To Design"
  version: "1.1.1"
  type: "governance/skill"
  status: "active"
  owner: "platform"
  updated: "2026-12-22"
disable-model-invocation: true
---

Read `docs/00.workspace/04.quality/0002-approval-and-safety.md` and the selected role before
using this procedure. Skill invocation grants no authority
([EXEC-R005](../../governance/agent-execution.md#requirements)).

# requirements-to-design

## Trigger

### When to Use

Use this skill as its frontmatter description states.

### When Not to Use

- Turning an approved Spec into ordered implementation work; use `execution-plan`.
- Choosing where the resulting design document belongs; use `docs-stage-routing`.

#### Boundaries

Requirements remain solution-independent. Architecture owns structure and
durable choices; Spec owns change-specific implementation behavior. Use
`docs-stage-routing` for authoring and `execution-plan` for implementation order.

## Procedure

### Steps

1. Read the Requirement Package and extract complete member IDs such as
   `REQ-0001-FR-0001`, `REQ-0001-NFR-0001`, and `REQ-0001-IF-0001`.
2. Identify relevant current Architecture Descriptions and accepted ADRs.
   Requirement evidence does not require an invented architecture artifact
   when no structural decision or view is needed.
3. Trace each relevant requirement to architecture rationale and the owning
   Spec's behavior/acceptance contract. Executable OpenAPI, GraphQL, and Proto
   definitions belong to that Spec package, not Stage 01. A durable document
   points to the current durable owner of the obligation (the requirement,
   architecture or operations document), never to an owning Spec as its canon.
4. Report covered, partial, missing, or not-applicable relationships with
   evidence. Do not auto-create an ADR or implementation document.
5. When authorized, update forward links to the current owners through the selected
   profiles and verify complete stable IDs and path ownership.

### Failure Handling

Report the failing step; the work lifecycle's bounded-attempt stop rule applies.

## Outputs

### Artifacts

A bounded traceability/gap map with full requirement IDs and current owners,
plus any authorized link repair and validation evidence.

### Handoff

Complete and hand off through the work lifecycle's Completion steps.

## Verification

### Checks

The checks the invoking task selects under the quality policy apply.

### Limits

The traceability map reports covered, partial, missing or not-applicable relationships and does not auto-create an ADR or implementation document. Requirement evidence does not require an invented architecture artifact when no structural decision or view is needed.
