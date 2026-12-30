---
title: "Repository Vocabulary in the Knowledge Surface"
version: "2.0.4"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-30"
artifact_id: "WS-ADR-0012"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0012: Repository Vocabulary in the Knowledge Surface

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This accepted amendment narrows one clause of accepted
[WS-ADR-0004](0004-common-knowledge-and-prompt-surfaces.md) Decision 3, which
says `.agents/knowledge/` owns hand-maintained pointer material that states no
policy of its own. It admits exactly one non-pointer document there,
`.agents/knowledge/glossary.md`, the Repository Vocabulary, which owns the
meaning of shared governance terms. Every other clause of WS-ADR-0004 stays.
WS-ADR-0004 keeps its body; this decision amends it, as WS-ADR-0011 amended
WS-ADR-0010.

The current user accepted this decision on 2026-11-12. The acceptance is recorded in the owning Task. It accepts no criterion by
itself.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The current requirements place the Repository Vocabulary at
`.agents/knowledge/glossary.md`, and on 2026-11-12 the user ruled that they
prevail over conflicting existing rules. The pointer-only clause of
WS-ADR-0004 conflicts with that path, and so do the context-and-memory policy, the
wiki-curator role, the knowledge-map skill and the knowledge validator, which
follow it. [REQ-0003-FR-0032](../../../01.requirements/0003-workspace-agent-governance-platform.md)
states the requirement; [WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md)
is the governance view.

##### 결정 범위

The affected clauses and documents are named in 결정 내용 and Lifecycle Traceability below.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| One vocabulary document in `.agents/knowledge/` | Term meanings have one owner under stable IDs | One document in a pointer surface follows a different form, so its readers must know the exception | **Chosen** |
| Glossary elsewhere, for example `.agents/governance/` | Not recorded | Not recorded | The package fixes the path, and the user ruled that the current requirement prevails |
| Keep the SDLC terminology table as the vocabulary | Not recorded | No stable IDs | It mixes meanings with placement rules |

##### 대안 설명

- **Glossary elsewhere (for example `.agents/governance/`):** rejected; the
  package fixes the path, and the user ruled that the current requirement
  prevails.
- **Keep the SDLC terminology table as the vocabulary:** rejected; it mixes
  meanings with placement rules and has no stable IDs.

##### 비교와 배제 근거

Terms need stable IDs and a place that states no rule. The SDLC table fails both, and
the requirement settles the path.

#### 선택과 근거

##### 결정 내용

1. **One vocabulary document.** `.agents/knowledge/glossary.md` defines the
   meaning of shared governance terms under stable `TERM-` IDs. Each term names
   the policy role and path that own its rules. It states no rule, approval
   step, command, transition or check algorithm, and policies do not redefine
   its terms.
2. **Pointer documents unchanged.** Every other document under
   `.agents/knowledge/` stays pointer material as WS-ADR-0004 Decision 3 says,
   aside from reviewed domain-fact records admitted under
   [WS-ADR-0005](./0005-agent-contract-and-resource-ownership.md) (such as the
   `knowledge-fact` block in `.agents/knowledge/domains.md`).
3. **Enforcement.** The knowledge validator routes the glossary by file name to
   a term-table check: unique well-formed IDs, existing owner paths and no
   twelve-word span copied from a named owner, counting Latin and Hangul words.
   The Stage 99 registry gives the glossary its own profile.
4. **Decision makers and confirmation.** The current user decides acceptance;
   compliance is confirmed by the knowledge validator and the owning Task.

##### 권한과 효력

The decision maker and the confirmation of compliance are stated in item 4 of 결정 내용; the lineage to WS-ADR-0004 is in Lifecycle Traceability below.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [WS-ADR-0004](0004-common-knowledge-and-prompt-surfaces.md) | Narrows only Decision 3's pointer-only knowledge clause for `.agents/knowledge/glossary.md`; every other clause stays | N/A — no current Spec package |

#### 결정의 결과

##### 영향

**Explicit Non-goals**

- Editing WS-ADR-0004's body or any other WS-ADR-0004 clause.
- Moving policy rules into the glossary or a second vocabulary file.
- Machine-checking that every common term is present; the owning Task checks
  it once against the adopted contract.

- **Positive:** term meanings have one owner, and the pointer surface stays a
  map for every other document.
- **Trade-off:** one document in a pointer surface follows a different form, so
  its readers must know the exception.

##### 후속 조치

- **Follow-up:** adopting a later vocabulary edition is a change to the
  glossary and its Contract Version, not to this decision.

## 관계와 출처

### 관련 문서

- **Requirements:** [REQ-0003-FR-0032](../../../01.requirements/0003-workspace-agent-governance-platform.md).
- **Architecture:** [WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md).
- **Change:** N/A — no current Spec package; Git history holds its acceptance and exact source.
