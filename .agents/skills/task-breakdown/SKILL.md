---
name: "task-breakdown"
description: "Use when decomposing an approved implementation Plan into bounded executable Task records."
metadata:
  title: "Task Breakdown"
  version: "1.2.2"
  type: "governance/skill"
  status: "active"
  owner: "platform"
  updated: "2026-12-22"
disable-model-invocation: true
---

Read `docs/00.workspace/04.quality/0002-approval-and-safety.md` and the selected role before
using this procedure. Skill invocation grants no authority
([EXEC-R005](../../governance/agent-execution.md#requirements)).

# task-breakdown

## Trigger

### When to Use

Use this skill as its frontmatter description states.

### When Not to Use

- Producing the ordered Plan the Task records come from; use `execution-plan`.
- Choosing the template and owner for the Task record; use `docs-stage-routing`.

#### Boundaries

A Task may touch several related files or require several checks; do not split
it merely to satisfy an artificial one-file/one-check rule. Ownership and
reviewability determine the unit. Delegation still requires authorization.

## Procedure

### Steps

1. Read the Spec and Plan work breakdown; preserve approved work-package IDs.
2. Define each independently reviewable logical unit with exact ownership,
   dependencies, acceptance, approval boundaries, and verification. Parallel
   units, write sets and worker rules follow
   [delegated development](../../workflows/delegated-development.md).
3. Allocate an unused package-qualified Task ID using the Stage 99 registry.
   Never duplicate an ID inside the current namespace. A new ID exceeds every
   number of its family in the comparison base; never renumber an existing
   Task ([workspace rule 3](../../../docs/00.workspace/AGENTS.md) and WS-ADR-0019).
4. Read the registry-selected `sdlc/task` template and create its Task record
   under the Spec package. Use its initial status and legal lifecycle rather
   than a generic draft/completed convention. A role without write permission returns the draft and routes the write to `doc-writer`.
5. Link the Task, Plan, and Spec as required by their profiles.
6. Keep status, validation evidence, review, rollback, residual risk, and next
   owner in that Task. Progress follows [context and memory](../../governance/context-and-memory.md#objective).

### Failure Handling

Report the failing step; the work lifecycle's bounded-attempt stop rule applies.

## Outputs

### Artifacts

Ordered, profile-conformant Task records with complete acceptance and evidence
requirements, ready for authorized execution.

### Handoff

Complete and hand off through the work lifecycle's Completion steps.

## Verification

### Checks

The checks the invoking task selects under the quality policy apply.

### Limits

The Task records created are ready for authorized execution but do not themselves authorize it, since delegation still requires authorization. A role without write permission returns the draft and routes the write to `doc-writer`.
