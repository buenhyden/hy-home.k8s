---
name: "knowledge-map"
description: "Use when auditing governance navigation, role/skill references, stage indexes, or current cross-links."
metadata:
  title: "Knowledge Map"
  version: "1.3.0"
  type: "governance/skill"
  status: "active"
  owner: "platform"
  updated: "2026-11-20"
disable-model-invocation: true
---

Read `docs/00.workspace/04.quality/0002-approval-and-safety.md` and the selected role before
using this procedure. Skill invocation grants no authority
([EXEC-R005](../../governance/agent-execution.md#requirements)).

# knowledge-map

## Trigger

### When to Use

Find stale navigation and duplicate authority without turning an index into a
second policy or role roster.

#### Inputs

This skill takes no input beyond the user's request and the files its Steps name; if a step comes to need another input, list it here.

### When Not to Use

- Repairing one document's profile, heading, or link drift; use `docs-stage-conformance`.
- Choosing where a new document belongs; use `docs-stage-routing`.
- Auditing ownership across governance, GitOps, and QA; use `workspace-harness-audit`.

## Procedure

### Steps

1. Read the relevant gateway, common governance work lifecycle, and document-authoring
   policy; inspect current Git state and the task's authorized write boundary.
2. Resolve exact role and skill paths from `.agents/roles/registry.json`; resolve
   document profiles and indexes from the Stage 99 registry. Read
   `.agents/knowledge/project-map.md` for the tree that owns a path and
   `.agents/knowledge/domains.md` for the entry document of a domain, and
   `.agents/knowledge/glossary.md` for shared term meanings and
   `docs/00.workspace/01.project/0001-glossary.md` for local Kubernetes meanings; take the
   owner path, entry path and validity condition from the row and verify each
   against the tree rather than trusting the row.
3. Apply the current document-authoring rule: outside-doc navigation reaches
   a current owner or stage README, not an individual numbered-stage authority.
   Check bounded observations against the context policy before reusing them.
   Compare current indexes and links with their owners. Classify a finding as
   missing, stale, orphaned, generated drift, or historical-only.
4. Verify each finding against current source files and their canonical indexes.
   A generated graph snapshot is not a required input or an authority for
   current ownership.
5. When the user invokes graphify, read the installed skill before the requested
   pipeline; do not hardcode a user-local installation or run an external
   pipeline implicitly. Refresh generated output only through its authorized
   generator and record tool limitations.
6. Run the relevant link/owner, registry, Markdown, and knowledge-surface checks.
7. Report exact source, target, finding, and minimal repair. Make changes only
   when authorized; preserve completed evidence and route historical
   path disposition to its owning Task.

### Failure Handling

This skill has no failure branch of its own beyond recording tool limitations (Step 5); a failing step is reported and the work lifecycle's bounded-attempt stop rule applies. If a step needs its own recovery, add it here.

## Outputs

### Artifacts

A bounded gap list with current owners, verification results, limitations, and
next owner in the active Task. Do not recreate machine roster tables; progress
follows [context and memory](../../governance/context-and-memory.md#objective). Once the work residue ledger exists, the supervisor records an open gap with no Task owner as a work residue ledger entry.

### Handoff

- `docs/00.workspace/03.process/0002-document-authoring.md`
- `.agents/governance/context-and-memory.md`
- `docs/00.workspace/04.quality/0001-quality.md`
- `.agents/knowledge/README.md`

## Verification

### Checks

This skill defines no verification step separate from its Steps; the checks the invoking task selects under the quality policy apply. If it needs a separate one, list it here.

### Limits

A generated graph snapshot is not a required input or an authority for current ownership, and an index row is verified against the tree rather than trusted. Changes are made only when authorized, and this skill does not run an external pipeline implicitly.
