---
title: "Four-Layer Zero-Trust Re-Audit and Phase 2B Invariant Verification"
version: "0.1.0"
type: "reference/audit"
status: "draft"
owner: "platform"
updated: "2027-01-02"
artifact_id: "AUD-0001-m0003"
---

# Reference: Four-Layer Zero-Trust Re-Audit and Phase 2B Invariant Verification

## 문서 개요

### 목적과 독자

This Stage 90 audit member records the four-layer zero-trust re-audit of `hy-home.k8s` performed on `2027-01-02` against the Antigravity 2027.01 Full Verification and Master Edition, which re-checks every one of the 124 original items and the five invariant constraints added after `AUD-0001-m0002`. It also records the operator decisions confirmed on `2027-01-02` and the Phase 2B common-standard directive `PT-HUB-2B-K8S-20270102` received from `Project-Template`. Maintainers, `Project-Template` integrators, reviewers, and AI agents consume it as dated evidence.

### 책임과 적용 범위

This member owns only the observed repository state, the executed local checks, and the dated classification of findings. It supersedes the recommendations in `AUD-0001-m0002` that proposed adding a `GEMINI.md` wrapper and a `.agent/` directory, because those conflict with the confirmed three-directory and two-instruction-file invariant. It never defines active policy or approval authority; canonical owners under `docs/00.workspace/` and `.agents/` keep that authority.

## 내용 계약

### 입력과 전제

- Re-audit baseline: branch `antigravity/wave1-k8s-fixes` at `8f0027ef6` (clean tree, Phase 2A complete and acknowledged by `Project-Template`).
- Specification inputs: the Antigravity 2027.01 Full Verification and Master Edition and its completeness reference, read read-only from an external staging directory and never copied into the repository.
- Operator decisions confirmed on `2027-01-02`: weekly request-codification cadence, migration and deletion of the untracked `CLAUDE.local.md`, folding `.codex/CODEX.md` into `AGENTS.md`, and adoption of Guarded Autonomous Merge.
- Hub directive: `PT-HUB-2B-K8S-20270102` (`hub_stack_head: f32ecfe27`, `schema_version: 2027.01.3`).

### 본문과 규칙

#### Scope

##### Subject

This assessment re-verifies the `hy-home.k8s` governance and harness surface along four layers for every original item (Workspace Common 1-3, AI Agent 1-67, CI/CD 1-6, QA and Testing 1-4, Development and SDLC 1-5, Policy 1-3, Documentation 1-18, and all constraints) and for the five invariants: the three-directory and two-file limit, high-autonomy Git operations with a three-class security and delete control, native-language implementation, periodic request-to-harness codification, and the 2027.01.01 four-tier model lineup with resilient `herdr` delivery.

###### Reference Type

This document is a dated Spoke repository re-audit (`reference/audit`, `AUD-0001-m0003`) that complements `AUD-0001-m0001` and `AUD-0001-m0002` and drives Phase 2B implementation in `hy-home.k8s`.

###### Authority Boundary

This record can establish repository-static inspection, local command results, and the operator decisions quoted above. It cannot establish hosted GitHub Actions results, live k3d or Argo CD or OpenBao state, or raw secret values; those remain `NOT_RUN`.

##### Read Coverage

The re-audit inspected the repository root, `.agents/`, `.claude/`, `.codex/`, `docs/`, `scripts/`, `tests/`, `gitops/`, `infrastructure/`, `policy/`, and the local runtime directories on `2027-01-02`. Secret files were not read.

###### Criteria and Inspected Surface

| Criterion | In-scope surface |
| --- | --- |
| Layer 1: audit completeness against all original and added items | `AUD-0001-m0001`, `AUD-0001-m0002`, the external specification checklist |
| Layer 2: audit depth, no abbreviation, no conflict | `AUD-0001-m0002` recommendations, `docs/00.workspace/03.process/0004-git.md`, `docs/00.workspace/04.quality/0002-approval-and-safety.md` |
| Layer 3: implementation completeness | `scripts/verify-fast.sh`, `.agents/config/`, `.agents/skills/`, `.claude/`, `.codex/`, root gateways, `.gitignore` |
| Layer 4: native-language fidelity, zero legacy residue, live execution | forbidden legacy paths, `scripts/` runtime inventory, `bash scripts/verify-fast.sh` |

###### Sources

- Repository snapshot `antigravity/wave1-k8s-fixes` at `8f0027ef6` (observed `2027-01-02`).
- Local probes on `2027-01-02`: forbidden-path scan, gateway file scan, `herdr status`, and `bash scripts/verify-fast.sh`.

#### Findings

Phase 2A removed the largest bloat, but the five new invariants expose five gaps. Forbidden legacy directories and files (`.agent/`, `.gemini/`, `.cursor/`, `.windsurf/`, `.workspace/`, `.workspace-test/`, top-level `docs/02.architecture/`, `GEMINI.md`, `AGENTS.override.md`, root `CODEX.md`) are absent, yet two non-allowed instruction files remain and no executable gate prevents regression. Approval policy still requires per-request operator approval for every push, pull request, and merge. No periodic codification pipeline, no 2027.01.01 routing manifest, and no secret-scan allowlist exist.

##### Evidence

| Observation | Source and input | Result |
| --- | --- | --- |
| Forbidden legacy directories and files | path scan of `.agent`, `.gemini`, `.cursor`, `.windsurf`, `.workspace`, `.workspace-test`, `docs/02.architecture`, `GEMINI.md`, `AGENTS.override.md`, root `CODEX.md` | All absent |
| Non-allowed instruction files | gateway scan | `CLAUDE.local.md` (untracked, two personal notes) and `.codex/CODEX.md` (tracked, read by root `AGENTS.md`) present |
| Legacy-path regression gate | `scripts/verify-fast.sh` at `8f0027ef6` | Missing |
| Approval model for push, pull request, and merge | `GIT-R006`, `GIT-R011`, `SAFE-R004` | Per-request operator approval, conflicting with the confirmed Guarded Autonomous Merge |
| Periodic request codification | `.agents/skills/`, `.agents/config/`, `.github/workflows/` | Missing |
| 2027.01.01 routing manifest and profile | `.agents/config/` | `workspace-profile.yaml` and `harness-routing.json` missing |
| Native fast gate | `bash scripts/verify-fast.sh` on the host | PASS (`6/6` gates, `4s`) |
| Foreign runtime footprint | `scripts/` and `tests/` inventory | `62` Python scripts and `107` Python tests remain under HUB RULING-05 until a lightweight validator arrives |

##### Conflicts and Gaps

| Finding ID | Requirement | Evidence | Classification | Action | Owner | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| AUD-0001-M3-F01 | Three directories and two instruction files only | `AUD-0001-m0002` advised adding `GEMINI.md` and `.agent/` | conflict | Supersede that advice in this member | platform | This member is indexed in the pack README |
| AUD-0001-M3-F02 | Non-allowed instruction files removed | `CLAUDE.local.md` and `.codex/CODEX.md` present | gap | Migrate the two notes, delete `CLAUDE.local.md`, fold `.codex/CODEX.md` into `AGENTS.md` | platform | Both files absent and validators pass |
| AUD-0001-M3-F03 | Executable regression gate for legacy paths | No exit-2 check in `scripts/verify-fast.sh` | gap | Add a forbidden-path gate that exits `2` | platform | Negative test returns exit `2` |
| AUD-0001-M3-F04 | High-autonomy Git operations with guarded merge | Per-request approval in `GIT-R006`, `GIT-R011`, `SAFE-R004` | conflict | Codify the three-class matrix and a four-condition merge guard | platform | Policy updated and guard script passes its checks |
| AUD-0001-M3-F05 | Weekly codification, routing manifest, and secret allowlist | Missing from `.agents/` | gap | Add `workspace-profile.yaml`, `harness-routing.json`, `secret-scan-allowlist.json`, and the codification skill | platform | Files validated and skills registered |
| AUD-0001-M3-F06 | Remaining Phase 2B structural items | Local skill overlay, pure-English `.agents/`, atomic task template, full runtime split | gap | Implement in follow-up Phase 2B commits | platform | Tracked in the completion report to `Project-Template` |

| Finding ID | Finding or gap | Fact or hypothesis | Severity |
| --- | --- | --- | --- |
| AUD-0001-M3-F01 | Earlier audit advice contradicted the two-file invariant | observed fact | medium |
| AUD-0001-M3-F02 | Two non-allowed instruction files remained | observed fact | medium |
| AUD-0001-M3-F03 | No executable guard against legacy path regression | observed fact | high |
| AUD-0001-M3-F04 | Approval policy blocked confirmed Guarded Autonomous Merge | observed fact | high |
| AUD-0001-M3-F05 | Codification cadence, routing manifest, and allowlist absent | observed fact | high |
| AUD-0001-M3-F06 | Structural Phase 2B items still open | observed fact | medium |

#### Actions

##### Owners

| Remediation | Owner | Due or decision date |
| --- | --- | --- |
| Resolve `AUD-0001-M3-F01` to `AUD-0001-M3-F05` in Phase 2B commits on `antigravity/wave1-k8s-fixes` | platform | `2027-01-02` |
| Complete `AUD-0001-M3-F06` structural items | platform | follow-up Phase 2B commits |
| Push, pull request, and merge under Guarded Autonomous Merge once hosted CI is observable | platform | after the merge guard is committed |

##### Acceptance Conditions

This member is accepted when it and the updated pack README pass the strict Markdown profile, link, and lifecycle checks and the active commit hooks. Each finding closes only when its named file change is committed and `bash scripts/verify-fast.sh` passes.

###### Review and Freshness

Refresh this pack with a new member after the remaining Phase 2B structural items land or when `Project-Template` issues a new directive. Current truth stays with the canonical policy, configuration, and script owners.

## 적용과 확인

### 적용 방법

Use this member as the acceptance checklist for Phase 2B in `hy-home.k8s` and as the evidence source for the Phase 2B completion report to `Project-Template`.

### 확인 기준

Validate with `scripts/validate-markdown-profiles.py --root . --mode strict`, `scripts/validate-links-and-owners.py --root . --mode strict`, `scripts/validate-document-lifecycle.py --root . --mode strict`, and `bash scripts/verify-fast.sh`.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| cites | [AUD-0001 Pack README](./README.md) |
| cites | [AUD-0001-m0001](./m0001-workspace-audit-and-wave1-remediation.md) |
| cites | [AUD-0001-m0002](./m0002-complete-124-item-native-harness-audit.md) |
| cites | [WS-PRC-0004 Git Policy](../../../00.workspace/03.process/0004-git.md) |
| cites | [WS-QUA-0002 Approval and Safety Policy](../../../00.workspace/04.quality/0002-approval-and-safety.md) |

- [Reference Maintenance Runbook](../../../00.workspace/06.maintenance/0001-reference-maintenance-runbook.md)

### 외부 근거

No external web document was adopted directly. Findings derive from tracked files, local command results, and the operator and Hub decisions quoted above.
