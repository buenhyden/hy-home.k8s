---
name: "risk-report"
description: "Use when identifying, scoring, and reporting cluster-specific operational or security risks as a cluster risk report."
metadata:
  title: "Risk Report"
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

# risk-report

## Trigger

### When to Use

Define how to identify, score, and report cluster risks in a repeatable format for `hy-home.k8s`.

#### Inputs

This skill takes no input beyond the user's request and the files its Steps name; if a step comes to need another input, list it here.

### When Not to Use

- Auditing cluster security posture; use `k8s-security-audit`.
- Matching manifests to known-bad shapes; use `vulnerability-patterns`, which owns pattern-to-level.
- Analysing an incident that already happened; use `rca-methodology`.

#### Constraints

- Record risks in the response or under the active Plan's Constraints, under its
  Risks and Mitigations heading, resolved from the current Plan template
  (see [Stage 99 templates](../../../docs/99.templates/README.md)) rather than a
  fixed level; no
  separate risk register exists.
- Keep the report specific to `hy-home.k8s`.
- Prefer repository and approved inspection evidence over generic risk lists.
- A risk whose likelihood rests on no evidence is not scored. Record it as an
  open question, because an invented score is harder to retract than a stated gap.

## Procedure

### Steps

#### Workflow Steps

1. Identify risks across security, availability, operations, and change management.
2. Score each risk with the scale below.
3. Record leading indicators or monitoring hooks where applicable.
4. Produce a cluster-specific risk summary with recommended actions.

#### Scoring

Rate likelihood from the evidence in hand rather than from intuition, so two
reviewers reading the same repository reach the same row.

| Likelihood   | Meaning                                                                     |
| ------------ | --------------------------------------------------------------------------- |
| **Likely**   | Observed in this repository or cluster now, or it has already happened here |
| **Possible** | The enabling condition is present but no occurrence is observed             |
| **Unlikely** | It needs a condition that is absent and would itself take a change          |

Rate impact by blast radius rather than by how alarming the finding sounds.

| Impact       | Meaning                                                        |
| ------------ | -------------------------------------------------------------- |
| **Severe**   | Credential exposure, data loss, or cluster-wide unavailability |
| **Moderate** | One namespace or workload degraded, recoverable by rollback    |
| **Minor**    | Operational friction with no user-visible effect               |

The pair gives the level. Rows are likelihood, columns are impact.

| Likelihood   | Minor  | Moderate | Severe   |
| ------------ | ------ | -------- | -------- |
| **Likely**   | MEDIUM | HIGH     | CRITICAL |
| **Possible** | LOW    | MEDIUM   | HIGH     |
| **Unlikely** | LOW    | LOW      | MEDIUM   |

The level decides how the risk is carried.

| Level    | Disposition                                                    |
| -------- | -------------------------------------------------------------- |
| CRITICAL | Blocking — the change under review does not proceed            |
| HIGH     | Release-blocking — name the owner and the release it blocks    |
| MEDIUM   | Monitor-only — name a review cue and the signal that raises it |
| LOW      | Monitor-only — revisit at the next risk review                 |

These four level names share their meaning with the security skills, so a
reviewer holding both reads one vocabulary. The dispositions differ by purpose:
this table says how a tracked risk is carried, while `k8s-security-audit` says
what a finding obliges (for example MEDIUM is fixed within the sprint there and
monitor-only here). Where `vulnerability-patterns`
has already assigned a severity to a manifest pattern, take that severity as
given; this matrix scores what no pattern table has classified.

### Failure Handling

- If live inspection is unavailable, fall back to repository-backed static analysis and state the limitation.
- If security-critical findings emerge, escalate to the security review owner.
- If ownership or routing is unclear, escalate to the supervising owner.

## Outputs

### Artifacts

- A structured risk summary
- Severity-ranked recommendations
- Monitoring or review cues for follow-up work

### Handoff

This skill completes and hands off through the work lifecycle's Completion steps and adds no field beyond what its Steps state; if it needs one, list it here.

## Verification

### Checks

This skill defines no verification step separate from its Steps; the checks the invoking task selects under the quality policy apply. If it needs a separate one, list it here.

### Limits

A risk whose likelihood rests on no evidence is not scored and is recorded as an open question, since an invented score is harder to retract than a stated gap. No separate risk register exists, so the report lives in the response or in the active Plan's Risks and Mitigations.
