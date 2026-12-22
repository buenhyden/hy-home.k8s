---
name: "external-service-contract-audit"
description: "Use when auditing selectorless external Service/EndpointSlice mappings or repository consumers of external HTTP, database and OTLP endpoints."
metadata:
  title: "External Service Contract Audit"
  version: "1.2.1"
  type: "governance/skill"
  status: "active"
  owner: "platform"
  updated: "2026-12-22"
disable-model-invocation: true
---

Read `docs/00.workspace/04.quality/0002-approval-and-safety.md` and the selected role before
using this procedure. Skill invocation grants no authority
([EXEC-R005](../../governance/agent-execution.md#requirements)).

# external-service-contract-audit

## Trigger

### When to Use

Check the repository contract between an external service and its Kubernetes
consumers before changing a port, endpoint, protocol or secret reference.

#### Inputs

This skill takes no input beyond the user's request and the files its Steps name; if a step comes to need another input, list it here.

### When Not to Use

- General workload onboarding or Argo CD diagnosis: `gitops-workflow`.
- General manifest validation: `k8s-validate`.
- Live connectivity or authentication probes without separate operator scope.
- Starting the whole stack, reading a secret value in plain text, or pointing
  a consumer at a different production database or the Wiki: each changes
  live state or exposes a credential, which this static audit never does.

#### Constraints

Use tracked and nonignored new YAML in `gitops/platform/external-services/`.
The checker accepts bounded regular files, requires installed Python, Git and
PyYAML, and rejects unsafe paths, aliases and malformed contracts. It performs
no network request. It is not Kubernetes schema validation or an ESO/security
replacement. Named targetPort resolution is outside this repository's numeric
external-endpoint contract and fails explicitly.

## Procedure

### Steps

1. Identify the changed Service and every same-namespace EndpointSlice bearing
   its service-name label. Inspect its actual consumer and secret reference;
   read [protocol contracts](references/external-service-contracts.md) for the
   affected protocol. Do not read secret values.
2. From the repository root run
   `"$HOME/.venvs/hyhome-validation/bin/python" .agents/skills/external-service-contract-audit/scripts/validate-service-endpoints.py --root .`.
   The dedicated [checker](scripts/validate-service-endpoints.py) joins numeric
   backend ports across all slices. Identical repeated endpoints are valid;
   split named ports aggregate. Selector-managed Services are excluded.
3. Review consumer scheme, host, frontend port, authentication reference and
   retry/timeout owner. The static join cannot prove availability or credentials.
4. Run the affected central QA profile. Its registry selects this checker;
   invocation of this skill never adds a gate or changes an approval.

### Failure Handling

A missing required tool, malformed input, timeout or incomplete output is FAIL.
Stop and report the bounded error; do not echo raw YAML, stderr or credentials.
Route manifest repair to `k8s-implementer` and contract review to
`gitops-reviewer`. Live probes require the operator's separately scoped action.

## Outputs

### Artifacts

Report affected consumer/field, PASS or FAIL, command and static scope, required
remediation, and deferred live evidence with its next owner. Preserve separate
results for general Kubernetes validation and live connectivity.

### Handoff

This skill completes and hands off through the work lifecycle's Completion steps and adds no field beyond what its Steps state; if it needs one, list it here.

## Verification

### Checks

This skill defines no verification step separate from its Steps; the checks the invoking task selects under the quality policy apply. If it needs a separate one, list it here.

### Limits

The checker performs no network request, so its static join cannot prove availability or credentials. It is not Kubernetes schema validation or an ESO or security replacement, it fails explicitly on a named targetPort, and invoking the skill never adds a gate or changes an approval.
