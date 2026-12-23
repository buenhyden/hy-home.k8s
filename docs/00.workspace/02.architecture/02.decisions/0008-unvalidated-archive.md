---
title: "Unvalidated Archive"
version: "2.0.3"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-23"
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

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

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

##### 결정 범위

The decision applies to `docs/98.archive/` and to the checks that read it; the consumers it affects are named under 결정 내용.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Keep `docs/98.archive/` outside validation, with its README and structure | QA no longer selects archive gates | Nothing in the repository checks archive content except secret scanning | **Chosen** |
| Keep the code and disable the gates | Not recorded | Dormant validators still constrain every later change | The operator asked for deletion |
| Keep the archive bodies without validation | Not recorded | Not recorded | The operator asked to keep only the README and structure |

##### 대안 설명

- **Keep the code and disable the gates.** Rejected: the operator asked for
  deletion, and dormant validators still constrain every later change.
- **Keep the archive bodies without validation.** Rejected: the operator
  asked to keep only the README and structure.

##### 비교와 배제 근거

The operator's request decides both points: the validators are deleted, and only the
README and structure stay.

#### 선택과 근거

##### 결정 내용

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

##### 권한과 효력

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under 결정 내용.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| N/A — a former decision on archive retention; Git history keeps it | Supersedes that decision, removed from the decision log; Git history holds it and there is no current Spec package; no retention unit, catalog or citation table carries forward | N/A — no current Spec package |

#### 결정의 결과

##### 영향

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

##### 후속 조치

No follow-up work or re-review condition is recorded in this decision; the work it excludes is listed under Explicit Non-goals in 영향.

## 관계와 출처

### 관련 문서

Requirement: REQ-0003-FR-0020 in
[REQ-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md).
