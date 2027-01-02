---
name: "request-codification-review"
description: "Run the periodic weekly review of recent commits and request patterns to promote recurring workflows into 0-token guards, skills, rules, or governance and prune stale rules."
metadata:
  title: "Request Codification Review"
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

# request-codification-review

## Trigger

### When to Use

Use this skill on the configured `weekly` cadence (`.agents/config/workspace-profile.yaml`)
or on explicit request to review accumulated request patterns, review findings, and hook
blocks for promotion into deterministic code, skills, rules, or governance.

### When Not to Use

- Executing an immediate one-off implementation task; follow the normal work lifecycle.
- Reporting upstream defects to `Project-Template`; use `template-feedback`.

#### Boundaries

Follow the priority order: zero-token native guard code first, then modular skill (merging
into an existing skill before adding a new one), then conditional rule, then governance
policy. Never codify one-off scratch tasks, and prune rules inactive for more than 30 days.

## Procedure

### Steps

1. Run [codification-review.sh](scripts/codification-review.sh) to inspect the configured
   cadence (`weekly`), recurrence threshold (`min_recurrence_threshold: 2`), stale-rule
   window (`30` days), and recent repository commit scopes over the review window.
2. Identify patterns recurring at least twice across commits, review comments, or hook
   denials, and check whether an existing guard or skill can absorb each pattern.
3. Propose concrete promotions with a matching regression test or `scripts/verify-fast.sh`
   check, and list any stale rules or dead hooks eligible for removal.
4. Record accepted promotions in the active task and verify with `bash scripts/verify-fast.sh`
   and the affected contract tests.

### Failure Handling

Stop and escalate to the operator if a proposed promotion alters `Tier 3` approval
boundaries or removes an active security guard.

## Outputs

### Artifacts

A structured weekly codification report produced by
[codification-review.sh](scripts/codification-review.sh) listing promotion candidates and
stale-rule prune candidates.

### Handoff

Complete and hand off through the work lifecycle's Completion steps.

## Verification

### Checks

Run `bash .agents/skills/request-codification-review/scripts/codification-review.sh` and
`bash scripts/verify-fast.sh`.

### Limits

Commit-scope frequency is a signal for review, not automatic authority to edit policies or
hooks without verifying regression tests.
