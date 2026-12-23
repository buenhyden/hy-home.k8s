---
title: "Governance Decision Current-State Amendment"
version: "2.0.3"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-23"
artifact_id: "WS-ADR-0009"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0009: Governance Decision Current-State Amendment

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

The operator approved on 2026-11-05 a scoped amendment that brings the
accepted clauses of seven governance ADRs in line with the current repository.
It replaces only the clauses named below.
[WS-ADR-0001](./0001-authority-first-sdlc-and-agent-governance-convergence.md),
[WS-ADR-0002](./0002-current-corpus-retention-and-validation-ownership.md),
[WS-ADR-0003](./0003-common-document-contract-v9.md),
[WS-ADR-0004](./0004-common-knowledge-and-prompt-surfaces.md),
[WS-ADR-0005](./0005-agent-contract-and-resource-ownership.md),
[WS-ADR-0006](./0006-local-qa-and-semver-release-ownership.md) and
[WS-ADR-0008](./0008-unvalidated-archive.md) stay accepted for every other
clause. Its still-valid clauses now live in those seven owner ADRs, which each
read correctly without this record. This decision changes no validator,
registry or governance file.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The 2026-11-05 Stage 02 review recorded, in each ADR's Traceability, accepted
clauses that later decisions or the implementation replaced without restating
them. Rule 3 of the Stage 02 instructions forbids rewriting them in place, and
[WS-ADR-0005](./0005-agent-contract-and-resource-ownership.md) and
PROD-ADR-0017 (External Data Service Contract Alignment) set the
pattern of one accepted record that replaces named clauses. The current
sources are:

- [WS-ADR-0008](./0008-unvalidated-archive.md) and
  [`docs/98.archive/README.md`](../../../98.archive/README.md): the archive is
  outside the document inventory and has no validator, Tombstone, Migration
  record or recovery identity.
- docs/02.architecture/AGENTS.md rule 3 and
  [document lifecycle](../../03.process/0003-document-lifecycle.md): a
  replaced Stage 02 document is summarized in the owning AD's Archived Lineage
  and deleted; the profile allows only `supersedes`.
- [`docs/99.templates/registry.json`](../../../99.templates/registry.json):
  `schema_version` 10 with the `lifecycle_domains` key.
- [`.agents/evaluations/`](../../../../.agents/evaluations/README.md): holds
  `harnesses/`, `templates/`, `README.md` and `results.md`; root `evals/` and
  its runner were retired.
- [`CHANGELOG.md`](../../../../CHANGELOG.md) and
  [`scripts/release.py`](../../../../scripts/release.py): the committed release
  owner under WS-ADR-0006.
- [`.pre-commit-config.yaml`](../../../../.pre-commit-config.yaml) and
  [`.markdownlint-cli2.yaml`](../../../../.markdownlint-cli2.yaml): both exclude
  `docs/98.archive/` except its `README.md`.

##### 결정 범위

The decision applies to the accepted ADR clauses it replaces, listed under 결정 내용 and Lifecycle Traceability.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| One amendment record for the replaced clauses | Every accepted governance decision reads true against the repository | None; each owner ADR states its current clauses | **Chosen** |
| Successor ADRs that supersede each document | Not recorded | Churns every inbound link | Deletes seven records whose other clauses stay current |
| Restore the replaced checks and runner | Not recorded | Not recorded | WS-ADR-0006 and WS-ADR-0008 removed them deliberately |
| Edit the accepted clauses in place | Not recorded | Not recorded | Rejected by Stage 02 rule 3 |

##### 대안 설명

- **Successor ADRs that supersede each document**: rejected; it would delete
  seven records whose other clauses stay current and churn every inbound link.
- **Restoring the replaced checks and runner**: rejected; WS-ADR-0006 and
  WS-ADR-0008 removed them deliberately.
- **Editing the accepted clauses in place**: rejected by Stage 02 rule 3.

##### 비교와 배제 근거

The later decisions are right and only some earlier clauses are stale. An amendment
replaces those clauses without undoing a decision or deleting a current record.

#### 선택과 근거

##### 결정 내용

1. **Archive clauses.** WS-ADR-0001's "minimal Git-backed lookup layer" with
   Migration and Tombstone records and its recovery-identity rules, WS-ADR-0002's
   "bounded Archive validator" and "bounded safety and readability checks",
   WS-ADR-0003's generation-aware Archive validation, v7/v8 historical-reader
   branch, `archive` family and `evidence` mode, and WS-ADR-0006's recurring
   Archive checks for safe-path, integrity and source recovery, its named
   Archive regressions for validator changes and its "Archive boundary" label
   for REQ-0003-FR-0027 are replaced by
   WS-ADR-0008: the archive is unvalidated and Git alone recovers a
   document.
2. **Superseded ADR retention.** WS-ADR-0001's "superseded ADRs remain in Stage 02
   and link reciprocally" with `superseded_by`, and WS-ADR-0002's "accepted and
   superseded ADRs remain in Stage 02", are replaced by: a superseded or
   withdrawn ADR is summarized in the owning AD's Archived Lineage table and
   deleted in the same change; the successor names it in `supersedes` and
   Traceability.
3. **Registry identity.** WS-ADR-0002's `lifecycleDomains` reads
   `lifecycle_domains`. WS-ADR-0003's version 9 contract is succeeded by
   generation 10: the profile families are `common`, `evaluation`,
   `governance`, `operation`, `reference` and `sdlc`, and the modes are
   `authored`, `router`, `template`, `native` and `non-target`.
4. **Release ownership.** WS-ADR-0003's Non-goal that adds no Release Record or
   CHANGELOG owner, and its external-release-evidence mode, are replaced by
   WS-ADR-0006: `CHANGELOG.md` and `scripts/release.py` own release preparation.
5. **Evaluation ownership.** WS-ADR-0004 Decision 3's sentence "Memory, rule,
   evaluation and script directories stay unadopted" with `evals/` owning the
   runner, its matching Consequences, and the Alternatives reason that an
   evaluation harness "already owns its runner" are replaced by: `.agents/evaluations/` is the adopted evaluation evidence
   owner (WS-ADR-0005 clause 5). WS-ADR-0005's "exclusive runner" is replaced by: the
   package holds evaluation forms and results and no runner; WS-ADR-0006 retired
   it, and `scripts/validation/registry.json` owns gate selection. WS-ADR-0005's
   pending knowledge-surface migration is recorded as implemented.
6. **Secret backend name.** "Vault" in the Non-goals of WS-ADR-0004, WS-ADR-0005 and
   WS-ADR-0006 means the OpenBao backend
   (PROD-ADR-0012).
7. **Archive lint scope.** WS-ADR-0008's "its files are excluded from formatters
   and Markdown lint" reads: its files other than `docs/98.archive/README.md`
   are excluded; the README stays formatted and linted as the stage index.

##### 권한과 효력

The operator, as request owner, approved these replacements on 2026-11-05.
Compliance is confirmed by the strict document checks and by comparing each
clause with the source named in 맥락과 제약.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [WS-ADR-0001](./0001-authority-first-sdlc-and-agent-governance-convergence.md) | Replaces the Stage 98 lookup-layer, recovery-identity and superseded-ADR retention clauses | N/A — no Spec package; documentation amendment |
| [WS-ADR-0002](./0002-current-corpus-retention-and-validation-ownership.md) | Replaces the Archive validator and ADR retention clauses and the registry key name | N/A — no Spec package; documentation amendment |
| [WS-ADR-0003](./0003-common-document-contract-v9.md) | Replaces the Archive generation, family and mode clauses and the release Non-goal | N/A — no Spec package; documentation amendment |
| [WS-ADR-0004](./0004-common-knowledge-and-prompt-surfaces.md) | Replaces Decision 3's evaluation clause, its Consequences and the Vault name | N/A — no Spec package; documentation amendment |
| [WS-ADR-0005](./0005-agent-contract-and-resource-ownership.md) | Replaces the exclusive-runner clause, the pending-migration status and the Vault name | N/A — no Spec package; documentation amendment |
| [WS-ADR-0006](./0006-local-qa-and-semver-release-ownership.md) | Replaces the recurring Archive check, Archive regression and Archive-boundary clauses and the Vault name | N/A — no Spec package; documentation amendment |
| [WS-ADR-0008](./0008-unvalidated-archive.md) | Replaces only the lint-exclusion scope | N/A — no Spec package; documentation amendment |

#### 결정의 결과

##### 영향

**Explicit Non-goals**

- Changing a validator, the registry, governance text or configuration.
- Restoring any archive check, Tombstone, Migration record or `superseded`
  state.
- Restoring an evaluation runner or recurring grading.
- Replacing any of the amended ADRs as a whole.

- **Positive**: every accepted governance decision reads true against the
  repository, and the dated clarifications in the amended ADRs point to one
  approving record.
- **Negative**: none; each owner ADR states the current clauses itself.
- **Operational**: none; the replaced clauses already had no implementing
  check.

##### 후속 조치

No follow-up work or re-review condition is recorded in this decision; the work it excludes is listed under Explicit Non-goals in 영향.

## 관계와 출처

### 관련 문서

The amendment applies only to the clauses named in the Decision. The amended
ADRs state the current clauses in their own text.

- **Requirement**: [REQ-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md)
  FR-0012, FR-0013, FR-0015, FR-0020, FR-0023, FR-0024, FR-0027, FR-0029 and
  FR-0031.
- **Architecture**: [WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md).
- **Specification**: N/A — no Spec package; the implementation already exists.
