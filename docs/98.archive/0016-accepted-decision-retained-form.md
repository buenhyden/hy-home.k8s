---
title: "Accepted Decision Retained Form"
version: "2.0.1"
type: "workspace/architecture-decision"
status: "deprecated"
owner: "platform"
updated: "2026-12-15"
artifact_id: "WS-ADR-0016"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
archived_at: "2026-12-15"
archive_reason: "The retained ADR form was retired by A02B; every ADR now uses the core decision form."
superseded_by: "none"
---

# WS-ADR-0016: Accepted Decision Retained Form

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 현재 맥락과 결정 동인

##### Problem and Drivers

[WS-ADR-0013](./0013-registry-common-form-model.md) Decision 5 says the H2 lists
stay only for profiles whose role has no form yet, and that the change that
moves the last role removes the lists and their checks. Decision 2 of the same
record says a role receives its form only in the change that moves its
documents, and its Follow-up says the ADR family keeps its current form for
accepted ADRs until each is replaced. The two cannot both hold once
the ADR role receives its form: the accepted ADRs keep seven H2 that the form
tree does not have, so their lists and the checks that read them must outlive
the change that moves the last role. [WS-ADR-0015](./0015-registry-schema-version-semver.md)
is the last accepted ADR written in the form of its day.

On 2026-11-14 the user decided that the accepted-ADR exception is a retained
form bounded by a closed identity range, and that the range runs from the earliest ADR to
WS-ADR-0015. The sixty-one identities include numbers whose ADR has
left the tree, which `LIFECYCLE-IDENTITY-REUSE` already refuses to mint again.
[REQ-0003-FR-0012](../../../01.requirements/0003-workspace-agent-governance-platform.md)
makes the registry the single machine owner of document form;
[WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md) is the
governance view.

##### Decision Scope

This record covers the ADR role only: the form an accepted ADR is checked
against, the key `layer`, and how the removal in WS-ADR-0013 Decision 5 reads for
the ADR role. It changes no accepted ADR, no other role's form and no lifecycle
state. The removal of the H2-list model for profiles, of `_form_headings` and of
the list-mode checks stays with the change that moves the last role.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

- **Retain through WS-ADR-0014:** rejected; WS-ADR-0015 was accepted before this change lands and is written in the old form.
- **Retain by status alone:** rejected; an ADR accepted in the common form would
  fail against the retained lists.
- **Migrate every accepted ADR to the common form:** rejected; an
  accepted ADR is kept in the form it was accepted in, and an accepted decision is never
  edited in place.
- **Remove the lists with the last role regardless:** rejected; the accepted
  ADRs would then have no H2 contract at all.

##### Trade-offs

| Alternative | Trade-off |
| --- | --- |
| Closed identity range (chosen) | Two heading models coexist for the ADR role until each ADR in the range is replaced; the bound and its check keep the range from widening unnoticed. |
| Retain through WS-ADR-0014 | Needs one more accepted ADR to be migrated or exempted, which breaks the rule that an accepted ADR keeps its accepted form. |
| Retain by status alone | Makes the exception open-ended, so a new accepted ADR could keep the old form. |
| Migrate every accepted ADR | Rewrites accepted decisions and their approval history. |
| Remove the lists with the last role regardless | Leaves 36 accepted ADRs unchecked. |

#### 선택된 결정과 이유

##### Chosen Option

1. **Retained form.** An accepted ADR whose identity is in the range from the earliest ADR to WS-ADR-0015
   keeps the seven H2 it was accepted with (Overview, Context, Decision,
   Explicit Non-goals, Consequences, Alternatives, Traceability). The registry
   holds them as one `retained_form` extension of the ADR form, bounded by an
   anchored identity expression that matches those sixty-one identities and
   nothing else.
2. **Common form after the range.** Every ADR written after WS-ADR-0015 takes the
   common ADR form in every status, `accepted` included. The bound is closed:
   the registry check refuses a bound of the ADR role that matches WS-ADR-0016,
   and the bound is never widened.
3. **Narrowing of WS-ADR-0013 Decision 5.** The H2 lists and list checks of
   profiles leave with the change that moves the last role, as Decision 5 says.
   The retained H2 lists of the accepted ADRs in the range are not profile
   lists. They stay, with their checks, as a registered extension under
   Decision 2 until a successor replaces each of those ADRs. This record
   replaces no paragraph of WS-ADR-0013 and every other clause of it stays.
4. **Layer key.** The key `layer` stays only on an accepted ADR inside the same
   range and is never added to a new document, so both accepted-ADR exceptions
   share the one identity discriminator.

##### Authority and Effect

The current user is the decision maker and accepted this decision on
2026-11-14. The acceptance is recorded in the owning Task. It accepts no criterion by itself. The narrowing applies from the time this record
was set `accepted`, and WS-ADR-0013 carries one dated current-state
clarification that links this record.
Compliance is confirmed by the registry, Markdown profile, links and lifecycle
validators, the regression tests and the owning Task.

**Sources**

- **Requirements:** [REQ-0003-FR-0012](../../../01.requirements/0003-workspace-agent-governance-platform.md), [REQ-0003-FR-0013](../../../01.requirements/0003-workspace-agent-governance-platform.md).
- **Architecture:** [WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md).

**Supersession**

This record supersedes no ADR. It narrows Decision 5 of
[WS-ADR-0013](./0013-registry-common-form-model.md) as Decision 3 states and
leaves every other clause of it in force.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [WS-ADR-0013](./0013-registry-common-form-model.md) | Narrows only Decision 5 by dated clarification; replaces no paragraph and every other clause stays | N/A — no current Spec package |

#### 긍정적·부정적 영향 및 후속 조치

##### Impacts

- **Positive:** the ADR role has a form and a TemplateDefinition, a new ADR
  starts from the common form, and the exception is a registered, bounded and
  checked extension instead of an open status rule.
- **Negative:** a reader must combine WS-ADR-0013 with this record until each ADR
  in the range is replaced.
- **Operational:** the bound is an anchored expression over the artifact
  identity, and `layer` follows it.

##### Follow-up

The retained form is removed when no ADR in the range remains in the tree, each
having been replaced by a successor. The change that removes the H2-list model
for profiles keeps this extension.

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
