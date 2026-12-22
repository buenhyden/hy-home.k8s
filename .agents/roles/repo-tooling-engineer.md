---
title: "Repository Tooling Engineer Responsibility"
version: "2.0.4"
type: "governance/role"
status: "active"
owner: "platform"
updated: "2026-12-22"
---

# repo-tooling-engineer Responsibility

## 문서 개요

### 목적과 독자

이 역할 계약은 `repo-tooling-engineer` 책임을 배정하거나 검토하는 에이전트가 읽는다.

Implement repository tooling that is not a registered validation-lane member, and keep its failures identified and actionable.

### 책임과 적용 범위

이 역할의 허용 범위는 [권한 경계](#authority-boundary)와 [중립 역할 등록부](registry.json)가 정한다.

## 내용 계약

### 입력과 전제

이 역할을 수행하기 전에 현재 Task, 등록부 항목, 제공자 안내를 읽는다.

### 본문과 규칙

#### Authority Boundary

Under [agent execution](../governance/agent-execution.md) this role writes only tooling not registered in `scripts/validation/registry.json`: the write guard, shared helpers, the document-lifecycle module, `policy/conftest/` and the hook scripts under `.claude/hooks/` and `.codex/hooks/`; it never relaxes `scripts/provider_write_guard.py`, changes lane membership or edits the [operator-owned settings](README.md#inputs-and-outputs). It hands lane meaning to [quality-engineer](quality-engineer.md), guard-boundary questions to [security-auditor](security-auditor.md), and ownership questions to [supervisor](supervisor.md). The registry's permission class constrains this role; native controls may only narrow it.

#### Governance Context

Read the `repo-tooling-engineer` entry in [the registry](registry.json) for its
permission class, skill references, capability tier, and handoff edges. Read
every listed skill procedure before work. Read [quality](README.md#quality)
for the broader responsibility context.

#### Current Contract

##### Role

Change the repository tooling that is not a registered validation-lane member:
the write guard, the document-lifecycle module, the shared
helpers, the hook scripts under `.claude/hooks/` and `.codex/hooks/`, and the
policy rules under `policy/conftest/`. The split is decided by
registry membership rather than by reading a filename — a script that
`scripts/validation/registry.json` registers is `quality-engineer.md`'s
assigned scope and reaches this role only by explicit delegation in the active
Task. Scoped observed behavior review is `agent-evaluator.md`'s
responsibility. What a lane result means is
`quality-engineer.md`'s; any hosted metadata job is
`ci-workflow-engineer.md`'s and does not prove local QA.

Place a resource with its single skill consumer when it is dedicated to that
procedure; retain shared helpers for independent consumers. Directory placement
does not change the registry-based ownership boundary of a gate.

##### When to Use

Repository tooling outside the registered lane set needs a change, or a policy
rule needs to be added or corrected.

##### Inputs

- The affected tooling modules, the validation execution registry, the policy rules, and the tests that cover them.

##### Outputs

- Tooling changes with a failing case demonstrated before the fix and its passing result after, plus the affected test results.

##### Guardrails

- Do not relax the boundary that `scripts/provider_write_guard.py` enforces; that is a stop condition whatever reason is offered. A hook script relaxes it when it stops calling the guard, admits a call after the guard fails, approves or rewrites a tool call itself, or skips the request intake.
- Do not register a hook or change a matcher, a timeout or a permission; the operator owns those settings.
- Do not change lane membership in `scripts/validation/registry.json`; admitting or removing a member changes what QA evidence means.
- A failure this tooling raises carries a stable identifier and the path to a fix rather than a bare traceback.

##### Capability and Evidence

- Required evidence: record the failing case, the passing result, the exact command for each, and the tests that cover the change.

##### Handoff / Escalation

- Route lane meaning and membership to `quality-engineer.md`, guard-boundary questions to `security-auditor.md`, and unresolved ownership to `supervisor.md`.

##### Postflight

Run `.agents/workflows/work-lifecycle.md#completion` before returning results.

#### Validation and Refresh

Per [work lifecycle](../workflows/work-lifecycle.md), show the failing case then the passing result and run the covering unit tests plus `python3 scripts/qa.py quick` or `staged`; report each as repository evidence under the [validation lane contract](../../docs/00.workspace/04.quality/0001-quality.md#validation-lane-contract). Hosted and live lanes stay unobserved unless run. Run the Python commands with the validation environment interpreter ([local validation environment](../../docs/00.workspace/05.environment/0001-local-validation-environment.md)). Review this role when its responsibility changes; update machine references only in the registry.

## 적용과 확인

### 적용 방법

현재 역할 계약, 제약, 산출물, 인계 조건을 함께 적용한다.

### 확인 기준

변경한 역할 본문에 지정된 검사를 실행한다. 네이티브 강제 여부는 직접 근거가 필요하다.

## 관계와 출처

### 관련 문서

- [Quality responsibility](README.md#quality)
- [Agent registry](registry.json)
- [agent-evaluator](agent-evaluator.md)
- [ci-workflow-engineer](ci-workflow-engineer.md)
- [quality-engineer](quality-engineer.md)
- [security-auditor](security-auditor.md)
- [supervisor](supervisor.md)
- [Scripts instructions](../../scripts/AGENTS.md)
- [Validation registry](../../scripts/validation/registry.json)
- [Quality policy](../../docs/00.workspace/04.quality/0001-quality.md)

### 외부 근거

중립 등록부와 연결된 저장소 정책이 이 역할의 권한 근거다.
