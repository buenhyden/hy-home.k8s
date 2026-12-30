---
title: "Package Exit Shape Check"
version: "2.0.5"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-30"
artifact_id: "WS-ADR-0011"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0011: Package Exit Shape Check

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

This accepted amendment narrows one clause of accepted
[WS-ADR-0010](./0010-manual-document-disposition-review.md) Decision 6,
"Existing validators do not enforce them", for Stage 03 packages only. A
staged commit that removes a Stage 03 package in the wrong shape becomes a
validation failure. The rest of WS-ADR-0010 is unchanged: recovery proof, hold
review, consumer transfer and disposition authority stay a manual procedure
with independent review, and no archive-content or historical-cutover gate is
introduced. WS-ADR-0010 keeps its body; this decision amends it, as WS-ADR-0010
amended WS-ADR-0008. (Note: R3's Archived Lineage requirement below was later
superseded by [WS-ADR-0019](./0019-package-exit-and-current-namespace-identity.md);
R1, R2, R4 and Decisions 2 and 3 remain active.)

The current user accepted this decision on 2026-11-11, after an independent
code review of the implementing change passed. The acceptance is recorded in
the owning Task. It authorizes no package disposition by itself.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

WS-ADR-0010 Decisions 4 to 6 define how a completed Stage 03 package leaves the
tree: the package Task freezes its consumer, hold, authority and method
decision before the final source commit; the surviving Requirement's Archived
Lineage records each file's recovery proof; then the package is deleted. Its
Consequences say a bypass is not rejected automatically and that enforcement
needs a separately designed follow-up.

A review of the lifecycle comparison found
that the lifecycle comparison reports nothing for deleted paths. An unfinished
package, part of a package, a package without an Archived Lineage entry, and
edits to a finished package's Spec or Plan all pass every check. A presence
check, which fails while a finished package is still in the tree, was
rejected: WS-ADR-0010 Decision 5 lets a source stay in place without a time
limit, and marking each deferral would need a new field the lifecycle policy
forbids.

##### 결정 범위

The affected clauses and documents are named in 결정 내용 and Lifecycle Traceability below.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| An event-scoped shape check in `staged` mode | The closure shape is enforced at commit time, so a finished package cannot silently become live scope again | A withdrawal takes two commits; a commit without the active hooks is not checked | **Chosen** |
| Presence gate | Not recorded | Needs a deferral marker the policy forbids | Conflicts with WS-ADR-0010 Decision 5 |
| No check | Not recorded | Deleted paths, partial packages and edits to a finished package pass every check | Rejected by the user on 2026-11-11 in favour of this rule |
| Range check in CI | Not recorded | The merge base hides a package created and closed in one range | Rejected for now |

##### 대안 설명

- **Presence gate:** rejected; it conflicts with WS-ADR-0010 Decision 5 and
  needs a deferral marker the policy forbids.
- **No check:** rejected by the user on 2026-11-11 in favour of this rule.
- **Range check in CI:** rejected for now; the merge base hides a package
  created and closed in one range.

##### 비교와 배제 근거

The check has to see the deletion itself. The staged index shows it, a CI range can hide
it, and a presence gate would forbid a package the policy allows to stay.

#### 선택과 근거

##### 결정 내용

1. **Event-scoped shape check.** In the lifecycle validator's `staged` mode,
   rule `LIFECYCLE-PACKAGE-EXIT` refuses a staged change that deletes any
   Markdown file of a Stage 03 package that is not finished at the base (R1),
   deletes only some of a package's Markdown files (R2), deletes a whole package while no
   Requirement changed in the same commit names its path in an Archived
   Lineage section (R3), or edits the Spec or Plan of a package that has at
   least one Task, all terminal (R4). The rule reads only the governed
   Markdown the lifecycle validator already reads; other file types in a
   package stay outside it.
2. **Finished.** A package is finished when every Task it has is `completed`
   or `cancelled` and either it has at least one Task or its Spec is
   `cancelled`.
3. **Manual remainder.** The rule checks the shape of one change only. It does
   not parse or verify recovery proof, holds, consumers or authority, does not
   check whether a finished package still exists, reads no archive, and runs
   in no CI or explicit-ref comparison. WS-ADR-0010 Decision 6 still governs
   everything except the shape named in Decision 1.

##### 권한과 효력

This section records no separate approval; the lineage of this decision and its effect on WS-ADR-0010 are in Lifecycle Traceability below.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [WS-ADR-0010](./0010-manual-document-disposition-review.md) | Narrows only Decision 6's "validators do not enforce them" for the Stage 03 package exit shape; every other clause stays | N/A — no current Spec package |

#### 결정의 결과

##### 영향

**Explicit Non-goals**

- Editing WS-ADR-0010 or WS-ADR-0008.
- A presence, age or deferral-marker check, or a new field on any profile.
- Authenticating authority, verifying recovery bytes, or reading the archive.
- Coverage in CI or explicit-ref modes; per-commit replay is separate follow-up
  work.

- **Positive:** the closure shape WS-ADR-0010 describes is enforced at commit
  time, and a finished package cannot silently become live scope again.
- **Trade-off:** a withdrawal takes two commits, the cancellation first and
  the deletion with its lineage summary later. A commit made without the
  active hooks is not checked.

##### 후속 조치

- **Follow-up (2026-12-30 완료)**: `scripts/validate-document-lifecycle.py`에 first-parent 커밋 이력 재생(`_committed_package_exit_diagnostics`)이 구현되어, `staged` 모드뿐 아니라 `ci` 및 `explicit-ref` 모드에서도 R1·R2·R4 위반과 정상 2커밋 종료(완료 → 일괄 삭제)를 검증한다.

## 관계와 출처

### 관련 문서

- **Requirements:** [REQ-0003-FR-0015, REQ-0003-FR-0020 and REQ-0003-FR-0028](../../../01.requirements/0003-workspace-agent-governance-platform.md).
- **Architecture:** [WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md).
- **Change:** N/A — no current Spec package; Git history holds its acceptance and exact source.
- **Policy:** [document lifecycle](../../03.process/0003-document-lifecycle.md).
