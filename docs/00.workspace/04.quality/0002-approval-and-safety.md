---
title: "Approval and Safety Policy"
version: "3.2.0"
type: "workspace/quality-standard"
status: "active"
owner: "platform"
updated: "2027-01-02"
artifact_id: "WS-QUA-0002"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-13"
---

# Approval and Safety Policy

## 문서 개요

### 책임과 적용 범위

This policy owns approval decisions. Native sandbox, tool, permission, and
approval controls may be stricter; static configuration never proves runtime
enforcement. Runbooks describe authorized procedures, not standing approval.

- [Agent Execution](../../../.agents/governance/agent-execution.md)
- [Git Policy](../03.process/0004-git.md)
- [Quality Policy](0001-quality.md)

## 내용 계약

### 본문과 규칙

#### 품질 속성과 위험 등급

<a id="purpose-and-scope"></a>

Agents prepare desired-state changes and local evidence within the user's
scope. Protected actions require explicit human or operator authority.

<a id="applies-to"></a>

Kubernetes, Argo CD, Vault, cloud, remote Git, and CI operations affect state
outside the reviewable repository. Keep those actions separate from writing
and validating their configuration.

This workspace policy owns what a protected action is, what an approval binds
and how the operator verifies it, for people and agents alike (W, SDLC-R036).
How an agent compares its call with a bound approval, delegates and is
confined by tool permissions (SAFE-R011, SAFE-R012 and SAFE-R017 to
SAFE-R019) is owned once by the
[agent safety execution policy](../../../.agents/governance/approval-and-safety.md).

- [Operations Index](../../05.operations/README.md)

#### 단계별 검증 매트릭스

<a id="requirements"></a>

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| SAFE-R001 | Always | Repository docs, manifests, tests, and scripts | Semantic review | none |
| SAFE-R002 | Always | Bootstrap and recovery assets | Semantic review | none |
| SAFE-R003 | Always | CI configuration | `github-actions-security` | none |
| SAFE-R004 | Always | Git history and worktrees | Semantic review | none |
| SAFE-R005 | Always | Live cluster, Argo CD, Vault, and cloud | Semantic review | none |
| SAFE-R006 | Always | Secrets and private runtime data | `secret-handling` | none |
| SAFE-R007 | Always | Scoped local authoring includes development and operating documents, redacted examples, synthetic inputs and non-secret management metadata. A dangerous command cited in that content is data, not a tool invocation or authorization. Document its execution boundary; never inspect a real secret to produce an example. A runnable raw secret-output command does not become safe because a nearby sentence says `redacted` or `metadata-only`. An explicitly inert prohibited example is different from a suggested operating step. | Semantic review | none |
| SAFE-R008 | Before a protected operation | There is no repository mechanism that authenticates an approving actor. The request owner/operator verifies approval through the original trusted interaction or native approval interface. Before a protected operation: | Semantic review | none |
| SAFE-R009 | Before a protected operation | Bind the approving actor and responsible executor, exact operation, subject or target, current request revision, reviewed revision/snapshot, and applicable validity conditions. | Semantic review | none |
| SAFE-R010 | Before a protected operation | Verify the original approval and current revocation state through that trusted interaction. Record its non-secret reference and the operator's verification result in the owning Task or incident; do not copy credentials or transcripts. A writer may record supplied facts but cannot invent an actor, approval, authentication result or revocation check. | Semantic review | none |
| SAFE-R013 | Always | `kubectl apply/patch/delete`, Helm installation or upgrade, forced Argo CD reconciliation, and external secret writes are not default agent actions; each runs only as an operator-approved action under SAFE-R005 and SAFE-R008. | Semantic review | none |
| SAFE-R014 | Always | Never read or record tokens, authentication files, private keys, plaintext Kubernetes secrets, shell history, raw transcripts, or environment dumps. The one exception is the session capture route of CTX-R022 in the context and memory policy, which reads this workspace's own transcripts to record pointers, structure and only the redacted, bounded and expiring selected content that rule defines, and never an unredacted copy. Secret-bearing scratch needs human-directed handling; do not destroy local evidence under a generic cleanup request. | `secret-handling` | none |
| SAFE-R015 | When reviewing an ExternalSecret | ExternalSecret reviews use only secret references, mount, and property names, never their values. Follow existing isolation and AppProject controls. | `vault-eso-contracts` | none |
| SAFE-R016 | Always | GitHub Actions is repository QA/CI, not live deployment CD. | Semantic review | none |
| SAFE-R020 | When authority is missing | Missing authority stops the protected operation at its local draft, not independent approved authoring. | Semantic review | none |
| SAFE-R021 | Always | Safety denial is an authorization boundary. Cost, time and output limits, and the rule that a technical resource limit is no secret/live approval, business deadline, session timebox or validation reserve, belong to [quality](0001-quality.md#validation-runner-envelope). Preserve failures and obtain necessary native permission for actual resources without bypassing a guard or misreporting an unexecuted check. | Semantic review | none |

| Rule ID | Level | Status |
| --- | --- | --- |
| SAFE-R001 to SAFE-R010 | required | active |
| SAFE-R013 to SAFE-R016 | required | active |
| SAFE-R020 to SAFE-R021 | required | active |

| Rule ID | Default | Approval boundary |
| ---------------------------------------------- | ----------------------------------------------- | ---------------------------------------------------------------------------------------- |
| SAFE-R001 | Scoped edits and deterministic local validation | Scope expansion or weakened security/gate failure semantics |
| SAFE-R002 | Edit and review only | Running against a cluster or external service |
| SAFE-R003 | Scoped static edits | Permission expansion, protected triggers, publishing, paid execution, or remote dispatch |
| SAFE-R004 | Auto-Allow: inspect, scoped commits, non-force feature branch push, PR create/review, Guarded Autonomous Merge (`scripts/guarded-merge.sh` 4/4 PASS), and `.workspace-tmp/` cleanup | Require Approval (`Hold`): untracked/irrecoverable or bulk (`>10`) non-temp deletes, guardrail self-modification, remote tag/branch deletion, destructive history rewrite, or unmerged worktree removal; Hard Deny: `rm -rf` destructive wipes, force-push, protected-branch `git reset --hard` |
| SAFE-R005 | No mutation | Explicit operator action with target, command class, rollback, and evidence |
| SAFE-R006 | Do not read or record values | Stop and use the approved secret/incident process; never expose values |

**Authoring and execution**

`SAFE-R007`

Repairing this policy and its consumers under an explicit scoped request is
ordinary authoring, including removal of a contradictory local rule. Keep the
latest authorized intent and revise the affected contract together. This
does not let a role expand its own permissions or bypass a provider deny,
sandbox, trust requirement or tool approval. An actual native restriction
requires its supported operator path; changing the command or wrapper to evade
it is forbidden.

Read-only reviewers report findings. Route a repair to an approved writer with
the relevant Task and paths; review does not grant writes or authorization.
Reuse valid approval for the same scope, subject and reviewed revision rather
than asking the human to repeat a completed routine review.

**Same-request handoff**

A same-request or same-Task move to another branch or linked worktree follows
[Git policy same-request handoff](../03.process/0004-git.md#same-request-handoff-and-dependency-cooldown)
and grants no new push, merge, discard or protected-action authority. The
general ban on force push and history rewrite stays under `GIT-R005` in the
[Git policy](../03.process/0004-git.md).

<a id="operator-approval-route"></a>

**Operator approval route**

`SAFE-R008`

A protected operation follows this route; any other action stays local work within its scope.

<!-- DIAGRAM:START id="protected-action-approval-flow" type="process"
mermaid:
flowchart LR
  ACTION["Requested action"]
  KIND{"Protected<br/>operation?"}
  BIND["Bind the request<br/>Actor, operation,<br/>target, revision"]
  LOCAL["Local work<br/>Within the scope"]
  VERIFY{"Approval valid,<br/>not revoked?"}
  RECORD["Record in Task<br/>Rollback, evidence"]
  STOP["Stop at the draft<br/>Other work goes on"]
  RUN["Run it<br/>Approval rechecked"]
  ACTION ==> KIND
  KIND ==>|"Yes"| BIND
  KIND ==>|"No"| LOCAL
  BIND ==> VERIFY
  VERIFY ==>|"Yes"| RECORD
  VERIFY ==>|"No or unknown"| STOP
  RECORD ==> RUN
-->

![An action that is not protected stays scoped local work; a protected one binds actor, operation, target and revision, has its original approval verified, records rollback and evidence, and runs after the approval is rechecked, otherwise it stops at the local draft](../02.architecture/03.diagrams/protected-action-approval-flow.svg)

<!-- DIAGRAM:END -->

Before a protected operation, the owning Task or incident also records rollback
or backup and required evidence.

Document validators check structure, relationships and recovery objects only.
A Git object, lifecycle status, checkbox, historical quote, successful QA or
reviewer verdict is no approval. Historical approval is evidence of a past
decision, never a reusable standing grant. The operator route does not
delegate live/secret operations to a subagent.

<a id="execution-controls"></a>

**Execution controls**

- `SAFE-R013`
- `SAFE-R014`
- `SAFE-R015`
- `SAFE-R016`
- `SAFE-R020`
- `SAFE-R021`

#### 실패 처리 및 예외 기준

This policy states no exception condition of its own; the operator approval route is stated under [Requirements](#requirements).

**Approval and Review**

Approval and review conditions are stated under [Requirements](#requirements).
Agent-layer shell-write observation limits and `read-only-evidence` permission
boundaries (`SAFE-R017` and `SAFE-R018`) are owned once by the
[agent safety execution policy](../../../.agents/governance/approval-and-safety.md).
External checks that were not executed are reported as such rather than counted as passed.

## 적용과 확인

### 적용 방법

Run the affected safety, secret-handling, permission, and policy checks when a
protected surface changes. Report unexecuted external checks using the
[quality result vocabulary](0001-quality.md#result-vocabulary). Never bypass a
failing required check or provider restriction.

### 확인 기준

This policy changes under the work lifecycle and the document lifecycle policy.
