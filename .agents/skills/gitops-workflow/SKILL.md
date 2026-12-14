---
name: "gitops-workflow"
description: "Use when onboarding, updating, or diagnosing workloads through the repository-backed GitOps and ArgoCD path."
metadata:
  title: "GitOps Workflow"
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

# gitops-workflow

## Trigger

### When to Use

Define the approved GitOps path for workload onboarding, change review, and sync diagnosis in `hy-home.k8s`.

#### Inputs

This skill takes no input beyond the user's request and the files its Steps name; if a step comes to need another input, list it here.

### When Not to Use

- Choosing how the change rolls out; use `deployment-strategies`.
- Running the repository validation lanes; use `k8s-validate`.
- Reviewing the manifests for security anti-patterns; use `vulnerability-patterns`.

#### Constraints

- GitOps-first is mandatory.
- Direct `kubectl apply` or similar drift-causing mutation is not allowed,
  except in documented bootstrap or break-glass runbooks.
- A read-only role (such as `gitops-reviewer`) returns findings and routes any
  edit to the implementation owner.
- Repository structure and ArgoCD targeting must stay cluster-specific.
- Secret management must follow approved resources only.

## Procedure

### Steps

1. Define the target workload or GitOps object and confirm the repository path.
2. For an external endpoint change, use `external-service-contract-audit` to
   compare the current declarations and consumer before a scoped edit. Apply
   repository-backed changes only; live reconciliation remains operator-owned.
3. Run the validation path through `k8s-validate`.
4. Review release structure, sync targets, and rollout safety.
5. To diagnose a sync problem, read the Application, its source manifests and
   recorded sync status read-only, and report the cause and the repository change
   that would fix it; do not mutate live state.
6. Report PR and Argo CD reconciliation readiness. Creating a PR or triggering reconciliation requires separate explicit authorization.

### Failure Handling

- If repository ownership is unclear, escalate to the supervising owner.
- If security findings block progress, hand off to the security review owner.
- If validation fails, stop and route through `k8s-validate` remediation before continuing.

## Outputs

### Artifacts

- Clear next steps for onboarding, updating, or diagnosing a workload
- Validation prerequisites and review expectations
- A concise checklist for PR and reconciliation readiness

### Handoff

This skill completes and hands off through the work lifecycle's Completion steps and adds no field beyond what its Steps state; if it needs one, list it here.

## Verification

### Checks

This skill defines no verification step separate from its Steps; the checks the invoking task selects under the quality policy apply. If it needs a separate one, list it here.

### Limits

This skill produces repository-backed changes and read-only diagnosis only; live reconciliation remains operator-owned. Creating a PR or triggering reconciliation requires separate explicit authorization.
