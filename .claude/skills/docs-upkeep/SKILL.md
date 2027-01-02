---
name: "docs-upkeep"
description: "Audit docs/ for bloated, stale, duplicate, conflicting, or SSOT-violating documents and repair, split, archive, or remove them using a native POSIX Shell scanner (alias: doc-hygiene-auditor)."
metadata:
  title: "Docs Upkeep (Doc Hygiene Auditor)"
  version: "0.1.0"
  type: "governance/skill"
  status: "draft"
  owner: "platform"
  updated: "2027-01-02"
disable-model-invocation: true
---

Read `docs/00.workspace/04.quality/0002-approval-and-safety.md` and the selected role before
using this procedure. Skill invocation grants no authority
([EXEC-R005](../../governance/agent-execution.md#requirements)).

# docs-upkeep

## Trigger

### When to Use

Use this skill (alias `doc-hygiene-auditor`) when auditing `docs/` across the repository
for bloated documents, stale `updated` dates, SSOT violations, conflicts with current
implementation or sibling documents, missing implementation updates, or leftover
over-engineered governance files.

### When Not to Use

- Fixing a single known profile violation on one file; use `docs-stage-conformance`.
- Choosing a stage and template for a brand-new document; use `docs-stage-routing`.

#### Boundaries

Never edit `docs/98.archive/` historical records or invent policy authority. Follow the
three-directory (`.agents/`, `.claude/`, `.codex/`) and two-file (`AGENTS.md`, `CLAUDE.md`)
layout invariant and keep `docs/00.workspace/02.architecture/` nested.

## Procedure

### Steps

1. Run the native POSIX Shell hygiene scanner [docs-upkeep.sh](scripts/docs-upkeep.sh)
   from the repository root (`bash .agents/skills/docs-upkeep/scripts/docs-upkeep.sh`).
2. Classify each finding into one of six dispositions: update in place, supplement missing
   facts, split bloated files, merge SSOT duplicates, supersede/archive per lifecycle policy,
   or delete obsolete stubs.
3. Apply approved fixes at each canonical owner without breaking cross-document links or
   renumbering existing IDs.
4. Re-run [docs-upkeep.sh](scripts/docs-upkeep.sh), `bash scripts/verify-fast.sh`, and the
   strict document validators (`validate-markdown-profiles.py`, `validate-links-and-owners.py`,
   `validate-document-lifecycle.py`).

### Failure Handling

Stop and report when a conflict spans two canonical policy owners or requires deleting an
untracked file without operator approval.

## Outputs

### Artifacts

A structured hygiene scan summary from [docs-upkeep.sh](scripts/docs-upkeep.sh), scoped
remediation diffs, and passing static verification outputs.

### Handoff

Complete and hand off through the work lifecycle's Completion steps.

## Verification

### Checks

Run `bash .agents/skills/docs-upkeep/scripts/docs-upkeep.sh`, `bash scripts/verify-fast.sh`,
and the selected strict document validators.

### Limits

Static hygiene scanning detects structural bloat, staleness, forbidden legacy paths, and
missing anchors; semantic conflicts still require human or independent-evaluator review.
