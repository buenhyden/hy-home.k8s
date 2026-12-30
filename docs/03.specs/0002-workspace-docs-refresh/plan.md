---
title: "Workspace Documentation Refresh Implementation Plan"
version: "0.1.0"
type: "sdlc/plan"
status: "draft"
owner: "platform"
updated: "2026-12-30"
artifact_id: "SPEC-0002-PLAN-0001"
parent_ids: ["SPEC-0002"]
---

# Workspace Documentation Refresh Implementation Plan

## 문서 개요

### 목적과 독자

Platform maintainers, documentation writers, and AI agents use this plan to execute [SPEC-0002](./spec.md) in dependency order on branch `docs/workspace-refresh`.

### 책임과 적용 범위

This Plan owns work ordering, dependencies, risks, rollback, verification placement, and durable promotion mapping for [SPEC-0002](./spec.md). Execution status, observed evidence, and operator criterion decisions live in [SPEC-0002-TSK-0001](./01.tasks/tsk-0001-workspace-docs-refresh.md).

## 내용 계약

### 입력과 전제

- Parent specification: [SPEC-0002](./spec.md).
- Approved repository baseline: `main` commit `bcd0c1d4`.
- Operator scoped approval recorded on 2026-12-30 for Phase 1 execution, `AUTHOR-R013` in-place ADR revision, `DOCLIFE-R014`/`R015` disposition of `WS-ADR-0009` and `PROD-AD-0001` through `PROD-AD-0003`, and local non-destructive hook timing measurement.

### 본문과 규칙

#### Overview

##### Outcome

Deliver a fully synchronized `docs/00.workspace/` tree with five Korean + Mermaid baseline Architecture Descriptions (`WS-AD-0001` through `WS-AD-0005`), in-place updated workspace ADRs, retired `WS-ADR-0009` and `PROD-AD-0001` through `PROD-AD-0003`, slimmed `GDE-0005`, updated requirement citations (`REQ-0001`, `REQ-0002`, `REQ-0004`), aligned `docs/98.archive/` validation and Markdown-lint configuration, and recorded local hook execution times in `WS-ENV-0004`.

Excluded: Phase 2 code implementations, `REQ-0004-FR-0009`, moving `PROD-ADR-0001` through `PROD-ADR-0025`, remote branch publication, PR creation, and live cluster mutations.

##### Constraints

- Preserve all registered rule IDs (`SDLC-R*`, `AUTHOR-R*`, `DOCLIFE-R*`, `GIT-R*`, `QUAL-R*`, `SAFE-R*`, `FMT-R*`) and all `governance-named-reads` test contracts.
- Respect `REF-001` (`LINK-DURABLE-EPHEMERAL`): durable docs under `docs/00.workspace/` never link to `docs/02.architecture/`, `docs/03.specs/`, or non-README files under `docs/98.archive/`.
- Maintain 100% `REQUIREMENT-COVERAGE` across `REQ-0001` through `REQ-0004`.

###### Global Constraints

All work units inherit the constraints and invariants in [SPEC-0002 Scope and Behavior Contract](./spec.md#scope). Additional execution constraint: do not weaken any validator or test, and stop at the local commit checkpoint on `docs/workspace-refresh` before any push or Phase 2 branch work.

###### Risks and Mitigations

- **Risk**: Editing `governance-named-reads` documents breaks unit tests in `tests/`. **Mitigation**: Run `scripts/run-contract-tests.py` and `scripts/qa.py quick` after every phase and preserve all contract-tested sections/IDs. **Owner**: `platform`.
- **Risk**: Deleting `PROD-AD-0001` through `PROD-AD-0003` or `WS-ADR-0009` breaks `REQUIREMENT-COVERAGE` or incoming links. **Mitigation**: Promote all members to `WS-AD-0005` and update `REQ-0001`/`0002`/`0004` plus `02.decisions/README.md` in the same review unit, then verify with strict `validate-links-and-owners.py` and `validate-document-lifecycle.py`. **Owner**: `platform`.
- **Risk**: Changing `scripts/validation/registry.json` breaks surface routing or contract tests. **Mitigation**: Run `scripts/validate-affected-surfaces.py`, `tests/test_archive_metadata.py`, and `tests/test_validation_tooling_ownership.py`. **Owner**: `platform`.

###### Escalation

Stop and escalate to the operator if any `DOCLIFE-R015` recovery hash mismatches, if any contract test requires weakening a rule, or if a protected external action (push/PR/live mutation) becomes necessary.

#### Dependencies

##### Prerequisites

- Local validation Python venv `"$HOME/.venvs/hyhome-validation/bin/python"` available.
- Clean feature branch `docs/workspace-refresh` off `main` (`bcd0c1d4`).
- Request brief recorded for the current Antigravity session.

##### Shared Resources

- `docs/00.workspace/README.md`, `docs/00.workspace/AGENTS.md`, `docs/00.workspace/02.architecture/README.md`, and `docs/00.workspace/03.process/0001-sdlc.md` (`SDLC-R036`) are read by multiple work units; boundary edits land in `WORK-001` and `WORK-003` before final validation in `WORK-005`.

#### Work Breakdown

##### Work Units

| Work Unit | Criteria | Work | Dependencies | Task | Verification |
| --- | --- | --- | --- | --- | --- |
| WORK-001 | [AC-0001](./spec.md#criteria) | Author Korean + Mermaid `WS-AD-0001` through `WS-AD-0005`, promote `PROD-AD-0001` through `PROD-AD-0003` into `WS-AD-0005`, retire `PROD-AD-0001` through `PROD-AD-0003`, update `REQ-0001`/`0002`/`0004`, slim `GDE-0005`, and update architecture indexes | None | [SPEC-0002-TSK-0001](./01.tasks/tsk-0001-workspace-docs-refresh.md) | `CHK-PROFILES`, `CHK-LINKS`, `CHK-LIFECYCLE` |
| WORK-002 | [AC-0002](./spec.md#criteria) | Revise accepted `WS-ADR-*` records in place under `AUTHOR-R013`, retire emptied `WS-ADR-0009` with `DOCLIFE-R014`/`R015` evidence, and refresh `02.decisions/README.md` | WORK-001 | [SPEC-0002-TSK-0001](./01.tasks/tsk-0001-workspace-docs-refresh.md) | `CHK-PROFILES`, `CHK-LINKS`, `CHK-LIFECYCLE` |
| WORK-003 | [AC-0003](./spec.md#criteria) | Refresh `00.workspace/{README,AGENTS}.md` and `01.project/`, `03.process/`, `04.quality/`, `05.environment/`, `06.maintenance/` for factual accuracy, boundary alignment (`SDLC-R036`), SSOT deduplication, consistent links, and measured local hook timings in `WS-ENV-0004` | WORK-002 | [SPEC-0002-TSK-0001](./01.tasks/tsk-0001-workspace-docs-refresh.md) | `CHK-PROFILES`, `CHK-LINKS`, `CHK-LIFECYCLE` |
| WORK-004 | [AC-0004](./spec.md#criteria) | Align `docs/98.archive/` routing in `scripts/validation/registry.json` and ignore glob in `.markdownlint-cli2.yaml`, plus verify focused regression tests | WORK-003 | [SPEC-0002-TSK-0001](./01.tasks/tsk-0001-workspace-docs-refresh.md) | `CHK-ARCHIVE-ROUTE` |
| WORK-005 | [AC-0005](./spec.md#criteria) | Run full selected local validation (`validate-*`, contract suites, `scripts/qa.py quick`, `staged` pre-commit checks), record exact evidence in `SPEC-0002-TSK-0001`, create logical local commits, and report Phase 1 checkpoint | WORK-004 | [SPEC-0002-TSK-0001](./01.tasks/tsk-0001-workspace-docs-refresh.md) | `CHK-QA-LOCAL` |

| Work Unit | Outcome | Depends On | Owner | Write Scope | Acceptance | Checks |
| --- | --- | --- | --- | --- | --- | --- |
| WORK-001 | Five Korean + Mermaid baseline ADs (`WS-AD-0001` through `WS-AD-0005`) active/drafted with promoted k8s architecture, retired `PROD-AD-0001` through `PROD-AD-0003`, slimmed `GDE-0005`, and updated `REQ-0001`/`0002`/`0004` | none | platform | `docs/00.workspace/02.architecture/01.descriptions/**`, `docs/00.workspace/02.architecture/README.md`, `docs/02.architecture/01.descriptions/**`, `docs/01.requirements/0001..0004`, `docs/05.operations/01.guides/0005-local-gitops-platform.md` | AC-0001 | `CHK-PROFILES`, `CHK-LINKS`, `CHK-LIFECYCLE` |
| WORK-002 | Accepted `WS-ADR-*` records aligned in place and `WS-ADR-0009` retired with recovery proof | WORK-001 | platform | `docs/00.workspace/02.architecture/02.decisions/**` | AC-0002 | `CHK-PROFILES`, `CHK-LINKS`, `CHK-LIFECYCLE` |
| WORK-003 | Root `00.workspace` and subfolders `01.project`, `03.process`, `04.quality`, `05.environment`, `06.maintenance` refreshed, deduplicated, linked, and hook timings measured | WORK-002 | platform | `docs/00.workspace/{README,AGENTS}.md`, `docs/00.workspace/{01.project,03.process,04.quality,05.environment,06.maintenance}/**` | AC-0003 | `CHK-PROFILES`, `CHK-LINKS`, `CHK-LIFECYCLE` |
| WORK-004 | `docs/98.archive/` validation routing and markdownlint exclusion aligned with `DOCLIFE-R020` and `FMT-R012` | WORK-003 | platform | `scripts/validation/registry.json`, `.markdownlint-cli2.yaml`, `tests/**` | AC-0004 | `CHK-ARCHIVE-ROUTE` |
| WORK-005 | All selected local checks PASS, evidence recorded, logical commits created on `docs/workspace-refresh` | WORK-004 | platform | `docs/03.specs/0002-workspace-docs-refresh/**`, `docs/03.specs/README.md` | AC-0005 | `CHK-QA-LOCAL` |

###### Change and Rollback

Each work unit edits tracked repository files on branch `docs/workspace-refresh`. Rollback of any unit or the entire phase is a reversible `git checkout` or `git revert` on `docs/workspace-refresh` (or deleting the unpushed local branch), leaving `main` (`bcd0c1d4`) untouched.

##### Dependency Edges

`WORK-001` establishes the five baseline ADs and requirement coverage first; `WORK-002` updates ADRs and retires `WS-ADR-0009` referencing the updated architecture; `WORK-003` aligns all workspace policies, guides, runbooks, and indexes against those settled boundaries; `WORK-004` aligns archive validation and lint rules; `WORK-005` verifies the integrated working tree and staged index before committing.

#### Verification Plan

##### Selected Checks

Every work unit stays within `WS-AD-0001` through `WS-AD-0005`, `WS-ADR-*`, `AUTHOR-R013`, `DOCLIFE-R014`/`R015`, and `REF-001`. Phase 1 closes with repository-static evidence and local hook timing measurements without claiming hosted CI or live cluster results.

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-PROFILES | Stage 99 profile, frontmatter, heading, table, and language conformance | Changed governed Markdown files | Repository-static only | WORK-001 to WORK-005 | Strict exit 0 log |
| CHK-LINKS | Zero broken links/anchors, `REF-001` boundary, 100% `REQUIREMENT-COVERAGE` | Full repository Markdown tree | Repository-static only | WORK-001 to WORK-005 | Strict exit 0 log |
| CHK-LIFECYCLE | Valid lifecycle transitions, rule-ID stability, version rules, disposition checks | Staged index vs `main` | Repository-static only | WORK-001 to WORK-005 | Strict exit 0 log |
| CHK-ARCHIVE-ROUTE | `archive-documents` routes to `repository-quality` and direct archive children excluded from markdownlint | `scripts/validation/registry.json`, `.markdownlint-cli2.yaml`, tests | Local unit/surface tests | WORK-004, WORK-005 | Focused test exit 0 log |
| CHK-QA-LOCAL | Affected quick suites, knowledge/governance checks, and exact-index staged pre-commit checks pass | Uncommitted tree and staged index | Local trust lane only | WORK-005 | `qa.py quick` and `staged` exit 0 logs |

##### Evidence Plan

Run focused checks (`CHK-PROFILES`, `CHK-LINKS`, `CHK-LIFECYCLE`, `CHK-ARCHIVE-ROUTE`) after each work unit, run `scripts/qa.py quick` before staging, and run exact-index `staged` pre-commit validation on commit. Hosted CI runs only after operator-approved push/PR in a later step, avoiding duplicate local sweeps.

#### Promotion Map

##### Durable Owners

| Promotion ID | Target Owner | Acceptance | Evidence |
| --- | --- | --- | --- |
| PROM-001 | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md) | Baseline workspace overview and four subsystem/platform ADs (`WS-AD-0002` through `WS-AD-0005`) authored and passing strict profile and link checks | `docs/00.workspace/02.architecture/01.descriptions/0001..0005-*.md` |
| PROM-002 | [SDLC Policy](../../00.workspace/03.process/0001-sdlc.md) | `SDLC-R036` updated so `docs/00.workspace/02.architecture/01.descriptions/` includes implemented platform baseline AD alongside workspace ADs | `docs/00.workspace/03.process/0001-sdlc.md` (`SDLC-R036`) and `WS-ADR-0018` |
| PROM-003 | [GDE-0005](../../05.operations/01.guides/0005-local-gitops-platform.md) | Duplicate k8s architecture diagrams delegated to `WS-AD-0005`, keeping operator ownership map intact | `docs/05.operations/01.guides/0005-local-gitops-platform.md` |
| PROM-004 | [Document Lifecycle Policy](../../00.workspace/03.process/0003-document-lifecycle.md) | `DOCLIFE-R020`/`FMT-R012` aligned with `scripts/validation/registry.json` and `.markdownlint-cli2.yaml` | `docs/00.workspace/03.process/0003-document-lifecycle.md`, `scripts/validation/registry.json`, `.markdownlint-cli2.yaml` |

##### Consumer Updates

`docs/01.requirements/0001`, `0002`, and `0004` update their AD citations to `WS-AD-0005`; `docs/02.architecture/01.descriptions/README.md` reflects the retired temporary product ADs; `docs/00.workspace/` indexes and policies update all stale references and links.

## 적용과 확인

### 적용 방법

Execute `WORK-001` through `WORK-005` sequentially on branch `docs/workspace-refresh`, recording every observed command and verification result in [SPEC-0002-TSK-0001](./01.tasks/tsk-0001-workspace-docs-refresh.md).

### 확인 기준

All five work units report `completed` with concrete PASS evidence in `SPEC-0002-TSK-0001`, leaving only operator criterion acceptance and push/PR authorization pending at the Phase 1 checkpoint.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [SPEC-0002](./spec.md) |
| cites | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md) |
| cites | [Document Lifecycle Policy](../../00.workspace/03.process/0003-document-lifecycle.md) |

### 외부 근거

No external source is introduced; this plan relies solely on repository policies and contracts.
