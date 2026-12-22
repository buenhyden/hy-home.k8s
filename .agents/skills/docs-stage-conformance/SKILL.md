---
name: "docs-stage-conformance"
description: "Use when repairing scoped document-profile, README, heading, or cross-link drift without changing historical meaning."
metadata:
  title: "Docs Stage Conformance"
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

# docs-stage-conformance

## Trigger

### When to Use

Use this skill as its frontmatter description states.

#### Inputs

This skill takes no input beyond the user's request and the files its Steps name; if a step comes to need another input, list it here.

### When Not to Use

- Choosing the owner and template for a document that has neither yet; use `docs-stage-routing`.
- Auditing navigation and owner maps across the tree rather than one document; use `knowledge-map`.

#### Boundaries

Registry/template prompts are not authored-body errors. Do not use broad custom
scans as proof when a canonical validator already owns the rule. Report an
unclear ownership or required semantic change before expanding the task.

## Procedure

### Steps

1. Read the relevant gateway, document-authoring policy, current Git state,
   selected Stage 99 profile/template, and owning README.
2. Identify concrete profile, heading, link, index, or authority drift before editing. For a broad governance audit use
   `workspace-harness-audit` instead.
3. Apply the smallest authorized fix. Preserve current facts; a historical
   disposition is decided and reported by its owner, not by this repair;
   a new ID exceeds its family in the comparison base, an existing document is
   never renumbered ([workspace rule 3](../../../docs/00.workspace/AGENTS.md) and WS-ADR-0019), and trial-and-error history is
   not written into the current canon to satisfy a profile.
4. Update affected navigation and exact current consumers together.
5. Run the applicable strict document validators, link/owner and knowledge-surface checks,
   then the quality-policy completion sequence.
6. Record scope, commands, results, limitations, and next owner in the active
   Task. Do not create a new package merely for a narrow cleanup;
   progress follows [context and memory](../../governance/context-and-memory.md#objective).

### Failure Handling

This skill's stop condition is stated under Boundaries: an unclear ownership or a required semantic change is reported before the task is expanded; any other failing step is reported and the work lifecycle's bounded-attempt stop rule applies. If a step needs its own recovery, add it here.

## Outputs

### Artifacts

A scoped conformance diff and reproducible validation evidence without altered
historical or runtime claims.

### Handoff

This skill completes and hands off through the work lifecycle's Completion steps and adds no field beyond what its Steps state; if it needs one, list it here.

## Verification

### Checks

This skill defines no verification step separate from its Steps; the checks the invoking task selects under the quality policy apply. If it needs a separate one, list it here.

### Limits

A scoped conformance diff does not alter historical or runtime claims, and registry or template prompts are not authored-body errors. A broad custom scan is not proof when a canonical validator already owns the rule.
