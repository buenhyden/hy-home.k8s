---
title: "Handoff Prompt Contract"
version: "1.0.6"
type: "governance/prompt"
status: "active"
owner: "platform"
updated: "2026-12-23"
---

# Handoff Prompt Contract

## 내용 계약

### 본문과 규칙

#### Overview

Identifier `handoff`. Assemble the request for a work handoff to the owning
Task, so the next owner always receives the same fields.

#### Authority Boundary

The [quality policy](../../docs/00.workspace/04.quality/0001-quality.md#handoff-evidence-contract)
owns the handoff fields; this contract redefines none. A handoff records
authority and never grants it, and a recorded boundary is no standing
authorization.

#### Inputs

| Input | Command | Why it is needed |
| --- | --- | --- |
| Branch | `git rev-parse --abbrev-ref HEAD` | Part of the snapshot the evidence describes |
| Head commit | `git rev-parse HEAD` | Part of the snapshot the evidence describes |
| Changed path set | `git status --porcelain` | Uncommitted scope of the handoff |
| Committed scope | `git log --oneline -20` | Recent logical units; bounded, because a checkout may carry no base branch |

The subject input is `Branch`. When it is empty the contract refuses.

#### Output

Every field of rules QUAL-R043 to QUAL-R050, in that order; read only those
rows of the policy. Fill each field or mark it `none` or `DEFER` with a reason.
Omit none.

Take from the committed scope only the commits this work made. Ask the operator
for facts these commands cannot show, such as the base commit, check results,
approvals and the [resume decision](../governance/context-and-memory.md#resume-decision)
checks. Never invent them or claim to have authenticated an approval.

#### Validation

Compare the handoff with that field list before it enters the owning Task. A
field that disappeared silently fails review.

#### Refusal Conditions

The builder already refuses an empty subject and an input that fails, times
out, exceeds its limit or is not UTF-8. Refuse these yourself:

- No acceptance ID or owning Task is supplied, so the handoff has no
  destination.
- The request asks for a lane result nobody observed.
- The request asks to include credentials, environment dumps or raw provider
  transcripts.

## 관계와 출처

### 관련 문서

- [Common Prompt Contracts](README.md)
- [Quality and Evidence Policy](../../docs/00.workspace/04.quality/0001-quality.md)
- [Work Lifecycle](../workflows/work-lifecycle.md)
