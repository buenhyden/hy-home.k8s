---
title: "Registry Schema Version SemVer Amendment"
version: "2.0.5"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-30"
artifact_id: "WS-ADR-0015"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0015: Registry Schema Version SemVer Amendment

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This amendment records that the Stage 99 registry value
`schema_version` is a SemVer string, not an integer. The declared generation 10
maps to `10.0.0`, the initial adoption value was `11.0.0`, and the live edition
is owned by `docs/99.templates/registry.json` (currently `22.x`). It amends the
current-state sentences of accepted
[WS-ADR-0003](./0003-common-document-contract-v9.md) and Decision 1 of accepted
[WS-ADR-0013](./0013-registry-common-form-model.md) that name the integer, as
WS-ADR-0013 amended WS-ADR-0003. Both ADRs keep their bodies and every other
clause stays.

This record uses the core decision form (converted after A02B retired the
retained accepted-ADR form). The current user accepted this decision on
2026-11-14. The acceptance is recorded in the owning Task. It accepts no
criterion by itself.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The current requirements separate the Registry serialization version from the
profile content version, and say an integer value moves by an explicit mapping
after its consumers are analysed. On 2026-11-14 the user decided that the
requirement text governs a conflict with a current rule.

The Registry named a generation by an integer from 1 to 10; the values were
never SemVer. WS-ADR-0013 Decision 1 says the
integer value stayed unchanged when optional keys were added. An integer cannot carry the MINOR and
PATCH steps of the bump rule. The strict loader and the
profile schema reject an unknown key, so a new top-level key is a breaking
change. Three readers pin the value by equality: the strict loader, the history
reader of the lifecycle validator and the pre-edit write guard, which fails
closed with `HOOK-DOC-REGISTRY`.

[REQ-0003-FR-0012](../../../01.requirements/0003-workspace-agent-governance-platform.md)
makes the registry the single machine owner of document form;
[WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md) is the
governance view.

##### 결정 범위

The affected clauses and documents are named in 결정 내용 and Lifecycle Traceability below.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| A SemVer string for `schema_version` | Carries MINOR and PATCH steps, with a defined starting value and a stated level rule | A reader must combine WS-ADR-0003 and WS-ADR-0013 with this record | **Chosen** |
| The integer 11 | Not recorded | Cannot carry MINOR and PATCH steps | The user decided the string form |
| Convert every value to `1.0.0` | Not recorded | Erases the generation order code and history rely on | The mapping must preserve order and meaning |
| Keep the integer and add a second version field | Not recorded | The two fields would drift | One fact would have two machine owners |
| Keep the value at 10 for additive keys | Not recorded | Not recorded | Strict consumers reject an unknown key, so such a key is a breaking change |

##### 대안 설명

- **The integer 11**: rejected; an integer cannot carry MINOR and
  PATCH steps, and the user decided the string form.
- **Convert every value to `1.0.0`**: rejected; it erases the generation order
  that code and history rely on.
- **Keep the integer and add a second version field**: rejected; two machine
  owners of one fact would drift.
- **Keep the value at 10 for additive keys**: rejected; the strict consumers
  reject an unknown key, so such a key is a breaking change.

##### 비교와 배제 근거

Consumers must tell a breaking change from an additive one, which one integer cannot
show. The string form does, and it keeps the existing order and a single owner.

#### 선택과 근거

##### 결정 내용

1. **Representation.** `schema_version` is a JSON string holding a SemVer value
   of the repository grammar with no prerelease and no build metadata, in the
   registry and as the `const` of its schema property. A reader that needs the
   MAJOR number reads it from the string.
2. **Mapping.** An integer generation `N` of 1 to 10 means `N.0.0`: the
   integer scheme recorded no compatible revision, so MINOR and PATCH are 0.
   Generation 10 is `10.0.0`. The mapping preserves order and meaning, makes no
   compatibility claim between generations and never converts a value wholesale
   to `1.0.0`. One reader function owns it, and only the history reader, which
   reads registry blobs of earlier commits, accepts an integer.
3. **Current value.** This change replaces the integer by a string and breaks
   every reader that was valid before, so it is MAJOR and the registry value is
   `11.0.0`.
4. **Readers.** The loader and the write guard accept the one MAJOR number they
   implement and refuse any other. The history reader reads every blob whose
   MAJOR number is in an explicit readable set with its own typed reading and
   falls back to the current registry only for a blob it cannot read. A MAJOR
   step appends its number to the readable set and edits the implemented number
   in the code and in the guard; a MINOR or PATCH step edits the registry value
   and the schema `const` only.
5. **Bump rule.** The public contract of a Registry Schema Version is what code
   reading the registry observes. The release unit is one change set that lands
   on `main`, and the highest level wins. MAJOR is a change that breaks a
   registry or a consumer that was valid before, including a new key where a
   strict consumer rejects an unknown key. MINOR is a compatible addition that
   earlier valid producers and consumers survive. PATCH is a compatible fix that
   enforces an already declared contract. NO_CHANGE leaves the serialization
   shape untouched. Each later registry change applies its own bump at its
   implementation commit and records the level and the reason in its Task.
6. **Amended sentences.** WS-ADR-0003's current-state sentence that the current
   Registry is `schema_version` 10 reads: `schema_version` is a SemVer string
   whose current value is `11.0.0`, and generation 10 is `10.0.0`. WS-ADR-0013
   Decision 1's `schema_version` stays 10 reads: the optional keys it added
   carry no separate step and belong to generation 10, `10.0.0`.
7. **Decision makers and confirmation.** The user decided the representation,
   the mapping and the current value on 2026-11-14 and decides acceptance of
   this record. Compliance is confirmed by the registry, Markdown profile,
   links and lifecycle validators, the regression tests and the owning Task.

##### 권한과 효력

The decision maker and the confirmation of compliance are stated in item 7 of 결정 내용; the lineage to WS-ADR-0003 and WS-ADR-0013 is in Lifecycle Traceability below.

**Current-state clarification (2026-12-15).** The integer branch of the reader
function, which 결정 내용 2 and 4 and the Operational item of 영향 keep
for the history reader, was removed on 2026-12-15. An integer `schema_version`
is refused like any non-SemVer value, and the history reader reads only SemVer
strings. Every other clause stays.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [WS-ADR-0003](./0003-common-document-contract-v9.md) | Amends only the current-state sentence that names the integer; every other clause stays | N/A — no current Spec package |
| [WS-ADR-0013](./0013-registry-common-form-model.md) | Amends only Decision 1's integer sentence; every other clause stays | N/A — no current Spec package |

#### 결정의 결과

##### 영향

**Explicit Non-goals**

- Editing the body of WS-ADR-0003 or WS-ADR-0013, or any other clause of either.
- Changing any profile, form, template, lifecycle domain or section content,
  which is the profile content version.
- The integer versions of other files: the agent role registry and the three
  provider bindings (Claude, Codex, Antigravity), the validation registry, the
  work residue ledger and the workspace memory database.
- Contract Versions, Document Revisions, artifact identities and package
  edition labels.

- **Positive**: the registry can carry MINOR and PATCH steps, and each later
  change has a defined starting value and a stated level rule.
- **Negative**: a reader must combine WS-ADR-0003 and WS-ADR-0013 with this record
  until each is replaced.
- **Operational**: a MAJOR step edits one constant of the code, one of the
  guard, the registry value and the schema `const` together, and an old blob
  stays readable while the history window reaches it. The integer branch of the
  reader function was removed on 2026-12-15 (see Current-state clarification above).

##### 후속 조치

Completed: the SemVer `schema_version` format is active in `docs/99.templates/registry.json` and the legacy integer branch of the history reader was removed on 2026-12-15.

## 관계와 출처

### 관련 문서

- **Requirements:** [REQ-0003-FR-0012](../../../01.requirements/0003-workspace-agent-governance-platform.md), [REQ-0003-FR-0027](../../../01.requirements/0003-workspace-agent-governance-platform.md).
- **Architecture:** [WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md).
- **Change:** N/A — no current Spec package; Git history holds its acceptance and exact source.
