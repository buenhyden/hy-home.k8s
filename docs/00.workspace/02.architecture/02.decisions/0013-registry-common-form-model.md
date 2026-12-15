---
title: "Registry Common Form Model"
version: "2.0.2"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-15"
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

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 현재 맥락과 결정 동인

##### Problem and Drivers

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

##### Decision Scope

The affected clauses and documents are named in Chosen Option and Lifecycle Traceability below.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

- **Bump to generation 11:** rejected; the fail-closed pre-edit guard and the
  history reader pin generation 10, and earlier optional keys were added
  without a bump.
- **Add keys without amending WS-ADR-0003:** rejected; its current key list would
  become false.
- **A separate form file beside the registry:** rejected; two machine owners of
  document form would contradict REQ-0003-FR-0012.
- **A bare `role` key:** rejected; the authority guard reserves agent field
  names.

##### Trade-offs

The reason each option was excluded is stated with it under Considered Options.

#### 선택된 결정과 이유

##### Chosen Option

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

##### Authority and Effect

**Current-state clarification (2026-11-14).**
[WS-ADR-0016](./0016-accepted-decision-retained-form.md) narrows Decision 5 for
the ADR role. The retained H2 lists of the accepted ADRs from the earliest one to
WS-ADR-0015 stay, with their checks, as a registered extension under Decision 2
until a successor replaces each of those ADRs; the H2 lists of profiles still
leave with the change that moves the last role. Every other clause of this
record stays.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [WS-ADR-0003](./0003-common-document-contract-v9.md) | Amends only the current-state key list; every other clause stays | N/A — no current Spec package |

#### 긍정적·부정적 영향 및 후속 조치

##### Impacts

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

##### Follow-up

- **Follow-up:** each role's form arrives with the change that moves its
  documents; the ADR family keeps its current form for accepted ADRs until each
  is replaced.

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

- **Requirements:** [REQ-0003-FR-0012](../../../01.requirements/0003-workspace-agent-governance-platform.md), [REQ-0003-FR-0027](../../../01.requirements/0003-workspace-agent-governance-platform.md).
- **Architecture:** [WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md).
- **Change:** N/A — no current Spec package; its acceptance and exact source are summarized in REQ-0003 Archived Lineage.

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
