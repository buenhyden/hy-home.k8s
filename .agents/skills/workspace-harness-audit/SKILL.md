---
name: "workspace-harness-audit"
description: "Use when auditing workspace-wide SDLC, agent governance, GitOps, scripts, and QA ownership against an approved request."
metadata:
  title: "Workspace Harness Audit"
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

# workspace-harness-audit

## Trigger

### When to Use

Keep broad workspace analysis complete, evidence-backed, and bounded to the
authorized repository work. Narrow document drift belongs to
`docs-stage-conformance` instead.

#### Inputs

This skill takes no input beyond the user's request and the files its Steps name; if a step comes to need another input, list it here.

### When Not to Use

- Repairing narrow document drift; use `docs-stage-conformance`.
- Auditing navigation and owner maps; use `knowledge-map`.
- Auditing cluster security posture; use `k8s-security-audit`.

#### Boundaries

- An audit request implies no live cluster, OpenBao, cloud, paid, credential, or
  remote action.
- A finding about native provider behavior needs runtime evidence. Tracked
  configuration shows intent, never discovery or execution. The execution
  surfaces are the three registry providers: Claude, Codex and Antigravity,
  whose notes live under `.agents/providers/antigravity/`; audit each against
  its own provider note rather than assuming one provider's result for
  another.
- The question budget belongs to one task and survives a resume, a new brief and
  a worktree handoff; a new provider session, a provider switch or a separately
  started child shares it only when `question reserve --parent` links it
  ([request intake](../../../docs/00.workspace/03.process/0001-sdlc.md#request-intake-and-questions)).
  Its value is in `.agents/config/interaction-policy.json`; a same-request handoff creates no
  new authority ([approval and safety](../../../docs/00.workspace/04.quality/0002-approval-and-safety.md)).
  Audit them as those owners state them instead of restating the values.
- Registry inventories, exact gate limits, branch pins, and dated model-fitness
  snapshots stay with their owners. A skill that copies one is itself a finding.
- Durable results belong to canonical documents and Task records. An audit does
  not leave behind a progress, closure, or current-state ledger of its own.

## Procedure

### Steps

The audit runs in the phases below.

#### Workflow Phases

##### Coverage map

Take the reading and the write boundary from
[work lifecycle](../../workflows/work-lifecycle.md) intake. What this audit adds
is the map: every area the request names gets an owner, an acceptance condition,
and an evidence source, recorded before any of them is inspected. An area with
no evidence source is recorded as uninspected rather than as clean, because a
broad audit fails by leaving a silent gap far more often than by reporting a
wrong finding.

##### Authority review

Resolve each instruction, safety constraint, validation signal, and durable
knowledge claim to its current owner: `.agents/roles/registry.json` for roles
and skills, Stage 99 for document contracts, and the central validation registry
for gate selection. Dedicated checkers remain with their skill owner; common
helpers remain shared only for independent consumers. Route outside-doc
authority references through current owners or stage README indexes.
An external catalog, benchmark, or third-party agent definition is evidence or
a strategy lens. It never authorizes expanding the roster or standing up
governance beside an existing owner.

##### Disposition

For each gap, separate what the audit may settle from what it must route.
Remove a duplicate owner only when both tests pass: every current obligation
is promoted to its owner, and no actual consumer remains. Removing a governed
document outside a finished Stage 03 package also needs the recovery proof of
[DOCLIFE-R015](../../../docs/00.workspace/03.process/0003-document-lifecycle.md#requirements).
Execute approved gaps only, change
behavior in the owning Spec, and record priority, dependencies, file ownership,
rollback, and deferred external work in the owning Plan/Task under its existing
package IDs.

##### Verification and handoff

Follow [quality policy](../../../docs/00.workspace/04.quality/0001-quality.md) and the work-lifecycle
completion sequence. Check every acceptance item against current files and
actual command results rather than against the intake map, and carry each
unresolved item into the handoff by name.

### Failure Handling

This skill has no failure branch of its own; a failing step is reported and the work lifecycle's bounded-attempt stop rule applies. If a step needs its own recovery, add it here.

## Outputs

### Artifacts

A requirement-to-owner coverage map, bounded disposition decisions, approved
implementation evidence, validation limitations, and a concrete next owner.

### Handoff

This skill completes and hands off through the work lifecycle's Completion steps and adds no field beyond what its Steps state; if it needs one, list it here.

## Verification

### Checks

This skill defines no verification step separate from its Steps; the checks the invoking task selects under the quality policy apply. If it needs a separate one, list it here.

### Limits

An audit request implies no live cluster, OpenBao, cloud, paid, credential or remote action, and tracked configuration shows intent, never discovery or execution. An area with no evidence source is recorded as uninspected rather than clean.
