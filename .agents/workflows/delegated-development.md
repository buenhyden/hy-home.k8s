---
title: "Delegated Development"
version: "2.2.2"
type: "governance/skill"
status: "active"
owner: "platform"
updated: "2026-12-22"
---

# Delegated Development

## 문서 개요

### 목적과 독자

작업자는 아래에 적힌 조건과 범위에서 위임 개발 절차를 사용한다.

### 책임과 적용 범위

이 절차의 적용 조건과 권한은 [사용 시점](#when-to-use)과 [권한 경계](#authority-boundary)에 따른다.

## 내용 계약

### 입력과 전제

단계를 수행하기 전에 현재 요청과 명시된 입력을 읽는다.

### 본문과 규칙

#### Trigger

##### When to Use

Delegate bounded work through a supported runtime mechanism while preserving
responsibility, least privilege, and independent evidence.

Related documents: [Roles](../roles/README.md),
[Model Selection](../governance/model-selection.md),
[Work Lifecycle](work-lifecycle.md) and
[Approval and Safety](../../docs/00.workspace/04.quality/0002-approval-and-safety.md).

###### Inputs

Neutral role and skill content lives in common governance; the Claude, Codex
and Antigravity (`.agents/agents/*.md`) projections add native metadata only. Tracked files do not prove that a runtime
discovers, loads, or enforces them. Delegation requires explicit user or
applicable instruction authorization and an available runtime mechanism.

##### When Not to Use

This procedure names no repository work it must not be used for; if such a case is found, state it here.

##### Authority Boundary

The [agent registry](../roles/registry.json) owns exact role IDs,
permission classes, handoff edges, capability-tier references, skill references,
and projection paths. This procedure explains their use without duplicating the
roster or tool inventory.

#### Procedure

##### Steps

1. Resolve the role, permission class, skills, and native projection from the
   registry. Read that projection and its imported responsibility owners.
2. Give the worker one concrete task, allowed paths, acceptance IDs,
   dependencies, validation expectations, and next owner. State that other
   workers' changes must be preserved.
   Carry the current request reference and revision, applicable authority and
   execution conditions from the Task. Authoring or review of draft inputs
   follows writing scope. Dependent implementation or operation needs current
   execution authority. Recheck the binding on resume and stop the dependent
   action if approval is stale or revoked.
   Before handing a worker a mutation, resuming a worker after a correction
   or compaction, or making a state change for it, re-confirm the current
   request from its source and run the explicit preflight
   `scripts/validate-execution-brief.py` with the worker's brief. A refusal
   stops only the refused action. A read-only investigation or review handoff
   and a clear low-risk task proceed on the short brief in the handoff itself,
   with no per-file re-approval. The preflight checks correspondence and
   scope only. It grants no authority, and a provider path that does not call
   it is an enforcement gap, not a check.
3. Treat write scope as the intersection of authorization, registry permission,
   responsibility boundary, and task ownership. Read-only roles remain
   read-only; an orchestration role delegates mutation rather than acquiring it.
4. Do not inline a replacement role definition, expand tools, or silently route
   to an undeclared handoff. Escalate an unresolved responsibility or authority
   conflict to the supervising workflow or human.
5. Run independent tasks concurrently only when their ownership is disjoint;
   serialize dependent implementation and reconcile shared boundaries.
   `scripts/work_parallel.py` enforces this for command workers: it locks each
   unit's owned paths and named shared resources with fencing generations,
   runs each attempt in its own clone, refuses a result outside the owned
   paths or from an expired attempt, and reruns the integration check on the
   combined candidate. For command workers a clone separates files only: they
   still run with the caller's own permissions, outside any sandbox. A
   worker's own PASS never replaces the integration check. The run's
   `report.json` keeps each unit's state and times as the run's local fact
   source, which `scripts/work_observe.py report --key` joins with the
   forecast and analysis records of the same Task.
   Model work is delegated only to the current session's native subagents:
   Claude's Agent tool, Codex's native subagents or Antigravity's
   `invoke_subagent` tool ([provider note](../providers/antigravity/provider.md)),
   named as the session's own tool list exposes them. The parent splits the work into units with an
   owner, dependencies, a disjoint write set, expected outputs and checks;
   gives each child only the owning sources, its write set, its result shape
   and its checks; starts independent units together; and collects each
   child's provider-issued ID, its start and end, its result and the changed
   paths before it integrates and runs the checks itself. The dispatcher
   never launches `claude -p`, `codex exec` or a model API to stand in for a
   native child, and never invents a child ID; a command unit that runs such a
   program is an ordinary command worker with the caller's permissions, not
   a native child. Do not use one to do a child's work, because it inherits
   none of the parent's task, question budget, permission ceiling or
   generation; a command unit runs a non-model command such as a test or a
   build. A subscription session has no
   per-call dollar control; time, concurrency, retries and cancellation bound
   the work, and unreported usage is recorded as unmeasured. A surface without
   native delegation runs its units in sequence.
   A child inherits the parent's task and request revision, its question
   budget (linked with `question reserve --parent`), its permission ceiling and the workspace generation; only the
   parent asks the user, and a child's prompt grants no permission the parent
   lacks. A command run binds to the workspace identity: it starts only while
   the store is `active`, and a unit's result is settled or integrated only
   while the state and generation are still the ones it started under, so a
   fenced store or a rotated generation ends the unit refused, never
   completed; no verification token is passed to a child. An Antigravity
   child starts in a fresh context, so the parent states the task, request
   revision, workspace generation, question budget, owned paths and
   completion check explicitly and records the parent and child relation
   only from what the native tool returned. Children of one worktree keep
   disjoint write sets; a separate worktree is used when the work needs its
   own branch, not by default, and a worktree is never a sandbox.
6. Require returning workers to report the
   [quality handoff fields](../../docs/00.workspace/04.quality/0001-quality.md#handoff-evidence-contract).
   Review actual changes and commands; a worker's assertion alone is not
   verification. Reconcile the worker snapshot, file hashes and outstanding
   writes using the [resume decision](../governance/context-and-memory.md#resume-decision).
   A partial result or conflicting writer stops dependent work; preserve its
   verified subset, command limits, approval state and next owner in the Task.
7. Keep durable results in the owning Task and bounded temporary coordination
   in approved ignored scratch. Progress authority follows [context and memory](../governance/context-and-memory.md#objective).

Subagents never perform live mutation or secret-value operations. A higher
capability tier does not grant broader permission. Provider-native runtime
evidence remains distinct from repository-static projection parity.

##### Failure Handling

Failure handling is stated in steps 4 and 6 of Steps.

#### Outputs

##### Artifacts

This procedure defines no output format of its own beyond the results its Steps describe; if it needs one, define it here.

##### Handoff

Completion and handoff are stated in steps 6 and 7 of Steps.

#### Verification

##### Checks

Run registry, projection/config, and semantic/permission checks when a role,
import, permission, handoff, skill, or provider projection changes. Confirm the
actual provider mechanism separately before claiming native delegation.

##### Limits

The static checks do not confirm native delegation, because the actual provider mechanism must be confirmed separately. Tracked files do not prove that a runtime discovers, loads or enforces them, provider-native runtime evidence remains distinct from repository-static projection parity, and a higher capability tier does not grant broader permission.

A command worker is not contained against itself: a process that calls
`setsid` leaves the process group that cancellation kills and can write
outside its clone, and disk use is checked only at collection, with no hard
cap. Establish an OS boundary before an untrusted command worker is
dispatched or a hard disk cap is required.

## 적용과 확인

### 적용 방법

각 단계와 실패 처리 규칙을 명시된 조건에 따라 적용한다.

### 확인 기준

지정된 검사를 실행하고 실제 근거 수준을 보고한다.

## 관계와 출처

### 관련 문서

본문의 관련 문서가 정책과 책임 소유자를 연결한다.

### 외부 근거

인용된 저장소 소유 문서가 이 절차를 정한다. 외부 자료는 참고 근거다.
