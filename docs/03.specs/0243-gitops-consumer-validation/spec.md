---
title: "GitOps Consumer Validation"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-01"
artifact_id: "SPEC-0243"
---

# GitOps Consumer Validation Technical Specification (Spec)

## 문서 개요

### 목적과 독자

This Spec states the P13-T02 change contract. It verifies the current GitOps
consumers, checks and retired paths against their static contracts, and fixes
only verified gaps. The platform owner and reviewers use it to judge each
check and the one rule added.

### 책임과 적용 범위

This Spec owns the P13-T02 behavior and acceptance criteria. The
[Plan](plan.md) owns the work order and rollback, and the
[Task](01.tasks/tsk-0001-gitops-consumer-validation.md) owns the validation
table, execution and evidence.

## 내용 계약

### 입력과 전제

The operator entered `prompts/kubernetes/P13-T02.md` from package
`llm-wiki-task-prompts-v6_1-2026-12-01` (`version: 6.1.0`) on 2026-12-01 at
`main@fe9471c6`. The operator chose to add a deny rule for the reproduced
NetworkPolicy gap. The predecessor `P13-T01-kubernetes-source-boundary.json`
is realized as the SPEC-0242 Task. The other predecessor,
`P07-A03-exact-write-set.json`, has not been produced and is not read.

### 본문과 규칙

#### Overview

##### Goal

Each consumer surface gets a disposition with its check identity and current
evidence. The surfaces are: external Service and EndpointSlice joins,
NetworkPolicy, secret references, the validation registry, the required
checks, the document disposition and lifecycle reader, and the cutover state.
The one reproduced gap is that a NetworkPolicy could open egress to the
retired PG ports. It is closed in the existing conftest rule set.

###### Owning Requirements

[REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md)
owns the external interface.
[AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md)
and ADR-0049 stay the architecture owners.

##### Consumers

The `policy-gates` check and the package's later P13-T03 prompt.

#### Scope

##### In Scope

- The validation table for every consumer surface named above.
- One deny rule and its tests in `policy/conftest`.

##### Out of Scope

These are out of scope:

- any manifest or cluster change;
- restoring the `independent-review` required check;
- changing `cutover_ready`;
- external approval or automatic archive enforcement.

#### Behavior Contract

##### Inputs and Outputs

`policy-gates` refuses any NetworkPolicy whose egress allows port 15432 or
15433. Every other rule is unchanged.

##### Failure Behavior

The gate prints `NetworkPolicy must not allow the retired PG HA port` with
the port and the resource name, and fails. Restoring the route needs an ADR
that supersedes ADR-0049 and removes this rule with it.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Current documents that mention the retired PG route are checked, and none presents it as current. The route is not restored as an endpoint or a NetworkPolicy port, and a NetworkPolicy that opens it is refused. |
| AC-0002 | The required checks are verified against the remote setting. The removed `independent-review` check is not restored. The separate semantic review keeps its own owner and evidence. |
| AC-0003 | Static PASS is recorded as Git desired-state acceptance only, never as reconciliation. `cutover_ready` stays `false`. |

##### Verification Strategy

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-REPRO | NetworkPolicy gap before and after | Scratch copy with a synthetic egress to 15432 | Local scratch | Once | Task Results |
| CHK-POLICY | Rule tests and the current tree | `policy/conftest`, `gitops`, `examples` | Repository static | Rule change | Task Results and staged QA |
| CHK-CHECKS | Required check identities | GitHub branch protection | GitHub read | Once | Task Results |
| CHK-DOCS | Profile, links and lifecycle | Staged index | Repository static | Every document change | Staged QA |

###### Normative and Evidence

ADR-0049 owns the retirement, and `policy/conftest` owns the rule.

###### Historical and Navigation

None apply.

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Reproduction and rule tests |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0002 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | GitHub read |
| [REQ-0004-FR-0003](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0003 | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) | Document review |

## 적용과 확인

### 적용 방법

Run `policy-gates`; a refused NetworkPolicy names the retired port.

### 확인 기준

The evidence is repository-static or a GitHub read. No live cluster is
observed.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| requires | [Current local GitOps platform requirements](../../01.requirements/0004-current-local-gitops-platform.md) |
| designs | [AD-0007](../../02.architecture/01.descriptions/0007-current-local-gitops-platform.md) |

### 외부 근거

The package's source cards RS-K8S-STATE and RS-K8S-DEPRECATION (read
2026-11-11, not re-read) give the desired-versus-observed rule and the API
currency basis.
