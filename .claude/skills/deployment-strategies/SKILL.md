---
name: "deployment-strategies"
description: "Use when comparing or designing Kubernetes and ArgoCD deployment strategies, including Blue-Green, Canary, Rolling update, rollback, zero-downtime deployment, progressive delivery, and probes. Monitoring tool setup and actual CI pipeline configuration are outside this skill's scope."
metadata:
  title: "Deployment Strategies"
  version: "1.1.2"
  type: "governance/skill"
  status: "active"
  owner: "platform"
  updated: "2026-12-22"
disable-model-invocation: true
---

Read `docs/00.workspace/04.quality/0002-approval-and-safety.md` and the selected role before
using this procedure. Skill invocation grants no authority
([EXEC-R005](../../governance/agent-execution.md#requirements)).

# Deployment Strategies — Choosing and Verifying a Rollout

## Trigger

### When to Use

Select a rollout strategy for a Kubernetes workload reconciled by Argo CD, then
design the verification and reversal that make the choice safe to review.

#### Inputs

`references/strategies.md` holds the catalog and `references/verification.md`
holds probe and abort detail. Both are read when a decision needs
them rather than carried through every use of this skill, because a rollout
question is usually about one strategy and not about all six.

### When Not to Use

- Validating the manifests a strategy produces; use `k8s-validate`.
- Reviewing those manifests for security anti-patterns; use `vulnerability-patterns`.
- Onboarding or diagnosing the workload itself; use `gitops-workflow`.

## Procedure

### Steps

#### Workflow Steps

1. State what the change is risking: whether it can be served side by side with
   the current version, whether it is reversible by reverting desired state
   alone, and what a failure would cost. The answer decides the strategy, not
   the strategy's popularity.
2. Read `references/strategies.md` and choose one. The comparison table
   separates them by downtime, risk, cost, and rollback speed, which map onto
   the properties step 1 established. In the `apps` namespace the choice is
   already made: a `Rollout` with a canary step that references an
   AnalysisTemplate (app GitOps onboarding policy, reached through
   `docs/05.operations/02.policies/README.md`). The other strategies apply only
   to platform components. Exact weights need the Istio `trafficRouting` that
   `gitops/workloads/adminer/rollout.yaml` shows; without it they follow pod
   counts.
3. Read `references/verification.md` and design the verification half: which
   probes prove readiness, which conditions abort the rollout, and what reverses
   it. A strategy without a stated abort condition is a strategy that cannot
   fail visibly.
4. Express both halves as desired state in the repository. This procedure
   produces a reviewable change, never a cluster action.
5. Observe the branch and approval boundary below before proposing the change.

#### Branch and Promotion Model

This workspace has one integration branch and no environment promotion chain,
so the generic multi-branch models a deployment guide usually lists do not
describe it. `main` is the integration base, a change reaches it through a
prefixed branch and review, and Argo CD reconciles the merged desired state
under operator control. [Git policy](../../../docs/00.workspace/03.process/0004-git.md) owns the branch,
merge and finish rules, `.github/workflows/ci.yml` owns the executable branch
shape, and [approval and safety](../../../docs/00.workspace/04.quality/0002-approval-and-safety.md) owns
which actions need explicit authorization.

No promotion path shortens an approval. A passing check is evidence, never
permission, and an emergency still needs the same authorization boundary.

### Failure Handling

Report the failing step; the work lifecycle's bounded-attempt stop rule applies.

## Outputs

### Artifacts

Return the results the Steps describe.

### Handoff

Complete and hand off through the work lifecycle's Completion steps.

## Verification

### Checks

The checks the invoking task selects under the quality policy apply.

### Limits

This skill produces a reviewable repository change and never a cluster action. A passing check is evidence, never permission, so no promotion path shortens an approval and an emergency still needs the same authorization boundary.
