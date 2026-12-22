---
title: "Handoff Prompt Contract"
version: "1.0.5"
type: "governance/prompt"
status: "active"
owner: "platform"
updated: "2026-12-22"
---

# Handoff Prompt Contract

## 내용 계약

### 본문과 규칙

#### Overview

Identifier `handoff`. Assemble the request that produces a work handoff for the
owning Task, so the next owner receives the same fields every time rather than
whatever the session happened to remember.

#### Authority Boundary

The handoff fields belong to the
[quality policy](../../docs/00.workspace/04.quality/0001-quality.md#handoff-evidence-contract); this
contract reuses them and redefines none. A handoff records authority; it never
grants it, and a recorded boundary is not a standing authorization.

#### Inputs

| Input | Command | Why it is needed |
| --- | --- | --- |
| Branch | `git rev-parse --abbrev-ref HEAD` | Part of the snapshot the evidence describes |
| Head commit | `git rev-parse HEAD` | Part of the snapshot the evidence describes |
| Changed path set | `git status --porcelain` | The scope the handoff covers |
| Committed scope | `git log --oneline -20` | The most recent logical units, bounded rather than diffed against a base |

The subject input is `Branch`. When it is empty the contract refuses, because
a handoff without a snapshot describes no state.

#### Output

The handoff fields the quality policy lists, in its order, each either filled or
explicitly marked `none` or `DEFER` with a reason. No field is omitted.

The operator supplies facts not available to these read-only commands, such as
the resume checks the [resume decision](../governance/context-and-memory.md#resume-decision)
lists; the assembler must not invent them or authenticate approval. Failed, timed-out, over-limit or invalid-encoding
input produces no draft; no partial stdout or raw stderr is retained.

The committed scope is bounded rather than diffed against a base branch. A base
ref is a property of the checkout, not of the contract: a clone that carries
only the working branch has no `main`, and a contract that assumes one fails
there instead of producing a handoff.

#### Validation

A produced handoff is reviewed against the quality policy's field list before it
is written into the owning Task. A field that silently disappeared fails review.

#### Refusal Conditions

The builder's enforcement scope is stated in the [prompts README](README.md#inputs-and-outputs);
the requesting agent enforces the remaining conditions below.

- No acceptance identifier or owning Task is supplied, so the handoff would have
  no destination.
- The request asks for a lane result that was not observed, which would report
  an unobserved result as evidence.
- The request asks to include credentials, environment dumps or raw provider
  transcripts.

## 관계와 출처

### 관련 문서

- [Common Prompt Contracts](README.md)
- [Quality and Evidence Policy](../../docs/00.workspace/04.quality/0001-quality.md)
- [Work Lifecycle](../workflows/work-lifecycle.md)
