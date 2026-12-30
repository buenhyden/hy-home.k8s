---
title: "Registry Common Form Model"
version: "2.0.5"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-30"
artifact_id: "WS-ADR-0013"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0013: Registry Common Form Model

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This accepted amendment adds optional keys to the generation-10 Stage 99
registry so it can carry one common document form per role. It amends the
current-state clarification of accepted
[WS-ADR-0003](./0003-common-document-contract-v9.md), which lists the generation-10
top-level keys. WS-ADR-0003 keeps its body; this decision amends it, as WS-ADR-0012
amended WS-ADR-0004. Every other WS-ADR-0003 clause stays.

The current user accepted this decision on 2026-11-12. The acceptance is recorded in the owning Task. It accepts no criterion by itself.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The current requirements require the approved registry itself to carry the COMMON-DOC-FORM-1 section contract (H2 and H3 with section
IDs, parents, order, conditions, required and prohibited content and empty
policy), a TemplateDefinition for every template, a document-role binding (one
Policy role for `governance/rule` and `operation/policy`), and shared-contract
approval fields with an `approved` stage. On 2026-11-12 the user ruled that
these requirements prevail over conflicting existing rules. The
generation-10 registry models required and optional H2 lists only, and the
non-delegable authority guard admits an exact profile key set.
[REQ-0003-FR-0012](../../../01.requirements/0003-workspace-agent-governance-platform.md)
makes the registry the single machine owner of document form;
[WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md) is the
governance view.

##### 결정 범위

The affected clauses and documents are named in 결정 내용 and Lifecycle Traceability below.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Optional keys in the registry, amending WS-ADR-0003 | One registry carries the same form for every document of a role; role, definitions and approval facts become machine-readable | Two heading models coexist until the last role moves | **Chosen** |
| Bump to generation 11 | Not recorded | The pre-edit guard and the history reader pin generation 10 | Earlier optional keys were added without a bump |
| Add keys without amending WS-ADR-0003 | Not recorded | Not recorded | Its current key list would become false |
| A separate form file beside the registry | Not recorded | Two machine owners of document form | Contradicts REQ-0003-FR-0012 |
| A bare `role` key | Not recorded | Not recorded | The authority guard reserves agent field names |

##### 대안 설명

- **Bump to generation 11:** rejected; the fail-closed pre-edit guard and the
  history reader pin generation 10, and earlier optional keys were added
  without a bump.
- **Add keys without amending WS-ADR-0003:** rejected; its current key list would
  become false.
- **A separate form file beside the registry:** rejected; two machine owners of
  document form would contradict REQ-0003-FR-0012.
- **A bare `role` key:** rejected; the authority guard reserves agent field
  names.

##### 비교와 배제 근거

The requirement allows one machine owner of document form, so the keys belong in the
registry, and the record that lists its keys has to change with them.

#### 선택과 근거

##### 결정 내용

1. **Top-level keys.** `schema_version` stays 10, as it did when
   `readme_navigation`, `document_language` and `shared_contract` were added
   as optional keys. The top-level keys are
   `$schema`, `$id`, `schema_version`, `profiles`, `lifecycle_domains`,
   `readme_navigation`, `document_language`, `shared_contract` and
   `common_forms`. Families and modes are unchanged.
2. **Common forms.** `common_forms` holds one form per common document role,
   each a section tree as in COMMON-DOC-FORM-1, plus named extensions with
   condition, owner, verification, review and removal. A role receives its form
   only in the change that moves its documents.
3. **Profile keys.** A profile may carry `document_role` and, for a template
   profile, `template_definition`. The authority guard admits them as optional
   keys and keeps its ban on agent fields.
4. **Shared contract.** The record carries `approved_by`, `approved_at`,
   `scope`, `effective_from`, `migration`, `rollback` and `consumer_version`,
   and its stage is `candidate`, `approved` or `adopted`. An approval fact that
   is not on record is `unverified`, never inferred.
5. **Bounded coexistence.** The H2 lists stay only for profiles
   whose role has no form yet; the change that moves the last role removes
   them and their checks.
6. **Decision makers and confirmation.** The current user decides acceptance;
   compliance is confirmed by the registry, Markdown profile and lifecycle
   validators and the owning Task.

##### 권한과 효력

**Current-state clarification (2026-12-30).**
All profiles have moved to `common_forms` (zero legacy H2 lists remain), A02B
retired the retained ADR form so every ADR uses the core decision form, and
[WS-ADR-0015](./0015-registry-schema-version-semver.md) moved `schema_version`
to SemVer (currently `22.x` in `docs/99.templates/registry.json`). Every other
clause of this record stays.

**Current-state clarification (2026-12-23).**
The local Rule Levels table that the policy definitions carry under this record states
the level and status of every issued rule. One row may name one rule or a range,
`<CODE>-R001 to <CODE>-R003`, of consecutive active rules with the same level; a retired
rule keeps a row of its own. The common Policy form asks for the level of each rule, so
a table of exceptions only is not enough.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [WS-ADR-0003](./0003-common-document-contract-v9.md) | Amends only the current-state key list; every other clause stays | N/A — no current Spec package |

#### 결정의 결과

##### 영향

**Explicit Non-goals**

- Editing WS-ADR-0003's body or any other WS-ADR-0003 clause.
- Changing any current document's headings in the change that adopts this
  decision.
- A document generator; templates stay hand-copied and checked.
- Moving `docs/99.templates/` (Q-08 keeps the path).

- **Positive:** one registry carries the same form for every document of a
  role, and the Policy role, template definitions and contract approval facts
  become machine-readable.
- **Trade-off:** two heading models coexist until the last role moves, so
  readers must check whether a profile has a form.

##### 후속 조치

Completed: every document role has migrated to `common_forms` (zero legacy H2 lists remain) and the retained ADR form was retired under A02B.

## 관계와 출처

### 관련 문서

- **Requirements:** [REQ-0003-FR-0012](../../../01.requirements/0003-workspace-agent-governance-platform.md), [REQ-0003-FR-0027](../../../01.requirements/0003-workspace-agent-governance-platform.md).
- **Architecture:** [WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md).
- **Change:** N/A — no current Spec package; Git history holds its acceptance and exact source.
