---
title: "Common Knowledge and Prompt Surfaces"
version: "2.0.2"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-15"
artifact_id: "WS-ADR-0004"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0004: Common Knowledge and Prompt Surfaces

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This decision supersedes a former decision. It replaces that decision's
unadopted-directory clause and carries forward its authority-location,
skill-routing, gateway, preservation and validation clauses unchanged,
restating them here so this decision stands alone rather than by reference.
Acceptance records the durable choice; it does not establish native discovery,
permission enforcement, model resolution or hook delivery, which remain
separately observable evidence.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 현재 맥락과 결정 동인

##### Problem and Drivers

That former decision decided that optional memory, rules, prompts, evaluations and scripts
folders are not created. That clause was written when no material in the
repository needed those owners, so a blanket prohibition cost nothing and
prevented speculative structure.

Two owners are now needed. Repeatable authoring requests reach an agent as
prose retyped per session, so their inputs and refusal conditions have no
contract and cannot be validated. Cross-cutting orientation material -- which
directory owns what, which document answers which question -- is either absent
or duplicated inside policy documents that own a different subject. The
prohibition now blocks work rather than preventing drift, and a decision that
forbids a directory the repository requires is the kind of stale clause the
document contract exists to catch.

##### Decision Scope

The retired memory structure is a separate matter. It was retired because a
generated progress ledger competed with the owning Spec Task for the same
authority. Nothing in this decision reopens it, and a competing progress ledger
of execution state stays barred. The guards are
`scripts/validation/repository/quality.py`, which refuses a tracked
`progress.md`, and `tests/test_common_agents_document_routes.py`. The work
residue ledger of [WS-ADR-0014](./0014-work-residue-ledger-amendment.md) is not
such a ledger. The Git-ignored runtime store `.workspace-memory/` (managed by `scripts/workspace_memory.py`), added later, lives outside `.agents/`,
holds decision context only and is not that retired structure. The retired
structure is not a ban on workspace SQLite stores: the shared memory, session
and analysis stores under `.workspace-memory/` are owned by
[context and memory](../../../../.agents/governance/context-and-memory.md)
(CTX-R009 and CTX-R022), outside `.agents/`, and hold pointers and decision
context, never a progress ledger of execution state.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

- Absorb the material into existing documents: fewer paths and no new profile,
  but the prompt input and output contracts are left without an owner, and
  orientation material continues to accumulate inside policy documents that own
  a different subject. Rejected.
- Adopt every optional directory the former decision refused: internally consistent and
  removes the need for a future successor, but it duplicates owners
  that already exist (`.agents/governance/`, `.agents/evaluations/` and
  `scripts/`) and creates directories with no consumer. Rejected.
- Amend the former decision in place: the smallest diff, but an accepted decision's body
  is historical evidence of what was decided and when. Rejected in favour of
  the successor pattern that decision itself used on its own predecessor.

##### Trade-offs

The costs and the reason each option was excluded are stated with that option under Considered Options.

#### 선택된 결정과 이유

##### Chosen Option

1. `.agents/governance/` owns common policies and normative SDLC;
   `.agents/roles/` owns stable role metadata and neutral responsibilities.
2. `.agents/skills/<id>/SKILL.md` owns existing callable procedures. Codex uses
   its project skill discovery path; Claude uses per-skill relative links in
   `.claude/skills/`; Antigravity, the third supported provider, uses the same
   common `.agents/skills/` path as its shared owner, and its native surface is
   added by its implementing change. A standalone command-line run is not a native child
   execution of any provider. The packages require explicit invocation, and their
   procedures preserve all role, user approval and secret boundaries.
3. `.agents/workflows/` owns the two ordinary lifecycle/delegation procedures.
   Provider-only support notes live beside their native adapters. Two optional
   directories are adopted. `.agents/knowledge/` owns hand-maintained pointer
   material that names owners and answers navigation questions, bound by a
   non-duplication rule so it states no policy of its own. `.agents/prompts/`
   owns input and output contracts for repeatable authoring requests, each
   naming its inputs, its outputs and the conditions under which it refuses.
   Memory, rule and script directories stay unadopted, each for its own reason:
   the memory structure is retired and stays retired; a rule directory would
   duplicate policy `.agents/governance/` already owns; and `scripts/` already
   owns executable tooling at the repository root. `.agents/evaluations/` is the
   adopted evaluation evidence owner
   ([WS-ADR-0005](./0005-agent-contract-and-resource-ownership.md) clause 5), and
   `scripts/validation/registry.json` owns gate selection.
4. The old documentation governance root is removed after file-by-file review
   and consumer migration. No redirect, fallback or duplicate authority stays.
   Source hashes and past execution results are not rewritten.
5. Root AGENTS explicitly requires reading selected common files. Root CLAUDE
   may import shared and Claude instructions, never the Codex entrypoint.
   Native model/tool mappings stay unchanged and static parity does not prove
   runtime permissions, discovery, invocation or hook delivery.
6. The existing QA registry, bounded runner, Stage 99 profiles and narrow
   provider write hook validate the new hidden paths. Old-root reintroduction,
   broken links, invalid metadata and widened permissions fail closed.

##### Authority and Effect

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under Chosen Option.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| N/A — a former decision on unadopted directories; Git history keeps it | Revises the unadopted-directory clause to adopt a knowledge and a prompt surface; preserves the authority-location, skill-routing, gateway, preservation and validation clauses | N/A — no current Spec package |

#### 긍정적·부정적 영향 및 후속 조치

##### Impacts

**Explicit Non-goals**

This decision grants no Git or runtime action authority; the owning Task records
the current user-authorized scope. Deployment, cluster or OpenBao operation
(PROD-ADR-0012),
credentials, paid model calls, global configuration, trust grants, new hooks
and model upgrades remain outside the decision.

The adopted knowledge surface is not the retired generated index. That index
was produced from the tree and competed with the documents it described. This
surface is hand-maintained pointer material whose non-duplication rule is
enforced by a validator, so it cannot become a second policy store. No renderer
and no generation step is added for either adopted directory.

The prompt surface gives repeatable requests a contract that can be validated
and refused against, instead of prose that varies per session. The knowledge
surface gives orientation material one owner instead of scattering it through
policy documents that own other subjects.

Keeping the memory, rule and script directories unadopted preserves one owner
per concern. Two of the directories that decision refused are adopted here; the
others keep that decision's answer and its reasoning, and evaluation evidence
has its owner in `.agents/evaluations/`.

##### Follow-up

Both directories add validation obligations before they add value: each needs a
Stage 99 profile, a template, coverage in the affected-surface contract, and at
least one named consumer. A directory with no consumer is drift with a nicer
path, so the adopting work is not complete when the directory exists.

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

Requirements: REQ-0003-FR-0001, REQ-0003-FR-0002 and REQ-0003-FR-0003 in
[REQ-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md).
This decision supersedes a former decision, whose body left the tree; Git history
holds it and there is no current Spec package.

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
