---
name: "rca-methodology"
description: "Use when performing root cause analysis with 5 Whys, Fishbone diagrams, Fault Tree Analysis, change analysis, incident cause analysis, or cognitive-bias checks. Timeline reconstruction and remediation planning are outside this skill's scope."
metadata:
  title: "RCA Methodology"
  version: "1.1.0"
  type: "governance/skill"
  status: "active"
  owner: "platform"
  updated: "2026-11-17"
disable-model-invocation: true
---

Read `docs/00.workspace/04.quality/0002-approval-and-safety.md` and the selected role before
using this procedure. Skill invocation grants no authority
([EXEC-R005](../../governance/agent-execution.md#requirements)).

# RCA Methodology — Tracing an Incident to Its Cause

## Trigger

### When to Use

Choose a root cause analysis technique for a cluster incident, apply it against
captured evidence, and return the result in the structure this skill owns.

#### Inputs

`references/techniques.md` holds the four techniques (5 Whys, Fishbone, Fault Tree
and Change Analysis) worked through on a cluster incident, with a cognitive bias
checklist, their pitfalls and the selection guide. It is read for
the technique in use rather than in full, since an analysis applies one or two.

### When Not to Use

- Reconstructing the timeline or planning remediation; use `incident-postmortem`.
- Turning the remediation into a repeatable procedure; use `ops-runbook`.

## Procedure

### Steps

1. State the problem as one observable fact with a time boundary. An analysis
   that starts from a suspicion inherits it as a conclusion.
2. Choose the technique with the selection guide in
   `references/techniques.md`. A linear chain, compound causes, a
   safety-critical failure, and a post-deployment failure each suit a different
   one, and combining 5 Whys with change analysis covers most cases.
3. Apply it against evidence that was captured, citing a log, event, or metric
   at each step. A step that rests on recollection is marked as such rather
   than left to read as established.
4. Run the cognitive-bias checklist before concluding. It exists because the
   first plausible cause is the one an analysis stops at.
5. Return the result in the Output Format below.

### Failure Handling

This skill has no failure branch of its own; a failing step is reported and the work lifecycle's bounded-attempt stop rule applies. If a step needs its own recovery, add it here.

## Outputs

### Artifacts

The result structure is stated under Output Format.

#### Output Format

Return scratch RCA output in the response when acting in a read-only role. An
explicitly authorized author may record it in the assigned Task. Where a
durable finding then belongs is owned by the `incident-postmortem` skill and
the Stage 99 profile it names; this skill owns the technique and the structure
below, not the destination. Use this structure:

```markdown
# Root Cause Analysis

## Primary Root Cause

[One-sentence statement of the confirmed root cause]

## Contributing Factors

| Factor   | Category                                           | Evidence                     |
| -------- | -------------------------------------------------- | ---------------------------- |
| [Factor] | [People/Process/Technology/Environment/Monitoring] | [Log/event/metric reference] |

## Technique Trace

[The steps of each technique applied (5 Whys chain, Fishbone categories, fault
tree, or change table), each step citing its evidence, ending in the root cause]

## Bias Checks Performed

- [ ] Counterexamples searched
- [ ] Evidence-based (not verbal assumption)
- [ ] System/process focus confirmed (no blame language)
```

### Handoff

This skill completes and hands off through the work lifecycle's Completion steps and adds no field beyond what its Steps state; if it needs one, list it here.

## Verification

### Checks

This skill defines no verification step separate from its Steps; the checks the invoking task selects under the quality policy apply. If it needs a separate one, list it here.

### Limits

A step that rests on recollection is marked as such and is not presented as established. This skill owns the technique and structure but not where a durable finding belongs, which the `incident-postmortem` skill and its Stage 99 profile own.
