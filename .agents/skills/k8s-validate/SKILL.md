---
name: "k8s-validate"
description: "Use when validating Kubernetes manifests, GitOps structure, and secret-handling checks in this cluster repository."
metadata:
  title: "K8s Validate"
  version: "1.1.1"
  type: "governance/skill"
  status: "active"
  owner: "platform"
  updated: "2026-12-02"
disable-model-invocation: true
---

Read `docs/00.workspace/04.quality/0002-approval-and-safety.md` and the selected role before
using this procedure. Skill invocation grants no authority
([EXEC-R005](../../governance/agent-execution.md#requirements)).

# k8s-validate

## Trigger

### When to Use

Define the validation sequence for manifest changes before GitOps review or merge preparation.

#### Inputs

This skill takes no input beyond the user's request and the files its Steps name; if a step comes to need another input, list it here.

### When Not to Use

- Reviewing manifests for security anti-patterns; use `vulnerability-patterns`.
- Auditing cluster security posture across dimensions; use `k8s-security-audit`.
- Onboarding or diagnosing a workload through the GitOps path; use `gitops-workflow`.

#### Constraints

- `.kube-linter.yaml` is the lint baseline. An exclusion there waives a lint
  rule, never a security finding; route the finding to `k8s-security-audit`.
- Secret-handling violations are blocking.
- API-schema coverage is limited to the built-in kinds and fixed offline source
  selected by the registered checker. An unavailable required tool or schema
  fails that check; do not promote a partial result or a fallback to PASS.
- Validation must remain repository-backed and cluster-specific.
- Do not downgrade blocking failures into informational output.

## Procedure

### Steps

Run the checks through `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick` or
`"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py staged`, selected and bounded as
[quality policy](../../../docs/00.workspace/04.quality/0001-quality.md#validation-runner-envelope)
defines; `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py --list` shows what each profile reaches.
Use the validation environment interpreter that
[the local validation environment guide](../../../docs/00.workspace/05.environment/0001-local-validation-environment.md)
prepares: the system `python3` lacks `pre_commit`, so `selected-nonstyle` fails
with `NONSTYLE-TOOL`.

1. Check manifest YAML syntax for the changed scope. Offline Kustomize render
   and Kubernetes API-schema validation belong to the registered platform
   assurance check and are a separate depth; a syntax pass is not render or
   schema evidence.
2. Check kube-linter. `staged` reaches it through `selected-nonstyle`; `quick`
   lists neither `selected-nonstyle` nor `selected-style`, so a `quick` result
   carries no kube-linter or style evidence (`qa.py --list` shows the lists).
3. Check GitOps structure checks. Delegate selectorless cross-file Service and
   EndpointSlice relationships to `external-service-contract-audit`; the central
   QA registry selects its dedicated checker.
4. Check secret-handling.
5. Report each selected target's actual depth, tool identity/version, fallback,
   lane, and result using the meanings quality policy owns. Name every check
   the selected profile did not reach, explicitly distinguish any unsupported
   custom-resource schema from a schema PASS, and report unobserved live state
   as DEFER.

### Failure Handling

- Stop on syntax errors or blocking secret violations.
- If a tool is unavailable, report the limitation explicitly.
- Route remediation to the implementation owner, or report the finding to the
  supervising owner when the selected role has no implementation handoff.

## Outputs

### Artifacts

- Validation summary across selected syntax, render, schema, lint, structure,
  and secret checks, with actual depth and limitations per target
- Blocking reasons, if any
- Next action guidance for review or remediation

### Handoff

This skill completes and hands off through the work lifecycle's Completion steps and adds no field beyond what its Steps state; if it needs one, list it here.

## Verification

### Checks

This skill defines no verification step separate from its Steps; the checks the invoking task selects under the quality policy apply. If it needs a separate one, list it here.

### Limits

A syntax pass is not render or schema evidence, and a `quick` result omits `selected-nonstyle` (kube-linter) and `selected-style`, which only `staged` reaches. API-schema coverage is limited to the built-in kinds and fixed offline source of the registered checker, an unsupported custom-resource schema is not a schema PASS, and unobserved live state is reported as DEFER.
