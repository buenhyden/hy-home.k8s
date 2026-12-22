---
title: "Agent and Document Governance Architecture Description (AD)"
version: "5.0.3"
type: "workspace/architecture-description"
status: "active"
owner: "platform"
updated: "2026-12-22"
artifact_id: "WS-AD-0001"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# Agent and Document Governance Architecture Description (AD)

## 문서 개요

### 목적과 독자

This architecture description lets architects, GitOps implementers, and reviewers inspect the structural boundary for Agent and Document Governance Architecture Description (AD). The actual components and flow are under [Structure](#structure) and [Runtime Behavior](#runtime-behavior).

### 책임과 적용 범위

platform maintains the current architecture description. The owned and excluded system boundary is stated in [System Boundary](#system-boundary); constraints remain in [Constraints](#constraints).

## 내용 계약

### 입력과 전제

Inputs and assumptions remain in the cited upstream requirements, boundaries, and payload sections.

### 본문과 규칙

#### 이해관계자와 관심사

**Decisions**

- **Current decision**: [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md)
- **Local QA and release decision**: [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md)
- **Current-state amendment**: [WS-ADR-0009](../02.decisions/0009-governance-decision-current-state-amendment.md) replaces the governance ADR clauses that no longer match the repository
- **Accepted manual disposition amendment**: [WS-ADR-0010](../02.decisions/0010-manual-document-disposition-review.md) qualifies the no-proof disposition and unconditional Git-recovery clauses and records the bounded local first-record approval exception; the acceptance record predates the 2026-12-12 history reset, which kept no recovery copy; there is no current Spec package
- **Accepted package exit shape amendment**: [WS-ADR-0011](../02.decisions/0011-package-exit-shape-check.md) narrows only WS-ADR-0010 Decision 6: in `staged` mode the lifecycle validator refuses a Stage 03 package exit in the wrong shape (`LIFECYCLE-PACKAGE-EXIT`), while recovery proof, holds, consumers and authority stay manual
- **Work residue ledger amendment**: [WS-ADR-0014](../02.decisions/0014-work-residue-ledger-amendment.md) narrows the no-ledger clauses of WS-ADR-0002, WS-ADR-0004, WS-ADR-0005 and WS-ADR-0006 to no competing progress ledger of execution state; the work residue ledger holds residue only
- **Accepted affected PR validation amendment**: [WS-ADR-0017](../02.decisions/0017-affected-pr-gitops-validation.md) amends only WS-ADR-0006's hosted validation clause: the required `style-pr` job reports the selected style, CI lock and static GitOps identity checks of the cumulative PR change as one fail-closed aggregate; the operator accepted it on 2026-11-18
- **Accepted package exit and identity amendment**: [WS-ADR-0019](../02.decisions/0019-package-exit-and-current-namespace-identity.md) amends only the lineage clauses it names in WS-ADR-0010 and WS-ADR-0011, and the same lineage-summary wording in WS-ADR-0001, WS-ADR-0002 and WS-ADR-0009: a finished Stage 03 package exits without an Archived Lineage entry or recovery proof, a new identifier is checked against the current namespace, and the Archived Lineage tables were removed at P17, which finished on 2026-12-12
- **Historical decisions**: [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md); ADRs removed before the 2026-12-12 history reset have no recovery copy

**Requirement Mapping**

- **Requirement Package**: [REQ-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md)

**Adoption Boundaries**

- **Local QA and release implementation**: `scripts/qa.py` and `scripts/release.py`
- **Manual disposition and approval reader**: The existing validator and tests own them; they add no new decision authority.

The retired providers, fixed retry counts, synthetic runtime records, and
separate agent CI topology of earlier descriptions are not current contracts.

**Architecture responsibility transfer**

| Original description | Retained current responsibility | Consumer transfer |
| --- | --- | --- |
| A former description of the document machine owner | This AD: document machine owner, form parity, purpose-specific README, affected routing, CI/security and review boundaries | REQ-0003 member-ID map; terminal ADRs retain original decision citations |
| A former description of lifecycle and profile evidence | This AD: lifecycle/profile evidence, legal recovery, package-local lineage, Reference/scratch and non-promotable evidence | REQ-0003 member-ID map; original follow-up and supersession chronology unchanged |
| A former description of authority planes and identity | This AD: authority planes, stable identity, current taxonomy, validator ownership, consumer-zero and lifecycle/body separation | REQ-0003; Spec history from before the 2026-12-12 history reset has no recovery copy |
| A former description of the shared assurance boundary | This AD: validation routing, CI/QA, approval and direct negative tests; PROD-AD-0003 retains platform-specific design | REQ-0003/0004 explicit member transfer |

The replacement record and this responsibility table express semantic succession, not a new claim that historical
ADRs originally served this AD. Superseded ADR bodies are deleted (WS-ADR-0019).
The existing requirement IDs retain their identity. WS-ADR-0006 owns the selected local QA and release transition; predecessor decisions remain
historical evidence rather than parallel operating instructions.

##### Lifecycle Traceability

| Upstream requirement | Quality attribute or boundary | ADR / Spec |
| --- | --- | --- |
| [REQ-0003-FR-0001](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Agent Registry, common governance prose, and Stage 99 document-contract authority planes | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0002](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Thin provider projections with native syntax isolated from shared policy | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |
| [REQ-0003-FR-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Skill-source provenance and unavailable-capability boundary | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| [REQ-0003-FR-0004](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Package-local scope and approval handoff into domain owners | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0007](../02.decisions/0007-single-main-trunk-branch-strategy.md) |
| [REQ-0003-FR-0005](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Task-owned durable evidence and ignored transient checkpoint separation | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0006](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Repository form owner separated from external reference formats | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0003](../02.decisions/0003-common-document-contract-v9.md) |
| [REQ-0003-FR-0007](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Common governance approval gates around secret, external, and live execution | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |
| [REQ-0003-FR-0008](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Registry-derived provider projection admission | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-FR-0009](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Static provider metadata versus authenticated runtime evidence | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-FR-0010](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Agent Registry ownership of permission, stop and handoff semantics | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0002](../02.decisions/0002-current-corpus-retention-and-validation-ownership.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |
| [REQ-0003-FR-0011](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Loop contract as bounded retry, no-progress and resume owner | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-FR-0012](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Stage 99 machine contract versus common governance authoring policy, including the bounded local first-record approval extension | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0002](../02.decisions/0002-current-corpus-retention-and-validation-ownership.md), [WS-ADR-0003](../02.decisions/0003-common-document-contract-v9.md), [WS-ADR-0010](../02.decisions/0010-manual-document-disposition-review.md) |
| [REQ-0003-FR-0013](../../../01.requirements/0003-workspace-agent-governance-platform.md) | One form route per document profile with schema/template parity | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0003](../02.decisions/0003-common-document-contract-v9.md) |
| [REQ-0003-FR-0014](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Stage-specific purpose boundaries and no parallel Release family | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0003](../02.decisions/0003-common-document-contract-v9.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |
| [REQ-0003-FR-0015](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Consumer succession and accepted manual pre-disposition review; evidence of packages completed after the 2026-12-12 history reset is held by Git history; no current Spec package | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0002](../02.decisions/0002-current-corpus-retention-and-validation-ownership.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0010](../02.decisions/0010-manual-document-disposition-review.md) |
| [REQ-0003-FR-0016](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Local Registry dispatch, proportional selection and independent failure meanings | [WS-ADR-0002](../02.decisions/0002-current-corpus-retention-and-validation-ownership.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0017](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Local QA, hosted metadata and the hosted PR aggregate of selected style and affected purpose checks use separate evidence; the aggregate binds the exact PR merge and both parents, retains reviewed-base style configuration and runs candidate purpose regressions with a read-only token. | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md), [WS-ADR-0017](../02.decisions/0017-affected-pr-gitops-validation.md) |
| [REQ-0003-FR-0018](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Exact-index delivery, no repeated identical leaf, and risk-based review routing | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md), [WS-ADR-0007](../02.decisions/0007-single-main-trunk-branch-strategy.md) |
| [REQ-0003-FR-0019](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Package-local sequencing with unchanged historical program lineage | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0014](../02.decisions/0014-work-residue-ledger-amendment.md) |
| [REQ-0003-FR-0020](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Ordinary manual hold, authority and exact-source recovery checks. The final removal scope was executed at P17 on 2026-12-12. | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0002](../02.decisions/0002-current-corpus-retention-and-validation-ownership.md), [WS-ADR-0008](../02.decisions/0008-unvalidated-archive.md), [WS-ADR-0010](../02.decisions/0010-manual-document-disposition-review.md), [WS-ADR-0019](../02.decisions/0019-package-exit-and-current-namespace-identity.md) |
| [REQ-0003-FR-0021](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Reference provenance separated from current execution authority | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |
| [REQ-0003-FR-0022](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Ignored checkpoint state and the shared memory store versus Task-owned durable execution evidence | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0014](../02.decisions/0014-work-residue-ledger-amendment.md) |
| [REQ-0003-FR-0023](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Profile-owned stable identity and source-preserving migration mapping | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0003](../02.decisions/0003-common-document-contract-v9.md), [WS-ADR-0019](../02.decisions/0019-package-exit-and-current-namespace-identity.md) |
| [REQ-0003-FR-0024](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Consumer-zero removal of compatibility surfaces after semantic transfer | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0002](../02.decisions/0002-current-corpus-retention-and-validation-ownership.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0025](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Current Agent Registry and common governance risk, trust, and approval owners | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-FR-0026](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Separate repository-static, provider-runtime, hosted-CI and live evidence | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0027](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Lifecycle edges separated from ordinary body edits; first-record approval fails closed without same-package reviewed-byte receipt context | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md), [WS-ADR-0010](../02.decisions/0010-manual-document-disposition-review.md) |
| [REQ-0003-FR-0028](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Direct negative fixtures with explicit tool-failure and fallback diagnostics | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |
| [REQ-0003-FR-0029](../../../01.requirements/0003-workspace-agent-governance-platform.md) | One SemVer tag and GitHub Release producer prepared from a reviewed main release-preparation PR | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0030](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Retirement of CI/QA scripts, tests and `.github/` surfaces only after consumer and coverage transfer | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0031](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Paired Skill observations and one aggregate owner, with Stage 99 form and separate runtime authority | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0032](../../../01.requirements/0003-workspace-agent-governance-platform.md) | One vocabulary owns term meanings with stable IDs; the common and local ownership split | [WS-ADR-0012](../02.decisions/0012-repository-vocabulary-in-knowledge-surface.md), [WS-ADR-0018](../02.decisions/0018-shared-vocabulary-and-workspace-ownership.md) |
| [REQ-0003-NFR-0001](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Registry-derived admission rather than a frozen role/provider census | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-NFR-0002](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Exact-input local validation, budget preflight and bounded reuse | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-NFR-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Primary-source traceability with repository conventions labeled separately | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-NFR-0004](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Explicit baseline-failure and environment-limit reporting | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-IF-0001](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Atomic owner/consumer migration with single-write links and a derived reverse view | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-IF-0002](../../../01.requirements/0003-workspace-agent-governance-platform.md) | External catalog provenance without policy or permission authority | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| N/A — [Acceptance criterion 01](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | Owner graph consistency | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 02](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | Single-write lifecycle chain with a derived reverse view | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 03](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | Gateway/evidence-class separation | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 04](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | Repository static gate | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 05](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | Template form authority | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 06](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | Registry-derived role/provider parity | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| N/A — [Acceptance criterion 07](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | Admitted-provider independent canary classification and readiness evidence | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| N/A — [Acceptance criterion 08](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | Contract/schema/provider parity | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 09](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | Recovery fixture and safe resume | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 10](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | Eval/model-fitness evidence | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 11](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | Selected local validation with separate remote observations | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| N/A — [Acceptance criterion 12](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | Zero stale legacy/orphan reference | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| N/A — [Acceptance criterion 13](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | Main release-preparation PR with one SemVer tag/Release producer | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| N/A — [Acceptance criterion 14](../../../01.requirements/0003-workspace-agent-governance-platform.md) remains package-owned | No proven one-off or duplicate script, test or `.github/` execution after consumer succession | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |

#### 제어 평면 및 시스템 경계

<a id="system-boundary"></a>

**System Boundary**

- Common governance owns the meaning of common policy, roles, and skills, and role metadata.
- Stage 99 owns document profiles and forms and defines neither role permissions nor execution success.
- The execution registry and scripts own check selection, execution limits, and failure handling.
- The repository does not own provider accounts, authentication, model access, or global installs. External accounts,
  credentials, provider capabilities, and the live runtime are not implementation evidence for this document.
- GitOps desired state, Kubernetes policy, and external service interfaces stay in their existing domains.
- No separate governance registry, per-provider policy fork, Release family, or shared progress ledger is created; the work residue ledger of [WS-ADR-0014](../02.decisions/0014-work-residue-ledger-amendment.md) holds residue only and is not one.
- The manual disposition policy and bounded first-record Spec/Plan approval
  are owned by the lifecycle policy and accepted WS-ADR-0010.

**Purpose and Readers**

This Architecture describes the current owner boundaries of agent, document, validation, and execution evidence.
[WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) owns the common governance design. The earlier
Spec packages are deleted.

The selected local delivery design is recorded in
[WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md);
That decision replaces
recurring hosted QA and per-main-push tagging with local validation and explicit
SemVer releases. The implementation is `scripts/qa.py` and `scripts/release.py`; earlier
cutover evidence does not establish completion of other changes.

This document owns ownership boundaries, flows, evidence classes, and quality attributes. Machine routes, schemas, state enums,
the role roster, validator argv, and task state are referenced at their canonical owners below and not copied.
The manifests under `gitops/` own the desired state and the platform interfaces, and Stage 05 owns the durable product facts; PROD-AD-0003 (Current Local GitOps Platform) is temporary design.
The existence of a file does not prove the installed runtime's discovery or permission enforcement, nor hosted CI success;
actual validation state is confirmed in the relevant Task.

**Context**

<a id="consumer-and-validation-flow"></a>

**Consumer and validation flow**

1. A task sets its scope, role, skill, and approval boundaries in common governance and links to a package-local Plan/Task.
2. The current domain owner and registries select the change's profile, affected paths, and required local lanes; actual tools, resources and execution authority are resolved before implementation without a business/session deadline gate.
3. Each validator checks its independent contract and records its result, fallback, and limits under the matching evidence class.
4. The reviewer confirms consumer succession and negative fixtures and validates a stable staged snapshot.
5. The Task records commands, results, and unfinished owners. No external execution happens without separate approval and observation.

The aggregate selects the Registry's applicable local checks rather than owning
another copy of argv or policy. Ordinary document content selects profile,
relationship, link and state checks. Implementation regressions follow changes
to their responsible implementation or declared inputs. A global QA-contract
change or explicit bounded audit selects named affected purpose and unit checks;
the long full/ci sweep and blanket unit discovery are retired from completion.
Distinct document, platform and
security rules retain their failure meanings when their orchestration is shared.

<a id="constraints"></a>

**Constraints**

No constraint is recorded separately in this description; the boundaries and non-goals it states are under [System Boundary](#system-boundary).

#### 구성 요소와 인터페이스

<a id="structure"></a>

**Building Blocks**

| Component | Canonical owner | Responsibility |
| --- | --- | --- |
| Entry | Root `AGENTS.md` and `CLAUDE.md` | Explicitly select common policy and relevant procedures |
| Workspace policy (W) | `docs/00.workspace/` (`03.process/`, `04.quality/`) | SDLC, document, Git, quality, formatting and approval meaning shared by people and agents |
| Agent policy (A) | `.agents/governance/` | Agent execution, context and memory, model selection, and the agent halves of approval and Git (SAFE-R011, SAFE-R012, SAFE-R017 to SAFE-R019, GIT-R011 to GIT-R013) |
| Common vocabulary | `.agents/knowledge/glossary.md` | Shared meanings with stable TERM IDs, scope and consumer/policy-owner links; rules stay in their policies |
| Local vocabulary | `docs/00.workspace/01.project/0001-glossary.md` | Kubernetes/GitOps meanings scoped to this workspace and links to common definitions |
| Workspace environment | [Environment preparation](../../05.environment/README.md) | Reproducible tool and validation preparation, linking actual lock, sandbox and resource owners without claiming runtime evidence |
| Role metadata | `.agents/roles/registry.json` and adjacent schema | Stable IDs, neutral permission classes, handoffs, skills and provider binding paths |
| Role bodies and procedures | `.agents/roles/` and `.agents/skills/` | Neutral responsibilities and reusable work steps |
| Provider contract | `.claude/provider.md`, `.codex/provider.md` and `.agents/providers/antigravity/provider.md` | Supported native syntax, loading route, and evidence limits for the three supported providers (Claude, Codex, Antigravity) |
| Native adapters | `.claude/bindings.json`, `.codex/bindings.json`, `.agents/providers/antigravity/bindings.json` and their projections | Provider-specific values and explicit common references; projections are checked consumers, not generators |
| QA execution | `scripts/qa.py`, validation registry and bounded runner | Profile selection, one execution per gate/input, fail-closed results |
| Release production | `scripts/release.py`, `.cz.toml`, `cliff.toml` and main `CHANGELOG.md` | Local preparation and one SemVer tag/Release producer; publication remains an authorized external operation |
| Change evidence | Stage 03 Task and Git | Actual commands, scope, failures, limitations and handoff |
| Skill comparison evidence | `.agents/evaluations/` | Actual task, paired raw outputs, scoped score and one aggregate results owner; no recurring grader or runtime authority |

The tracked Claude configuration routes common `SKILL.md` packages through one
relative link per skill. The tracked Codex configuration uses `.agents/skills/`, as Antigravity does.
Claude and Codex configure explicit invocation natively; for Antigravity it is repository policy. Runtime discovery and enforcement need an
authenticated provider observation. Root instructions also require reading the selected role
and its common procedures. No provider generator or compatibility skill copy
is needed. A native hook is registered only for an actual supported event;
routine tool completion does not invoke whole-repository QA. WS-ADR-0004 owns the
current authority location and carries forward the QA and CD boundary
its deleted predecessors decided.

[WS-ADR-0018](../02.decisions/0018-shared-vocabulary-and-workspace-ownership.md)
records the common/local vocabulary and environment ownership correction under
the current authorization. It retains the workspace/product subject
split and the W/A policy split. The decision is accepted; the Task records
implementation and verification separately from the decision acceptance.

**Authority planes**

| Plane | Canonical owner | Consumers and limits |
| --- | --- | --- |
| Agent role/skill machine truth | [Common governance role registry](../../../../.agents/roles/registry.json) and adjacent schema | Neutral IDs, classes, handoffs, skills and provider binding paths; no concrete native value authored here |
| Provider-native binding | [Claude bindings](../../../../.claude/bindings.json), [Codex bindings](../../../../.codex/bindings.json) and [Antigravity bindings](../../../../.agents/providers/antigravity/bindings.json) | One concrete model/effort/scope/skill table per provider; checked role projections consume it under independent neutral permission ceilings, while discovery and runtime enforcement remain separate evidence |
| Workspace policy | [Workspace stage](../../README.md) | SDLC, document authoring and lifecycle, Git, quality, formatting, approval and safety (W layer, SDLC-R036); each rule ID has one owner, and a split code lists its rule IDs per policy in the Stage 99 `policy_rule_ids` records |
| Agent execution policy | [Common governance](../../../../.agents/README.md) | Root/provider gateways, role responsibilities, agent execution, context, model selection and the agent halves of approval and Git; copying the machine schema is forbidden |
| Document machine contract and forms | [Stage 99 Registry](../../../99.templates/registry.json) and [forms](../../../99.templates/README.md) | Profile, route, metadata, identity, lifecycle, and template consumers |
| Validation dispatch | [Validation Registry](../../../../scripts/validation/registry.json) | Local affected-path, lane, and argv; each validator keeps its own failure meaning |
| Execution | Stage 03 | Package-local Spec/Plan/Tasks; state, order, and validation evidence are not copied into a central roster, except residue pointers held in the work residue ledger |
| Skill evaluation evidence | [Evaluation router](../../../../.agents/evaluations/README.md) | Same-task noSkill/withSkill observations and their scoring; evidence form belongs to Stage 99, Skill membership and runtime contracts remain with their existing owners |
| Operations and reference | [Stage 05](../../../05.operations/README.md), [Stage 90](../../../90.references/README.md) | Operating procedures kept apart from observed evidence; a Reference does not substitute for approval or current policy |
| Historical recovery | Reachable Git, the owning Task and profile-specific lineage owners | The [accepted manual-review decision](../02.decisions/0010-manual-document-disposition-review.md) keeps evidence in every owning Task and existing profile relationships; [WS-ADR-0019](../02.decisions/0019-package-exit-and-current-namespace-identity.md) retired Archived Lineage, which P17 removed on 2026-12-12, for other types; [Stage 98](../../../98.archive/README.md) remains unvalidated history under WS-ADR-0008 and is not current authority or a reactivation path |

The number of roles and surfaces is derived from the common governance registry. Claude, Codex and Antigravity are the three supported providers, with the runtime provider ID `antigravity`; a Gemini model name is separate metadata and does not make the provider `gemini`. Gemini CLI is a different product and is not a target, and local adapters are not supported. Antigravity's tracked native surface is `.agents/hooks.json`, `.agents/agents/` and its [provider note](../../../../.agents/providers/antigravity/provider.md), which also records what was observed. `.agents/roles/` owns the current machine truth of common roles and skills,
`docs/00.workspace/` owns the workspace policy and `.agents/governance/` the agent execution policy. The current provider projection files are repository-static configuration,
not evidence of an observed authenticated discovery or run.

**Interfaces**

Role metadata references canonical role bodies, skill IDs and provider binding
paths; it does not copy native values or policy prose. Each provider binding
table owns its native model, effort, skill and scope mapping; checked role
projections retain the supported client format. Independent neutral class
ceilings reject a coordinated table/projection permission widening. Static
metadata validation cannot prove account availability, native permission
enforcement or authenticated execution.

QA profiles contain gate IDs. The execution registry alone owns commands and
selection configuration; the runner owns bounded process handling. Quick checks
working-tree changes and staged validation checks the real index in an isolated
snapshot. Named purpose gates and focused units check only their declared
scope. The retired local full/ci sweep is not a completion profile or proof of
hosted execution.
Snapshot preparation keeps the user's index and working files unchanged.

Evidence reuse requires identical declared bytes, configuration, tool identity,
scope, mode, trust and relevant base/history. An index, working tree and merged
tree are not interchangeable merely because their path lists match. A changed
input invalidates its dependent result. Within a run, parsing and Git reads may
be shared without merging independent failure meanings or persisting a second
source of document state.

Retirement of a past cutover's fixed census and completion proof transfers any unique ongoing protection
before removing its caller, registration and dedicated helper, fixture or test. Historical facts remain in Git alone. Active policy, provider loading, and command selection do not consume a retired proposal as
current authority. Test fixtures are bounded synthetic inputs, never production
configuration or runtime admission evidence.

**State, identity and evidence**

The common governance registry owns role/skill identity, Stage 99 owns document identity/profile/state, and the
Validation Registry owns lanes and argv. A body change to an ordinary current document is judged by semantic/profile and link
validation, and an ordinary body is not fixed with a permanent SHA pin. The lifecycle validator judges
Registry-classified profiles, states, and allowed edges.

The local first-record approval extension in the
[Stage 99 Registry](../../../99.templates/registry.json), described by
[WS-ADR-0010](../02.decisions/0010-manual-document-disposition-review.md), retains
`draft` as the ordinary initial state of a Spec or Plan. Only a new Spec/Plan
pair in the same package can be admitted as `approved` through contextual
validation of the owning Task's actual batch-review and user-approval receipt.
The existing lifecycle reader verifies the pair's identity and relationships,
reviewed byte hashes, approval and review references, scope, and recorded
validity/revocation checks. The receipt's exact format stays with
the current [document lifecycle policy](../../03.process/0003-document-lifecycle.md),
Stage 99 Registry and lifecycle reader. A standalone comparison without that context, or an
incomplete or mismatched receipt, remains a creation failure.

This machine check validates recorded structure and candidate bytes; the
trusted approval route owns verification of the actual user and authorization.
The exception neither turns past authoring into retroactive execution
authority nor changes Task PASS/completion, criterion acceptance, ADR
acceptance, protected operations or the shared-contract edition.

Risk, tool/data trust, oversight, stop, approval, trace, evaluation, and provenance link to
the current Registry and common governance responsibilities. The past `agentSystems`/`evidenceOwnerPolicies`
proposal is not claimed as an implemented parallel contract. A static declaration of high-risk execution or runtime
enforcement is not evidence of successful execution or policy enforcement.

**Terminal disposition and historical lineage**

Before a disposition, source → current semantic owner → every current consumer
is proven. [WS-ADR-0010](../02.decisions/0010-manual-document-disposition-review.md)
records the accepted manual-review amendment. Its canonical
procedure belongs to [document lifecycle](../../03.process/0003-document-lifecycle.md):
review current and historical consumers, preservation needs, holds and valid
disposition authority; Git-only removal also needs a reachable exact
source and temporary recovery with byte comparison. The Task owns those
findings and any disposition deferral. Until an unmet condition is resolved,
the source remains in place without regaining current authority. Candidate
implementation, acceptance and a later actual disposition remain distinct.

A path move is not a disposition. On 2026-11-19 the Q07 path cutover moved
the W policies, the glossary, this description, WS-ADR-0012, the CI/CD QA reference guide (WS-QUA-0004), WS-MNT-0001
and the main release preparation runbook (WS-PRC-0005) to `docs/00.workspace/` and numbered the category folders of
`docs/`, keeping every document ID, rule ID and historical body. The lifecycle
comparison follows a moved document to its new path when its profile and
artifact ID are unchanged (DOCLIFE-R023).

These are ordinary disposition controls. The explicitly approved final
transition (P17) kept no recovery copy for its accepted removal targets and
finished on 2026-12-12; it left no reusable exception, and ordinary
disposition still checks reachable history.

Once its applicable conditions are met, a non-current document follows its
existing type-specific route. Stage 01-03 documents have no superseded,
retired or withdrawn state: their durable obligations move to the current
semantic owner and Git history keeps the source. A finished Stage 03 package
exits without an Archived Lineage entry or recovery proof, and the Archived
Lineage tables were removed by the final cutover (P17, 2026-12-12)
([WS-ADR-0019](../02.decisions/0019-package-exit-and-current-namespace-identity.md)).
Other document types retain their profile's existing reciprocal lifecycle or
disposition relationships without adding an Archived Lineage table. The owning
Task records manual-review evidence for every type.
A wholly replaced ADR's successor keeps the predecessor ID in `supersedes`
and Traceability. A scoped amendment instead identifies the replaced clauses
while retaining the other accepted decisions, as WS-ADR-0010 does.
[WS-ADR-0008](../02.decisions/0008-unvalidated-archive.md) keeps Stage 98 outside
document-content validation and retains the README lint exception.
The accepted manual-review decision adds no recovery ledger, catalog or automatic
archive-disposition/content check and does not reopen historical removals.
The first-record approval exception above changes only the separate
Spec/Plan creation-evidence contract.

The chain of former requirements that merged into REQ-0003 is the original supersession lineage (those requirements left the tree). REQ-0003 is the transitive
current semantic successor of this convergence and does not rewrite the original decision target.

**Skill comparison records**

The [evaluation router](../../../../.agents/evaluations/README.md) leads to
representative harness evidence. Each evaluation's `task.md` owns the workload,
comparison conditions and criteria; `baseline.md` and `with-skill.md` retain
the actual noSkill and withSkill outputs. `score.md` owns the evidence
granularity, trial count, result signals, grader and criterion IDs, reasons for
partial scores and human-calibration state. The root `results.md` owns the
representative scores, status, reviewer and date without a second README score
table. Actual evaluation cycles alone update those records; an aggregate entry
requires the corresponding task, complete output pair and score.

Stage 99 owns the bounded task, score, results and opaque-output profiles and
canonical forms. The local templates router links to those forms rather than
copying them. Existing document checks cover authored evidence structure;
they neither rescore an evaluation nor certify its accuracy. Raw outputs retain
their observed bytes instead of acquiring frontmatter, formatter edits or
executable instructions through document normalization. Secret and safe-path
controls still apply, and new cycles use distinct evidence so that earlier
observations are not overwritten.

The common Skill index owns active membership, while common governance owns
evaluation authority and stop conditions. Imported Skill descriptions or
synthetic responses establish neither local Skill admission nor native
selection, actual command execution or permission enforcement. Missing paired
outputs stay unobserved; retired historical grading criteria are not silently
reapplied to a changed contract. Retiring a fixed recurring grader leaves this
evidence capacity available without adding a new QA gate.

#### 실행·수명주기 관점

<a id="runtime-behavior"></a>

**Normal Flow**

Tracked provider configuration and projections are secret-free repository configuration. The user's credential store is
neither read nor migrated. Native parsers and canaries are handled in the provider owner's independent evidence lane,
and no provider credential is added to hosted CI.

Provider permission and hook hardening is recorded in the provider notes;
native configuration parsing and operator-relayed hook delivery are separate
observations. The recorded host `bwrap` startup failure does not establish operating-system
sandbox isolation; a command subsequently approved outside that sandbox
supplies no workspace-isolation evidence. Native syntax and loading remain
with the [provider notes](../../../../.codex/provider.md), while current
findings and follow-up verification belong to the provider owner's evidence.

The implementation validation owners are [document contracts](../../../../scripts/document_contracts.py),
[lifecycle](../../../../scripts/document_lifecycle.py), and the lanes the Validation Registry points to.
Exact commands and tool versions are read from their execution owners and not copied into this Architecture.

**Local delivery stages**

| Stage | Execution owner and boundary |
| --- | --- |
| Editing | Focused behavior regressions and affected content checks selected from the current local registry |
| Logical commit | Exact-index staged validation and the actual Commitizen message check; an active hook's identical leaf is not repeated manually |
| Feature push | Git transport preserves commit evidence and adds no repeated QA requirement |
| PR and main integration | Review local evidence and check inputs changed by integration; refresh only invalidated results |
| After merge | Verify delivered identity and state; a merge resolution that changes validated inputs selects the affected checks |
| Global QA-contract change or bounded audit | Resolve tools, time, output and native execution approval for affected purpose gates and named behavior and security units; do not run a blanket sweep |
| Release | Validate release inputs and publish through one producer; tag or Release publication does not repeat QA |

GitHub Actions retains `ci-summary`, which validates branch and PR commit
metadata, and a separate PR-only `style-pr` job. `ci-summary` reports the
branch-policy verdict itself. Its canonical Python producer is projected as
matching inline workflow logic: it reads candidate commit objects as data,
uses trusted-base message grammar, checks the actual merge identity and parents,
and validates the complete base-to-head commit range. The workflow separately
checks its PR branch-prefix policy. Missing metadata, an
invalid PR base or source branch, a failed commit identity/range check, or an
unexpected event/ref fails that job; PR branch policy is not applicable on
main. The workflow and its inline projection remain PR-editable, so independent
protected workflow control requires separate remote evidence. Historical hosted
full QA `NOT_RUN` records remain historical evidence. The `style-pr` job in
`.github/workflows/ci.yml` binds the exact PR merge commit and both of its
parents to the reviewed base and head. From the cumulative base-to-merge change
it selects style and affected purpose checks through the validation registry.
One immutable invocation plan covers every cumulative changed path, including
both sides of a move and deleted paths. Purpose code runs from the candidate
with a read-only token, no secrets and no persisted credentials; style config
and the hashed Python dependency lock come from the reviewed base. Shared
invocation caches let the link and profile leaves reuse registry, index,
text, frontmatter and heading parsing. Manifest rendering follows selected
roots and their dependencies, with unsupported CRD schema kept separate from
PASS. The final aggregate requires successful selected leaves and explicit
nonselection for N/A. [WS-ADR-0017](../02.decisions/0017-affected-pr-gitops-validation.md)
records the affected-scope clarification;
QUAL-R006 owns the current evidence boundary. Actual remote
protections, settings and execution require separate observation. [QUAL-R015](../../04.quality/0001-quality.md#requirements) owns the
review routing target for high-risk independent review and low-risk author
review.

**Release and work-tracking boundaries**

One local release producer prepares the committed main release history in
`CHANGELOG.md` through a release-preparation PR, then binds a SemVer tag and
GitHub Release to an exact reviewed main commit. Development pushes do not
generate release notes or publish versions. Required assets are attached to a
draft before publication; repository configuration cannot prove GitHub's
immutable-release setting.

Version compatibility covers supported CLI commands and options, machine JSON
schemas, governed document profiles and frontmatter, GitOps desired state and
external-service interfaces. For released 1.0-or-later contracts, incompatible
changes raise major, compatible additions raise minor and compatible fixes
raise patch. The operator selects the initial 0.y version and compatibility
promise from the reviewed release scope. A release version certifies neither
deployment nor provider or live runtime acceptance.

Issues own requests and priorities, Specs own contracts, Tasks own execution
and evidence, and Projects display work. Links and one-way metadata connect
them without copying complete Spec/Task bodies or overwriting their state in
both directions. Project activation is remote state, not a consequence of this
architecture description.

Argo CD reconciles `gitops/` desired state within the existing operating boundary.
`infrastructure/` supplies bootstrap support and `examples/` contains
examples. `policy/` is Kubernetes
Conftest/Rego policy, separate from common agent policy. External OpenBao
(PROD-ADR-0012), PostgreSQL, and Valkey remain interface contracts, not services operated by QA.

A local commit does not authorize push, PR creation, workflow dispatch, release,
cluster mutation, or external service changes. Hosted, native provider, and live
verification require their own actual evidence and applicable authorization.

**Failure and Recovery**

**Loop and checkpoint**

The [bounded validation runner](../../../../scripts/run-validation-lane.py) owns
the timeout, output, and child cleanup limits, and the Task owns the no-progress stop and handoff evidence.
A checkpoint is ignored transient recovery state and replaces neither policy, the Task, nor a credential store.
Compaction and resume keep only finished and unfinished work, validation results, and the next action, and exclude sensitive data and full transcripts.
Reusable decision context may live in the shared workspace memory store
(`scripts/workspace_memory.py`, Git-ignored `.workspace-memory/`), and the
session capture (`scripts/session_capture.py`) and analysis
(`scripts/session_analysis.py`) stores sit beside it as `sessions.sqlite3` and
`analysis.sqlite3`; [context and memory](../../../../.agents/governance/context-and-memory.md)
(CTX-R009, CTX-R022) owns what each keeps. The context
policy and provider notes direct use of this store. Project configuration
disables native memory.
Actual read/write use requires an observed session. CTX-R022 owns
session capture. The store is never Task status, evidence, approval or acceptance, and
it is not the retired shared progress ledger. The work residue ledger of [WS-ADR-0014](../02.decisions/0014-work-residue-ledger-amendment.md) is the separate repository file `docs/03.specs/work-residue-ledger.json`, holding residue only. The shared store belongs to the
representative worktree; source references are checked against the caller
worktree without following symlinks. Request-bound retries, a capacity bound
on every store connection, and verified atomic backup replacement protect
context integrity. The store grants no authority to the stored context.

#### 품질 속성 및 제약

**Scenarios**

| Quality attribute | Stimulus | Environment | Response | Measure |
| --- | --- | --- | --- | --- |
| Consistency (REQ-0003-FR-0001, REQ-0003-FR-0010) | A role, skill, profile or gateway states a responsibility | Repository tree with thin provider projections | One machine owner and one prose owner per responsibility; projections stay thin | Registry/schema, profile, owner and adapter parity checks PASS |
| Verifiability (REQ-0003-FR-0026) | A result is reported as evidence | Static, provider-runtime, hosted-CI and remote/live classes | The classes stay apart; an unobserved class gets an owner and a retry trigger | Direct observation recorded per class in the Task |
| Reliability (REQ-0003-FR-0011, REQ-0003-FR-0028) | A command hangs, overflows or leaves descendants | Bounded validation runner | Finite time and output limits, descendant cleanup, bounded retry, a no-progress stop and safe resume | Bounded-runner timeout, overflow, cancellation, pipe and recovery regressions PASS |
| Security (REQ-0003-FR-0007) | A native permission widens, or an external mutation is requested | Provider projections and approval boundaries | Native permissions stay within registered scope; secrets, auth and full transcripts are excluded; external mutation needs separate approval | Independent permission/path rejection tests and independent review |
| Recoverability (REQ-0003-FR-0015, REQ-0003-FR-0020) | A current document is proposed for deletion or an archive move | Git and the owning Task | The accepted manual-review decision requires consumer, preservation, hold and authority review; Git-only disposition also requires exact-source recovery and byte comparison; unmet conditions defer that disposition | Task records each manual result and current owner; static lifecycle checks do not enforce these prerequisites or prove acceptance |
| Reproducibility (REQ-0003-FR-0016, REQ-0003-NFR-0002) | A local result is reused | Exact-index isolation | A result names its input bytes, configuration, tool, scope, mode, trust and relevant history, and is refused after a relevant input changes | Dependency identity and reuse-refusal fixtures |
| Proportional cost (REQ-0003-FR-0016, REQ-0003-NFR-0002) | An ordinary document edit or an identical later stage | Local registry selection | Each selected leaf runs once per identical input; implementation regression discovery is not invoked for ordinary edits | Registry selection and actual invocation evidence in the owning Task |
| Maintainability (REQ-0003-FR-0024, REQ-0003-NFR-0001) | A wrapper, script or census outlives its consumer | The actual consumer graph | Targeted/affected/staged selection and purpose-specific gates replace fixed censuses and duplicate wrappers | Direct negative fixtures; aggregate all-files retirement stays with the owning Task |
| Legibility (REQ-0003-FR-0002) | A gateway or provider note is added | Root and provider gateways | Gateways point to common owners without copied policy bodies | Native syntax parse and canonical-reference tests PASS |

**Trade-offs**

Each selected leaf runs once per identical input, and ordinary document edits do not invoke implementation regression discovery, so registry selection replaces a full sweep on every Git event. Static, provider-runtime, hosted-CI and remote or live evidence stay separate classes, so an unobserved class keeps an owner and a retry trigger instead of passing on another class's result.

## 적용과 확인

### 적용 방법

Apply the decisions and procedures in the role payload under its stated conditions.

### 확인 기준

Check the role payload acceptance or verification conditions and report observed limits.

## 관계와 출처

### 관련 문서

Follow the current upstream and downstream links in the role payload.

### 외부 근거

External evidence, when used, remains attributed and bounded in the role payload.
