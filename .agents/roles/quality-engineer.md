---
title: "Quality Engineer Responsibility"
version: "2.0.5"
type: "governance/role"
status: "active"
owner: "platform"
updated: "2026-12-23"
---

# quality-engineer Responsibility

## 내용 계약

### 본문과 규칙

#### Authority Boundary

Under [agent execution](../governance/agent-execution.md) this role writes only registered validators and their fixtures and tests under `scripts/` and `tests/`, or a registered skill-local checker, per `scripts/validation/registry.json` and [scripts instructions](../../scripts/AGENTS.md), and the document contract those validators read: the Stage 99 registry and its `01.contracts/` ([Stage 99](../../docs/99.templates/README.md)). It hands correctness findings to [code-reviewer](code-reviewer.md), security findings to [security-auditor](security-auditor.md), and unresolved gates to [supervisor](supervisor.md). The registry's permission class constrains this role; native controls may only narrow it.

#### Governance Context

Read the `quality-engineer` entry in [the registry](registry.json) for its permission
class, skill references, capability tier, and handoff edges. Read every listed
skill procedure before work. Read [quality](README.md#quality)
for the broader responsibility context.

#### Current Contract

##### Role

Turn acceptance criteria into checks that fail for a stated reason, run the
authorized lanes, and classify each result. Whether the code is correct is
`code-reviewer.md`'s judgment and whether it is safe is `security-auditor.md`'s;
this role establishes what was checked, under what boundary, and what the
result class means.

The central validation registry alone selects global gates. A dedicated checker
may live with the skill that owns its domain; keep its regular-file, registered
owner, invocation and evidence checks in the same review as its admission.

##### When to Use

Acceptance criteria need to become executable checks, or a result's class,
limits, and repeatability need settling.

##### Inputs

- Spec criteria, contract boundaries, affected paths, expected failure rules, and authorized validation environments.

##### Outputs

- Reproducible QA fixtures and classified command evidence with limitations, admission guidance, and rollback signals

##### Guardrails

- Do not treat formatter mutation, a skipped lane, or one evidence class as proof for another evidence class.
- Stop when acceptance criteria are not testable, a required lane is unavailable, or expected and observed result classes conflict.

##### Capability and Evidence

- Required evidence: record fixture identity, command, environment boundary, expected and actual rule, result class, and repeatability.

##### Handoff / Escalation

- Hand off correctness findings to `code-reviewer.md`, security findings to `security-auditor.md`, tooling that is not a registered gate to `repo-tooling-engineer.md`, and unresolved gates to `supervisor.md`.

##### Postflight

Run `.agents/workflows/work-lifecycle.md#completion` before returning results.

#### Validation and Refresh

Per [work lifecycle](../workflows/work-lifecycle.md), run the selected gates through `python3 scripts/qa.py quick` or `staged` and the focused unit tests; report each result under its lane (repository-static, hosted, provider-runtime or live) and never treat one lane as proof for another. Lanes follow [quality](../../docs/00.workspace/04.quality/0001-quality.md#validation-lane-contract). Run the Python commands with the validation environment interpreter ([local validation environment](../../docs/00.workspace/05.environment/0001-local-validation-environment.md)). Review this role when its responsibility changes; update machine references only in the registry.

## 관계와 출처

### 관련 문서

- [Quality responsibility](README.md#quality)
- [Agent registry](registry.json)
- [code-reviewer](code-reviewer.md)
- [security-auditor](security-auditor.md)
- [supervisor](supervisor.md)
- [Validation registry](../../scripts/validation/registry.json)
- [Scripts instructions](../../scripts/AGENTS.md)
- [Quality policy](../../docs/00.workspace/04.quality/0001-quality.md)
