---
title: "Work Residue Ledger Amendment"
version: "2.0.4"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-30"
artifact_id: "WS-ADR-0014"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0014: Work Residue Ledger Amendment

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

The operator decided on 2026-11-13 that the repository
keeps one machine ledger for work residue: open handoffs, conflicts, adoption
items and survey items. This scoped amendment narrows the no-ledger clauses of
[WS-ADR-0002](./0002-current-corpus-retention-and-validation-ownership.md),
[WS-ADR-0004](./0004-common-knowledge-and-prompt-surfaces.md),
[WS-ADR-0005](./0005-agent-contract-and-resource-ownership.md) and
[WS-ADR-0006](./0006-local-qa-and-semver-release-ownership.md) from "no ledger" to
"no competing progress ledger of execution state". The four
ADRs state this narrowing in their own text and stay accepted for every other
clause. This record is
`accepted`; it changes no validator, registry, schema or ledger file.

The current user accepted this decision on 2026-11-13. The acceptance is recorded in the owning Task. It accepts no criterion by itself.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The current requirements ask for one machine ledger from which unfinished,
adoption and survey state is derived, and forbids a competing progress ledger.
The accepted clauses read more broadly than that rule:

- WS-ADR-0004 retires the memory structure because a generated progress ledger
  competed with the owning Spec Task.
- WS-ADR-0005 Decision 4 excludes "a second state ledger" and its Non-goals
  exclude "a central progress ledger".
- WS-ADR-0006 excludes a "permanent progress ledger".
- WS-ADR-0002 keeps execution instances and a "roster" out of governance text.

[REQ-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md)
FR-0019 and FR-0022 and
[WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md) carry the
same reading. At the time of this decision, a separate amendment record (the
former `WS-ADR-0009`, later folded into its target ADRs and retired) set the
pattern of one record that narrows named clauses; later `AUTHOR-R013` also
admitted operator-approved in-place revision. The retired structure stays
retired: `scripts/validation/repository/quality.py` refuses a tracked
`progress.md`, and `tests/test_common_agents_document_routes.py` keeps the
`.agents` routes registered. These, not a governance validator, are the guards
that exist.

##### 결정 범위

The affected clauses and documents are named in 결정 내용 and Lifecycle Traceability below.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| One JSON ledger for work residue only | Markdown-only or JSON-only residue becomes detectable once package 2 exists; the requirement and the no-ledger clauses read consistently | A reader must combine each amended ADR with this record | **Chosen** |
| Carry residue in Task rows only | Not recorded | Residue that exists only in Markdown or only in JSON goes undetected | The requirements ask for one machine ledger |
| A ledger that also holds Task status and evidence | Not recorded | Not recorded | It competes with the Task for execution state |
| A committed generated view | Not recorded | A copy drifts | Views are derived on demand |
| Supersede each of the four ADRs | Not recorded | Not recorded | Their other clauses stay current |

##### 대안 설명

- **Keep "no ledger" and carry residue in Task rows only**: rejected; the
  requirements ask for one machine ledger and Task rows cannot detect residue
  that exists only in Markdown or only in JSON.
- **A ledger that also holds Task status and evidence**: rejected; it competes
  with the Task for execution state.
- **A committed generated view**: rejected; a copy drifts, so views are derived
  on demand.
- **Superseding each of the four ADRs**: rejected because their other clauses
  stay current.

##### 비교와 배제 근거

The requirement asks for a ledger, and the Task must stay the only owner of execution
state. A ledger limited to residue satisfies both.

#### 선택과 근거

##### 결정 내용

1. **Ledger rule.** One JSON ledger with its schema holds work residue only:
   open handoffs, conflicts, adoption items and survey items. The Task and its
   EVD rows remain the only owner of execution state, status, evidence and
   acceptance. A terminal entry carries a closure reference to an EVD row.
   Adoption entries reference `shared_contract` and `common_forms` of
   `docs/99.templates/registry.json` by key and copy none of their values.
   Views are derived on demand by a script like `scripts/document-backlinks.py`;
   no view is committed. Seeding takes current truth: stale or historical rows
   are closed by Resolves EVD rows or registered historical tables, and no
   recorded row is rewritten. Stage 90 is excluded, because audit, research and
   data stay evidence (REQ-0003-FR-0021).
2. **Entry fields and state.** An entry holds an identity, a kind (handoff,
   conflict, adoption or survey), a state, an owner, a resume condition, a
   source reference and, when terminal, a closure reference to an EVD row. The
   entry `state` is only open or terminal; it is compared with the Task and EVD
   rows (identity, state, owner and resume condition must agree) and never
   copies a Task status such as `draft` or `in-progress`. For residue the
   ledger entry is authoritative, and the Task Handoff rows point to it once
   the ledger exists.
3. **Retirement.** A terminal entry is pruned no later than the owning
   package's exit; its closure reference is valid only until then.
4. **Location and name.** The ledger is the "work residue ledger"; the word
   "progress" is not used for it. It is not under `memory/`, no file is named
   `progress.*`, and a registered document route is required when the file lies
   under `.agents/`.
5. **Narrowed clauses.** WS-ADR-0004's retired-memory-structure paragraph,
   WS-ADR-0005 Decision 4's "without a second state ledger" and Non-goal
   "creates no central progress ledger", WS-ADR-0006's Non-goal "permanent
   progress ledger", and WS-ADR-0002's execution-instance and "roster" clauses
   each read: no competing progress ledger of execution state, and the work
   residue ledger of this decision is not one. WS-ADR-0005 Decision 4's knowledge
   surface holds no residue state. A roster copies instance state; the residue
   ledger holds residue pointers only.

##### 권한과 효력

The operator, as request owner, decided this on 2026-11-13. Compliance is
confirmed by the strict document checks and by comparing each amended sentence
with this text.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [WS-ADR-0002](./0002-current-corpus-retention-and-validation-ownership.md) | Narrows the execution-instance and roster clauses by clarification; every other clause stays | N/A — no current Spec package |
| [WS-ADR-0004](./0004-common-knowledge-and-prompt-surfaces.md) | Narrows the retired-memory-structure paragraph by clarification; every other clause stays | N/A — no current Spec package |
| [WS-ADR-0005](./0005-agent-contract-and-resource-ownership.md) | Narrows Decision 4's second-state-ledger clause and the central-ledger Non-goal by clarification; every other clause stays | N/A — no current Spec package |
| [WS-ADR-0006](./0006-local-qa-and-semver-release-ownership.md) | Narrows the permanent-progress-ledger Non-goal by clarification; every other clause stays | N/A — no current Spec package |

#### 결정의 결과

##### 영향

**Explicit Non-goals**

- Building the ledger, its schema, the derivation script, the validator, the
  seed or tests; a separate work item owns them.
- Restoring the removed progress ledger, a `memory/` structure or any owner of
  execution state, status, evidence or acceptance other than the Task.
- A ledger entry for hold, disposition or retention (REQ-0003-FR-0020) or for a
  Stage 90 document (REQ-0003-FR-0021).
- A Tombstone, archive record or replacement of any amended ADR as a whole.

- **Positive**: the requirement for one machine residue ledger and the accepted
  no-ledger clauses read consistently, and Markdown-only or JSON-only residue
  becomes detectable once package 2 exists.
- **Negative**: a reader must combine each amended ADR with this record.

##### 후속 조치

- **Operational**: Completed — `docs/03.specs/work-residue-ledger.json`,
  `docs/99.templates/01.contracts/work-residue-ledger.schema.json`,
  `scripts/work-residue-ledger.py`, and
  `scripts/validate-work-residue-ledger.py` are implemented and active.

## 관계와 출처

### 관련 문서

The amendment applies only to the clauses named in 결정 내용. The amended
ADRs keep their bodies, and their 2026-11-13 clarifications refer to this
record.

- **Requirement**: [REQ-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md)
  FR-0019 and FR-0022.
- **Architecture**: [WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md).
- **Specification**: N/A — no current Spec package; Git history holds its acceptance and exact source.
