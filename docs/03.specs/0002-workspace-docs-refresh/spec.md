---
title: "Workspace Documentation Refresh and Baseline Architecture Consolidation"
version: "0.1.0"
type: "sdlc/spec"
status: "draft"
owner: "platform"
updated: "2026-12-30"
artifact_id: "SPEC-0002"
---

# Workspace Documentation Refresh and Baseline Architecture Consolidation Technical Specification (Spec)

## 문서 개요

### 목적과 독자

Platform maintainers, documentation writers, and AI agents use this specification as the bounded change contract for Phase 1 of the workspace refresh: updating every subfolder under `docs/00.workspace/`, organizing baseline architecture descriptions (`WS-AD-0001` through `WS-AD-0005`, including the implemented local k3d GitOps platform), resolving duplicates, contradictions, and link drift, and aligning the `docs/98.archive/` validation and Markdown-lint configuration.

### 책임과 적용 범위

This Spec owns the change contract, scope boundary, invariants, and acceptance criteria for Phase 1. Work ordering, rollback, and durable promotion mapping live in [plan.md](./plan.md); execution state, observed validation evidence, and operator criterion decisions live in [tsk-0001-workspace-docs-refresh.md](./01.tasks/tsk-0001-workspace-docs-refresh.md).

## 내용 계약

### 입력과 전제

- Approved upstream requirements: [REQ-0001](../../01.requirements/0001-argo-rollouts-progressive-delivery.md), [REQ-0002](../../01.requirements/0002-argo-notifications-slack.md), [REQ-0003](../../01.requirements/0003-workspace-agent-governance-platform.md), and [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md).
- Operator scoped approval recorded on 2026-12-30 via `/grill-me` design confirmation (explicit operator approval), explicitly authorizing:
  - Phase 1 execution on branch `docs/workspace-refresh` up to local QA and commit checkpoint (no remote push, no PR creation, no live cluster mutation).
  - In-place revision of conflicting/stale clauses in accepted `WS-ADR-*` records under [AUTHOR-R013](../../00.workspace/03.process/0002-document-authoring.md#requirements).
  - Manual pre-disposition review and deletion of emptied `WS-ADR-0009` and temporary Stage 02 `PROD-AD-0001` through `PROD-AD-0003` after promoting their durable facts and requirement traceability to `WS-AD-0005` under [DOCLIFE-R014 and DOCLIFE-R015](../../00.workspace/03.process/0003-document-lifecycle.md#requirements).
  - Local non-destructive hook execution-time measurement for [WS-ENV-0004](../../00.workspace/05.environment/0004-hook-inventory.md).
- Repository baseline commit on `main`: `bcd0c1d4`.

### 본문과 규칙

#### Overview

##### Goal

Refresh the entire `docs/00.workspace/` tree so that every subfolder accurately reflects the current repository state, removes duplicated and conflicting prose through single-owner links, standardizes relative Markdown links, provides five structured Korean + Mermaid baseline Architecture Descriptions (`WS-AD-0001` through `WS-AD-0005` covering workspace overview, document governance, agent/provider/runtime, QA/CI/release/environment, and the implemented local k3d GitOps platform), and closes the `docs/98.archive/` validation and Markdown-lint configuration mismatch.

###### Owning Requirements

This Spec serves:
- [REQ-0003-FR-0001](../../01.requirements/0003-workspace-agent-governance-platform.md), [REQ-0003-FR-0006](../../01.requirements/0003-workspace-agent-governance-platform.md), [REQ-0003-FR-0014](../../01.requirements/0003-workspace-agent-governance-platform.md), [REQ-0003-FR-0015](../../01.requirements/0003-workspace-agent-governance-platform.md), [REQ-0003-FR-0020](../../01.requirements/0003-workspace-agent-governance-platform.md), [REQ-0003-IF-0001](../../01.requirements/0003-workspace-agent-governance-platform.md) (single owner per responsibility, profile/link integrity, disposition review, no stale claims or duplicate authority).
- [REQ-0001-FR-0001](../../01.requirements/0001-argo-rollouts-progressive-delivery.md), [REQ-0002-FR-0001](../../01.requirements/0002-argo-notifications-slack.md), [REQ-0004-FR-0001](../../01.requirements/0004-current-local-gitops-platform.md), [REQ-0004-IF-0001](../../01.requirements/0004-current-local-gitops-platform.md) (current desired-state platform architecture and active-owner traceability).

Constraining architecture and decisions:
- [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md) and active workspace ADRs under [02.decisions/README.md](../../00.workspace/02.architecture/02.decisions/README.md) (`WS-ADR-0001` through `WS-ADR-0019`, specifically `WS-ADR-0008`, `WS-ADR-0010`, `WS-ADR-0018`, and `WS-ADR-0019`).
- Boundary update: `SDLC-R036`, `WS-ADR-0018`, `docs/00.workspace/AGENTS.md`, and `docs/00.workspace/README.md` are amended in this change so `docs/00.workspace/02.architecture/01.descriptions/` holds both the workspace work-system ADs (`WS-AD-0001` through `WS-AD-0004`) and the implemented local k3d GitOps platform baseline AD (`WS-AD-0005`), while `docs/02.architecture/02.decisions/PROD-ADR-*` remain in place.

##### Consumers

- Human maintainers and reviewers reading `docs/00.workspace/`, `docs/01.requirements/`, and `docs/05.operations/01.guides/0005-local-gitops-platform.md`.
- AI agents across Claude, Codex, and Antigravity loading root and folder `AGENTS.md` instructions.
- Repository static validators (`validate-markdown-profiles.py`, `validate-links-and-owners.py`, `validate-document-lifecycle.py`, `validate-knowledge-surface.py`, `validate-agent-governance.py`, `validate-affected-surfaces.py`, `scripts/qa.py`) and contract test suites under `tests/`.

#### Scope

##### In Scope

- `docs/00.workspace/**`: root `README.md`, `AGENTS.md`, and all six subfolders (`01.project/`, `02.architecture/`, `03.process/`, `04.quality/`, `05.environment/`, `06.maintenance/`).
- Creation of `WS-AD-0002`, `WS-AD-0003`, `WS-AD-0004`, and `WS-AD-0005` under `docs/00.workspace/02.architecture/01.descriptions/` in Korean with Mermaid architecture/flow diagrams and Stage 99 tables, and unification/slimming of `WS-AD-0001` into Korean with Mermaid.
- In-place revision of conflicting/stale clauses in accepted `WS-ADR-*` records (`AUTHOR-R013`) and lifecycle deletion of emptied `WS-ADR-0009` (`DOCLIFE-R014`/`R015`).
- Promotion of durable facts and requirement traceability from `docs/02.architecture/01.descriptions/PROD-AD-0001` through `PROD-AD-0003` into `WS-AD-0005`, deletion of `PROD-AD-0001` through `PROD-AD-0003` (`DOCLIFE-R014`/`R015`/`R024`), and update of `docs/02.architecture/01.descriptions/README.md`, `docs/01.requirements/0001`, `0002`, and `0004`.
- Slimming of [GDE-0005](../../05.operations/01.guides/0005-local-gitops-platform.md) to an operator entry point and ownership map delegating baseline architecture diagrams to `WS-AD-0005`.
- Configuration fix for `docs/98.archive/` in `scripts/validation/registry.json` (routing `archive-documents` to run `ARCHIVE-METADATA` verification) and `.markdownlint-cli2.yaml` (ignoring direct children of `docs/98.archive/` except `README.md`), plus focused regression verification.
- Non-destructive local hook execution-time benchmark recorded in `WS-ENV-0004`.
- Stage 03 package tracking in `docs/03.specs/0002-workspace-docs-refresh/` and `docs/03.specs/README.md`.

##### Out of Scope

- Phase 2 implementation items (`REQ-0004-FR-0007` labeler/CODEOWNERS validator, 16 CRD offline schemas, `WS-ADR-0011` committed-range replay, `inc-2026-0001`/`inc-2026-0002`/`REQ-0001` AC04/markdownlint debt refresh, Antigravity branch prefix & subagent `tools` binding).
- `REQ-0004-FR-0009` (Terraform/Bicep offline validators; CLIs absent on host).
- Moving or retiring `docs/02.architecture/02.decisions/PROD-ADR-0001` through `PROD-ADR-0025`.
- Live cluster observations, Skill pair evaluations, SemVer release publication, remote branch publication, or PR creation.

#### Behavior Contract

##### Inputs and Outputs

- Every document under `docs/00.workspace/` conforms to its registered Stage 99 profile, frontmatter schema, required headings/tables, and `AUTHOR-R016` language contract.
- Every existing policy rule ID (`SDLC-R*`, `AUTHOR-R*`, `DOCLIFE-R*`, `GIT-R*`, `QUAL-R*`, `SAFE-R*`, `FMT-R*`) and `governance-named-reads` contract test expectation remains intact without weakening any gate or test.
- Every `REQ-0001-*`, `REQ-0002-*`, `REQ-0003-*`, and `REQ-0004-*` member ID retains active coverage in `WS-AD-0001` through `WS-AD-0005` (`REQUIREMENT-COVERAGE` PASS).
- Durable documents in `docs/00.workspace/` obey `REF-001` (`LINK-DURABLE-EPHEMERAL`): no Markdown links into `docs/02.architecture/`, `docs/03.specs/`, or non-README files in `docs/98.archive/`.
- A change touching `docs/98.archive/<file>.md` selects `repository-quality` (`ARCHIVE-METADATA`) in `scripts/validation/registry.json` while `.markdownlint-cli2.yaml` excludes non-README archived files directly under `docs/98.archive/`.

##### Failure Behavior

- If any strict profile, link/owner, lifecycle, knowledge-surface, agent-governance, affected-surface, or contract test fails, the defect is repaired at its owning document or configuration before commit; no validator or test is weakened.
- If a pre-disposition recovery proof (`git show <commit>:<path>` byte-identical check) fails for `WS-ADR-0009` or `PROD-AD-0001` through `PROD-AD-0003`, that deletion is deferred and reported immediately.
- If a local hook cannot be benchmarked safely without side effects, it is recorded explicitly with its exact boundary/reason rather than fabricated.

#### Acceptance Criteria

##### Criteria

| Criterion ID | Expected Result |
| --- | --- |
| AC-0001 | Five baseline architecture descriptions (`WS-AD-0001` through `WS-AD-0005`, Korean + Mermaid + Stage 99 tables) exist under `docs/00.workspace/02.architecture/01.descriptions/`, cover all `REQ-0001` through `REQ-0004` members, and `01.descriptions/README.md`, `02.architecture/README.md`, `00.workspace/README.md`, `00.workspace/AGENTS.md`, `SDLC-R036`, `WS-ADR-0018`, `GDE-0005`, and `REQ-0001`/`0002`/`0004` are aligned with zero duplicate architecture bodies. |
| AC-0002 | Accepted `WS-ADR-*` records are revised in place under `AUTHOR-R013` to remove factual drift and internal self-contradictions, and emptied `WS-ADR-0009` plus promoted `PROD-AD-0001` through `PROD-AD-0003` are deleted with complete `DOCLIFE-R014`/`R015` consumer and Git-history recovery evidence in the Task. |
| AC-0003 | Every subfolder under `docs/00.workspace/` (`01.project/`, `03.process/`, `04.quality/`, `05.environment/`, `06.maintenance/`) and root `00.workspace` files are refreshed for factual accuracy, SSOT link delegation, consistent relative Markdown links, and recorded local hook execution times in `WS-ENV-0004`. |
| AC-0004 | `scripts/validation/registry.json` routes `docs/98.archive/` changes to `ARCHIVE-METADATA` validation and `.markdownlint-cli2.yaml` ignores direct non-README children of `docs/98.archive/`, verified by focused tests and `validate-affected-surfaces.py`. |
| AC-0005 | All applicable strict local validators, contract test suites, `scripts/qa.py quick`, and pre-commit `staged` checks pass on branch `docs/workspace-refresh` with zero broken links, zero rule-ID regressions, and exact evidence recorded in `SPEC-0002-TSK-0001`. |

##### Verification Strategy

All checks run locally with `"$HOME/.venvs/hyhome-validation/bin/python"` on the `docs/workspace-refresh` working tree and exact Git index. Hosted CI and live cluster state remain explicitly separate and unobserved in Phase 1.

| Check ID | Guarantee | Input | Trust Boundary | Required When | Evidence |
| --- | --- | --- | --- | --- | --- |
| CHK-PROFILES | All governed Markdown files match Stage 99 profiles, frontmatter, headings, tables, and language rules | Working tree and staged index of changed docs | Repository-static only; proves no runtime behavior | Any governed Markdown change | Strict exit 0 output of `scripts/validate-markdown-profiles.py --mode strict` |
| CHK-LINKS | Zero broken links/anchors, `REF-001` boundary compliance, and 100% `REQUIREMENT-COVERAGE` | Full repository Markdown tree | Repository-static only; proves no external URL availability | Any doc, link, or requirement-trace change | Strict exit 0 output of `scripts/validate-links-and-owners.py --mode strict` |
| CHK-LIFECYCLE | Valid status edges, version rules, rule-ID preservation, and disposition integrity | Staged index vs `main` base commit | Repository-static only; manual disposition review stays in Task | Any status, version, rule-ID, or deletion change | Strict exit 0 output of `scripts/validate-document-lifecycle.py --mode strict` |
| CHK-ARCHIVE-ROUTE | `docs/98.archive/` routing selects `repository-quality` and `.markdownlint-cli2.yaml` excludes direct archive files | `scripts/validation/registry.json`, `.markdownlint-cli2.yaml`, focused tests | Local unit/surface tests only; hosted CI separate | Changes to validation registry or markdownlint config | Exit 0 of `scripts/validate-affected-surfaces.py`, `tests/test_archive_metadata.py`, `tests/test_validation_tooling_ownership.py` |
| CHK-QA-LOCAL | Affected quick suites, governance checks, and exact-index staged pre-commit checks pass | Uncommitted tree (`qa.py quick`) and staged index (`qa.py staged`) | Local workspace trust lane only; never replaces hosted CI | Before every logical commit | Exact command, exit 0, and gate summary in Task Results |

###### Normative and Evidence

- [REQ-0001](../../01.requirements/0001-argo-rollouts-progressive-delivery.md), [REQ-0002](../../01.requirements/0002-argo-notifications-slack.md), [REQ-0003](../../01.requirements/0003-workspace-agent-governance-platform.md), [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md)
- [SDLC Policy](../../00.workspace/03.process/0001-sdlc.md), [Document Authoring Policy](../../00.workspace/03.process/0002-document-authoring.md), [Document Lifecycle Policy](../../00.workspace/03.process/0003-document-lifecycle.md), [Quality Policy](../../00.workspace/04.quality/0001-quality.md), [Approval and Safety Policy](../../00.workspace/04.quality/0002-approval-and-safety.md)

###### Historical and Navigation

- [00.workspace README](../../00.workspace/README.md), [05.operations README](../../05.operations/README.md)

##### Lifecycle Traceability

| Requirement ID | Spec criterion | Architecture | Verification method |
| --- | --- | --- | --- |
| [REQ-0003-FR-0001](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0001 | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md), [WS-ADR-0018](../../00.workspace/02.architecture/02.decisions/0018-shared-vocabulary-and-workspace-ownership.md) | `CHK-LINKS`, `CHK-PROFILES`, `CHK-QA-LOCAL` |
| [REQ-0003-FR-0006](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0005 | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md), [WS-ADR-0003](../../00.workspace/02.architecture/02.decisions/0003-common-document-contract-v9.md) | `CHK-PROFILES`, `CHK-QA-LOCAL` |
| [REQ-0003-FR-0014](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md), [WS-ADR-0018](../../00.workspace/02.architecture/02.decisions/0018-shared-vocabulary-and-workspace-ownership.md) | `CHK-PROFILES`, `CHK-LINKS` |
| [REQ-0003-FR-0015](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0002 | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md), [WS-ADR-0010](../../00.workspace/02.architecture/02.decisions/0010-manual-document-disposition-review.md) | `CHK-LIFECYCLE`, `CHK-LINKS`, Task disposition evidence |
| [REQ-0003-FR-0020](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0004 | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md), [WS-ADR-0008](../../00.workspace/02.architecture/02.decisions/0008-unvalidated-archive.md), [WS-ADR-0019](../../00.workspace/02.architecture/02.decisions/0019-package-exit-and-current-namespace-identity.md) | `CHK-LIFECYCLE`, `CHK-ARCHIVE-ROUTE`, Git recovery proof |
| [REQ-0003-IF-0001](../../01.requirements/0003-workspace-agent-governance-platform.md) | AC-0003 | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md), [WS-ADR-0005](../../00.workspace/02.architecture/02.decisions/0005-agent-contract-and-resource-ownership.md) | `CHK-LINKS`, `CHK-QA-LOCAL` |
| [REQ-0001-FR-0001](../../01.requirements/0001-argo-rollouts-progressive-delivery.md) | AC-0001 | [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) | `CHK-LINKS` (`REQUIREMENT-COVERAGE`), `CHK-PROFILES` |
| [REQ-0002-FR-0001](../../01.requirements/0002-argo-notifications-slack.md) | AC-0001 | [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) | `CHK-LINKS` (`REQUIREMENT-COVERAGE`), `CHK-PROFILES` |
| [REQ-0004-FR-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0001 | [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md) | `CHK-LINKS` (`REQUIREMENT-COVERAGE`), `CHK-PROFILES` |
| [REQ-0004-IF-0001](../../01.requirements/0004-current-local-gitops-platform.md) | AC-0004 | [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md), [WS-ADR-0008](../../00.workspace/02.architecture/02.decisions/0008-unvalidated-archive.md) | `CHK-LINKS`, `CHK-ARCHIVE-ROUTE` |

## 적용과 확인

### 적용 방법

Execute the ordered work units in [plan.md](./plan.md) on branch `docs/workspace-refresh`, record exact validation outputs and disposition proofs in [tsk-0001-workspace-docs-refresh.md](./01.tasks/tsk-0001-workspace-docs-refresh.md), and stop at the Phase 1 commit checkpoint for operator review and acceptance.

### 확인 기준

Phase 1 verification is complete when all five checks (`CHK-PROFILES`, `CHK-LINKS`, `CHK-LIFECYCLE`, `CHK-ARCHIVE-ROUTE`, `CHK-QA-LOCAL`) pass locally and their exact outputs are recorded in `SPEC-0002-TSK-0001`. Operator criterion acceptance remains pending until the operator reviews the checkpoint.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| implements | [REQ-0003](../../01.requirements/0003-workspace-agent-governance-platform.md) |
| implements | [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md) |
| implements | [REQ-0001](../../01.requirements/0001-argo-rollouts-progressive-delivery.md) |
| implements | [REQ-0002](../../01.requirements/0002-argo-notifications-slack.md) |
| cites | [WS-AD-0001](../../00.workspace/02.architecture/01.descriptions/0001-workspace-agent-governance-platform.md) |

### 외부 근거

No external source is introduced by this Spec; every claim is grounded in the tracked repository files and official vendor notes already cited by the owning workspace documents.
