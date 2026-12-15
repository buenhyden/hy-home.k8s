---
title: "Shared Vocabulary and Workspace Ownership"
version: "2.0.1"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-15"
artifact_id: "WS-ADR-0018"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0018: Shared Vocabulary and Workspace Ownership

## 문서 개요

### 목적과 독자

This ADR lets maintainers and architecture reviewers inspect the durable choice about Shared Vocabulary and Workspace Ownership. The chosen option and rationale remain in [Decision](#decision).

### 책임과 적용 범위

platform maintains this decision record. Its affected boundary is [Decision Scope](#decision-scope); options and consequences remain in the role payload.

## 내용 계약

### 입력과 전제

Inputs and assumptions remain in the cited upstream requirements, boundaries, and payload sections.

### 본문과 규칙

#### 현재 맥락과 결정 동인

##### Problem and Drivers

A former decision established the physical workspace policy owner and separated work-system
architecture from the GitOps product. Those boundaries remain useful. Its glossary
location clause placed shared meanings and local terminology in one document. The
current P03 request instead requires separate common and local meaning owners and
an environment owner with actual preparation content.

<a id="decision-scope"></a>

##### Decision Scope

Correct vocabulary ownership and name the environment owner. Preserve the W/A
policy split, architecture subjects, numbered categories, shared AD/ADR sequence
and stable identifiers. Consumers are knowledge, document profiles and validators,
workspace routers, provider readers and architecture descriptions. Common-contract
adoption, native permissions, renumbering and later runtime work are excluded.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| One local glossary | No path migration. | Shared meanings stay coupled to local terminology. | Does not meet the current P03 requirement. |
| Duplicate definitions | Both entry points contain every definition. | Independent sources can disagree about one meaning. | Conflicts with the single-owner requirement. |
| Divide by scope | One definition per meaning and explicit local terminology. | Readers and validators follow two owners. | Selected by the current request, preserving IDs and updating consumers together. |

##### Considered Options

Keep one local glossary, copy definitions into both locations, or divide meanings
by scope and update their consumers together.

##### Trade-offs

The benefit, cost and risk of each option are stated in the option table above.

#### 선택된 결정과 이유

<a id="decision"></a>

##### Chosen Option

This decision records boundaries implemented under the separate current user
authorization:

1. `.agents/knowledge/glossary.md` owns shared Repository Vocabulary meanings,
   stable TERM IDs, scope and consumer/policy-owner links. It grants no permission
   and copies no operating rule. WS-ADR-0012's admission of one meaning document into
   the otherwise pointer-only common knowledge surface remains intact.
2. `docs/00.workspace/01.project/0001-glossary.md` owns local Kubernetes/GitOps terms and
   links to common definitions. Scoped local meanings do not redefine common
   terms; aliases are search aids, not another authority.
3. `docs/00.workspace/` remains the W layer: purpose and local terms in
   `01.project/`, work-system architecture in `02.architecture/`, SDLC/document/Git
   process in `03.process/`, quality/formatting/approval in `04.quality/`,
   reproducible preparation in `05.environment/` and workspace maintenance in
   `06.maintenance/`. Create a category only for real content. Preparation points
   to tool, lock, sandbox and resource owners without secrets or runtime claims.
4. `.agents/` retains common agent execution, roles, skills and procedures that
   read workspace policy. Claude, Codex and Antigravity are the three supported
   providers: `.claude/` and `.codex/` retain native settings and thin adapters,
   and the Antigravity native surface is added by its implementing change. The same
   policy is never copied into `.agents/` or a native folder. SAFE and GIT keep their existing W/A rule lists and one owner per
   Rule ID. Provider projections have no independent policy authority.
5. Work-system architecture describes development, validation, memory and harness
   structure under `docs/00.workspace/02.architecture/`. The GitOps product and
   deployment interfaces stay under `docs/02.architecture/` as transient design
   for the change in progress. Both use `01.descriptions/` and `02.decisions/`
   for actual descriptions and decisions. A product fact that stays true after
   the change is promoted to its current operating owner under
   `docs/05.operations/`, and the durable work-system architecture stays under
   `docs/00.workspace/02.architecture/`. Correctly placed architecture is
   retained.
6. Two-digit numbered `docs/` categories, the shared AD/ADR sequence, document IDs and rule
   IDs stay unchanged. Moves preserve identities and historical bodies under
   DOCLIFE-R023. Final renumbering and history disposition remain later work.

##### Authority and Effect

The user's 2026-11-20 P03 request separately authorizes implementation and consumer
repair, recorded in the authorization of the Task that owns the repair, which the work residue ledger names.
That request overrides the old location clause; this ADR is not execution
authority. The user accepted the decision itself on 2026-12-02.
Implementation, static checks, PR merge and acceptance are separate outcomes.
Focused knowledge, profile, relationship, link and lifecycle checks confirm only
the changed repository contract.

**Current-state clarification (2026-12-15).** P17 finished on 2026-12-12:
the final renumbering and history reset are done, so "later work" in
Chosen Option 6 and the P17 pointer in Follow-up are past facts. A02B gave the
workspace (`WS-`) and product (`PROD-`) families separate numbering from 0001,
so the shared AD/ADR sequence in Decision Scope and Chosen Option 6 no longer
holds; each family numbers separately. Every other clause stays.

**Sources**

- [REQ-0003-FR-0032](../../../01.requirements/0003-workspace-agent-governance-platform.md)
  requires one owner for shared meanings and separate policy rules.
- [WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md) owns the
  work-system view; PROD-AD-0003 (Current Local GitOps Platform)
  owns the product view.
- [WS-ADR-0012](0012-repository-vocabulary-in-knowledge-surface.md) admits the common
  glossary and stable IDs without turning knowledge into policy.

**Supersession**

That former decision is removed through this authorized correction; Git history
holds it and there is no current Spec package.
Its acceptance is not acceptance of this successor. Every WS-ADR-0012 clause apart from the later location change is preserved.
No approval or native-runtime result is inferred from replacement.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| N/A — a former decision; Git history holds it | Supersedes that decision under the current authority; retains W/A, architecture and identifier obligations | N/A — no current Spec package |
| [WS-ADR-0012](0012-repository-vocabulary-in-knowledge-surface.md) | Preserves the common glossary admission and non-location obligations | N/A — no current Spec package |

#### 긍정적·부정적 영향 및 후속 조치

##### Impacts

Common readers and both provider gateways reach one meaning owner. Local terms
remain beside the workspace. The additional navigation boundary is checked by
existing document and knowledge consumers. Native settings, cluster runtime and
completed P00/P01/P02 behavior are retained.

##### Follow-up

The current Task records checks, review, delivery and pending decision acceptance.
A failed change is recovered through a normal corrective PR, with predecessor
bytes retained in Git. P04 owns later common-form work, the runtime prompts own
native observations, and P17 owns final renumbering and approved history
handling. None is performed by this ADR.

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
