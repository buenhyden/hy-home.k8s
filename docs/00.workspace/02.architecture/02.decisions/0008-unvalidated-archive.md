---
title: "Unvalidated Archive"
version: "2.0.2"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-15"
artifact_id: "WS-ADR-0008"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0008: Unvalidated Archive

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

`docs/98.archive/` stops being a validated stage. No validator reads it, no
migration is recorded or proved, and no current document depends on the
archive or on Git history to be understood. The directory keeps its README and disposition structure.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 현재 맥락과 결정 동인

##### Problem and Drivers

A former decision kept retained
units frozen, catalogued and re-verified: a Retention Catalog with Git
envelopes, a Retention Assessment table, an ordered citation table, sealed
migration ledgers and a dedicated integrity gate. On 2026-11-03 that model
cost three registered QA gates, about 15,700 lines of archive scripts and
tests, and archive and migration branches in the link, lifecycle,
Markdown-profile, language and agent-consumer validators. Every move into the
archive needed proof, and every later validator change had to keep the frozen
generations passing.

The operator asked on 2026-11-03 to minimize and, where possible, delete
every CI/CD check of the archive's files and entries, together with the
migration checks, and then to delete the archived files and keep only the
README and structure.

##### Decision Scope

The decision applies to `docs/98.archive/` and to the checks that read it; the consumers it affects are named under Chosen Option.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

- **Keep the code and disable the gates.** Rejected: the operator asked for
  deletion, and dormant validators still constrain every later change.
- **Keep the archive bodies without validation.** Rejected: the operator
  asked to keep only the README and structure.

##### Trade-offs

The costs and the reason each option was excluded are stated with that option under Considered Options.

#### 선택된 결정과 이유

##### Chosen Option

- `docs/98.archive/**` is outside the document inventory. No profile, form,
  lifecycle, link, catalog, retention, citation, assessment, envelope or
  migration rule applies to it.
- A change under it reruns only secret scanning. Its files other than
  `docs/98.archive/README.md` are excluded from formatters and Markdown lint;
  the README stays formatted and linted as the stage index. A link into it is
  not checked.
- A document that is no longer current leaves its stage by deletion or by a
  move into the archive. Neither needs a record. Git may recover a deleted
  file for a maintainer, but recovery is not a requirement of any current
  document: a current document states the meaning it needs directly. Git
  history of the product at large is a separate matter from the archive
  content removed here, and the archive content is never a required recovery
  or reference of a current target.
- A move between active stages keeps no migration record. Exact-blob renames
  stay denied by the lifecycle gate as before.
- The archive keeps its README and disposition directories. Its earlier
  bodies, tombstones, migration ledgers and catalog leave the tree.

##### Authority and Effect

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under Chosen Option.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| N/A — a former decision on archive retention; Git history keeps it | Supersedes that decision, removed from the decision log; Git history holds it and there is no current Spec package; no retention unit, catalog or citation table carries forward | N/A — no current Spec package |

#### 긍정적·부정적 영향 및 후속 조치

##### Impacts

**Explicit Non-goals**

- Rewriting completed Task evidence or historical ADR text that describes the
  earlier model.
- Changing lifecycle states, supersession, or secret scanning for current
  documents.

- QA no longer selects archive gates, and validators no longer carry frozen
  generation exemptions.
- Nothing proves where an archived document came from. A wrong deletion can be
  recovered from Git by a maintainer, not from a catalog, and no current
  document relies on that recovery.
- A current document links the current owner, not an archived file. An
  existing link into the archive stays unchecked, so a completed record that
  cannot be edited keeps its bytes.

##### Follow-up

No follow-up work or re-review condition is recorded in this decision; the work it excludes is listed under Explicit Non-goals in Impacts.

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

Requirement: REQ-0003-FR-0020 in
[REQ-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md).

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
