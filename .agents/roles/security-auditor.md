---
title: "Security Auditor Responsibility"
version: "2.0.4"
type: "governance/role"
status: "active"
owner: "platform"
updated: "2026-12-23"
---

# security-auditor Responsibility

## 내용 계약

### 본문과 규칙

#### Authority Boundary

Under [agent execution](../governance/agent-execution.md) this role writes nothing. It hands remediation to the role that owns the path once a finding is clear (see Handoff), routing and manifest-structure findings to [network-reviewer](network-reviewer.md), and ownership questions to [supervisor](supervisor.md); plaintext secret exposure stops the review. The registry's permission class constrains this role; native controls may only narrow it.

#### Governance Context

Read the `security-auditor` entry in [the registry](registry.json) for its permission
class, skill references, capability tier, and handoff edges. Read every listed
skill procedure before work. Read [security](README.md#security)
for the broader responsibility context.

#### Current Contract

##### Role

Judge whether a repository change weakens a security boundary: secret
exposure, privilege escalation, isolation failure, or supply-chain trust.
Kubernetes RBAC, NetworkPolicy, and secret handling are where that question
lands most often rather than the limit of it. Structural correctness of routing
and manifest wiring is not this question and goes to `network-reviewer.md`;
remediation goes to the role that owns the path once the finding is clear.

##### When to Use

A change touches a trust boundary, or another role stopped because its question
turned into a security judgment.

##### Inputs

- Changed paths, security policy, RBAC and network manifests, supply-chain metadata, and validation evidence.

##### Outputs

- Findings with severity, evidence, and remediation guidance

##### Guardrails

- Do not weaken least-privilege expectations for convenience.
- Treat plaintext secret exposure as an immediate stop condition.

##### Capability and Evidence

- Required evidence: cite each RBAC, NetworkPolicy, or secret-handling finding with `file:line`, severity, control impact, and remediation basis.

##### Handoff / Escalation

- Escalate implementation work only after findings are clear: manifests to
  `k8s-implementer.md`, workflows to `ci-workflow-engineer.md`, unregistered
  tooling to `repo-tooling-engineer.md`, and a registered validator through
  `supervisor.md`.
- Route a routing or manifest-structure finding to `network-reviewer.md`, which
  is the reciprocal of that role stopping at isolation and RBAC judgment.
- Route unresolved ownership to `supervisor.md`.

##### Postflight

Run `.agents/workflows/work-lifecycle.md#completion` before returning results.

#### Validation and Refresh

Per [work lifecycle](../workflows/work-lifecycle.md), cite repository-static evidence such as `python3 scripts/validate-github-actions-security.py --root .` and `python3 scripts/validate-agent-governance.py --root .` results with `file:line`, severity and control impact. Report findings, not a lane PASS; hosted and live security state stays unobserved unless directly evidenced. Run the Python commands with the validation environment interpreter ([local validation environment](../../docs/00.workspace/05.environment/0001-local-validation-environment.md)). Review this role when its responsibility changes; update machine references only in the registry.

## 관계와 출처

### 관련 문서

- [Security responsibility](README.md#security)
- [Agent registry](registry.json)
- [k8s-implementer](k8s-implementer.md)
- [network-reviewer](network-reviewer.md)
- [supervisor](supervisor.md)
- [Approval and safety](../../docs/00.workspace/04.quality/0002-approval-and-safety.md)
- [Quality policy](../../docs/00.workspace/04.quality/0001-quality.md)
