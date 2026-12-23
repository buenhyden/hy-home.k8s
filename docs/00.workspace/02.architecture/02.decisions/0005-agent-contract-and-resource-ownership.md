---
title: "Agent Contract and Resource Ownership"
version: "2.0.4"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-23"
artifact_id: "WS-ADR-0005"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0005: Agent Contract and Resource Ownership

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

Record a user-approved, scoped amendment to the ownership choices in
[WS-ADR-0004](0004-common-knowledge-and-prompt-surfaces.md): skill packages own
resources dedicated to their procedure, common knowledge may own reviewed
domain facts, and one common evaluation package owns its evaluation forms and
results. Current execution authority remains in common governance and
native adapters, independent of individual development records.

The request owner approved this decision on 2026-09-29. It is implemented
without external or live authority.

The amendment concerns WS-ADR-0004's skill-resource boundary, pointer-only
knowledge restriction and evaluation location. It adds the current-authority
boundary for individual stage records. WS-ADR-0004 remains accepted for its
unchanged common governance, roles, workflows, prompts, provider adapters,
retired progress ledger and evidence boundaries. This is not whole-document
supersession; its body and metadata remain unchanged.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The current registry, role boundaries, common workflows, provider projections
and validation lanes already separate declaration from execution evidence.
Replacing those working owners would enlarge the migration without resolving
the specific gaps. Existing skill bundles already support scripts, references
and assets. The remaining restrictions concern registered skill-owned gates,
dedicated output templates and nested asset reachability. The constraints that
need revision are narrower:

- A gate's selection authority and its implementation's domain ownership have
  been coupled. This prevents some procedure-specific validators and assets
  from living with the skill that defines and consumes them.
- Pointer-only knowledge can route a reader, but cannot own the reviewed,
  scoped domain facts required for cross-provider work. Historical records and
  provider observations then remain prerequisites for understanding current
  instructions.
- Replacing a link to an individual development record with its plain path
  leaves the same authority dependency. Navigation and active-task evidence
  need different contracts from permanent execution instructions.
- Agent evaluation forms and results form one behavior-evaluation concern.
  Their separation across root trees makes that concern harder to identify
  without adding independent consumers.

##### 결정 범위

These are ownership changes, not evidence that native discovery, model access,
hook delivery or live operations work. Existing results keep their observed
scope and date.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Keep the common structure and give each resource one owner | A procedure and its dedicated resources become reviewable together; the evaluation package becomes one discoverable owner | A coordinated consumer migration and more precise ownership checks; blanket folder prohibitions lose their simplicity | **Chosen** |
| Keep the current ownership restrictions | Minimizes the diff; retains simple presence checks | Domain-fact and current-authority requirements stay unmet | Rejects approved skill-owned gates and output templates |
| Replace the harness and collapse domain responsibilities | One new layout | Discards working consumers and reviewable boundaries | No demonstrated functional benefit |
| Move all scripts, tests and documentation below the agent tree | Visual uniformity | Duplicates current authority | Obscures shared tooling and infrastructure owners |
| Retain root evaluation data and a separate runner | Avoids path migration | Gives up cohesion for one homogeneous concern | One package owns the evidence instead |

##### 대안 설명

- **Keep the current ownership restrictions.** This minimizes the diff and
  retains simple presence checks, but continues to reject approved skill-owned
  gates and dedicated output templates. It also leaves the domain-fact and
  current-authority requirements unmet. Rejected for this change.
- **Replace the harness and collapse domain responsibilities.** A wholesale
  redesign could impose one new layout, but would discard working consumers
  and independently reviewable boundaries. Its larger migration has no
  demonstrated functional benefit. Rejected.
- **Move all scripts, tests and documentation below the agent tree.** This
  creates visual uniformity but obscures shared tooling and infrastructure
  owners and duplicates current authority. Rejected.
- **Retain root evaluation data and a separate runner.** This avoids path
  migration, but gives up cohesion for a single homogeneous concern. The
  decision instead gives the evidence one package owner.

##### 비교와 배제 근거

The existing boundaries work, but some restrictions blocked approved resources. The
decision relaxes those, adds a current-authority boundary for stage records and moves
the affected consumers together.

#### 선택과 근거

##### 결정 내용

1. **Preserve the common execution structure.** Common governance remains the
   owner of shared policy; the neutral registry owns role, permission, skill
   and projection membership. Role bodies keep responsibility boundaries,
   skills keep reusable procedures, and common workflows keep lifecycle and
   delegation. Providers express their native differences. Implementation and
   independent review remain separate, and no new role is required merely to
   match a new skill or folder.
2. **Separate gate selection from resource ownership.** The shared validation
   registry remains the sole owner of gate admission, argv, lane and profile
   selection. A skill may own its dedicated validator, references and assets
   inside its package, including code reached by an approved global gate. A CI
   call or regression test is an execution consumer, not by itself a second
   domain owner. Genuinely shared helpers and independent contracts stay with
   their shared owners. Every moved resource has one implementation owner;
   narrow safety checks replace blanket bans without relaxing containment,
   bounded input, secret handling or failure semantics.
3. **Keep current authority independent of individual stage records.**
   Permanent files outside `docs/` may read and link the durable current
   owners directly: `docs/00.workspace/` (including its architecture
   descriptions and decisions) and `docs/05.operations/`, plus README entry
   points. They do not link individual `docs/02.architecture/` or
   `docs/03.specs/` records, which are transient, or depend on them through
   plain paths, IDs, footnotes or other syntax. A meaning needed over the long
   term is promoted to its durable owner and is not left in a transient
   record. Current rules belong to governance or the responsible native
   adapter, and the policy meaning of Stage 00 is linked to its owner and never
   copied into `.agents/`; reviewed domain facts belong to their current
   knowledge or implementation owner. Individual requirements, decisions and
   work records remain available for authorized investigation and internal
   documentation traceability. An active task is resolved for that execution, rather than
   hard-coded into permanent provider instructions. Necessary machine reads
   of a registry, schema or authoring template require an exact consumer,
   purpose and scope; there is no blanket exception for individual documents.
4. **Admit bounded domain knowledge without a second state ledger.** The
   existing knowledge surface retains owner-navigation indexes and may own
   reviewed facts that have no other current owner. Each fact records `owner`,
   `scope`, `source`, `observed_at`, `valid_for`, `invalidated_by`,
   `review_status` and `sensitivity`. Governance owns approval and permission;
   implementation owns mutable configuration; the active Task owns progress,
   approval evidence and validation results. Knowledge does not copy those
   authorities or maintain a second inventory of their values. Provider recall
   is an untrusted candidate until reviewed against its source. Correction,
   expiry and deletion invalidate derived summaries; receiving work rechecks
   repository identity, source state and authorization before acting. Temporary
   provider summaries remain disposable and cannot grant approval.
5. **Give homogeneous evaluations one package owner.**
   `.agents/evaluations/` owns the agent-behavior evaluation evidence: its
   `harnesses/`, `templates/`, `README.md` and `results.md`. The package holds
   no runner (see [WS-ADR-0006](./0006-local-qa-and-semver-release-ownership.md)),
   and `scripts/validation/registry.json` owns gate selection. Reusable
   bounded-input helpers remain under their existing shared owners. Independent regression
   tests remain under top-level `tests/`. Ordinary infrastructure and tooling
   tests do not move into this package. Stable case identity and each existing
   positive and negative verdict are preserved. Synthetic evaluation remains repository-static
   evidence; it cannot certify actual provider behavior.

##### 권한과 효력

The knowledge-surface migration is implemented: its owners are
`scripts/validate-knowledge-surface.py`, the domain-fact fields in
`.agents/knowledge/domains.md`, and the skill-owned validator
`.agents/skills/external-service-contract-audit/scripts/validate-service-endpoints.py`.
This establishes no runtime enforcement.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [WS-ADR-0004](0004-common-knowledge-and-prompt-surfaces.md) | User-approved scoped amendment for skill resources, knowledge facts and evaluation ownership, adding current-authority boundaries; WS-ADR-0004 remains accepted for unchanged clauses, with no whole-document supersession | N/A — no current Spec package |

#### 결정의 결과

##### 영향

**Explicit Non-goals**

This decision does not change operating permissions, model entitlement,
provider trust, sandbox controls, credentials, or approval for external writes.
It does not authorize cluster, OpenBao
(PROD-ADR-0012),
cloud, Argo CD, publishing, paid calls or
remote dispatch. It creates no competing progress ledger of execution state, provider session
store, new document taxonomy or parallel gate registry; the work residue ledger
of [WS-ADR-0014](./0014-work-residue-ledger-amendment.md) is not such a ledger. It does not reopen completed
packages, rewrite accepted decision history, or make implementation approval
implicit in design approval.

A procedure and its dedicated resources become reviewable together while
common QA still controls which checks execute. The evaluation package becomes
one discoverable owner. Current knowledge can support a handoff without forcing
permanent instructions to depend on historical documents.

The cost is a coordinated consumer migration and more precise ownership
checks. The repository gives up the simplicity of blanket folder prohibitions
and pointer-only knowledge. Fact freshness and deletion now require explicit
validation and review; merely relocating files would leave the requirement
unmet. Existing provider differences and unavailable runtime evidence remain
visible rather than being concealed by a common folder layout.

##### 후속 조치

No follow-up work or re-review condition is recorded in this decision; the work it excludes is listed under Explicit Non-goals in 영향.

## 관계와 출처

### 관련 문서

The decision implements the ownership and projection intent of
[REQ-0003-FR-0001, REQ-0003-FR-0002 and REQ-0003-FR-0010](../../../01.requirements/0003-workspace-agent-governance-platform.md),
the document and evidence boundaries of
[REQ-0003-FR-0014, REQ-0003-FR-0019, REQ-0003-FR-0021 and REQ-0003-FR-0022](../../../01.requirements/0003-workspace-agent-governance-platform.md),
and the single routing owner and migration obligations of
[REQ-0003-FR-0015, REQ-0003-FR-0016, REQ-0003-FR-0024 and REQ-0003-IF-0001](../../../01.requirements/0003-workspace-agent-governance-platform.md).
[REQ-0003-FR-0007, REQ-0003-FR-0026 and REQ-0003-FR-0028](../../../01.requirements/0003-workspace-agent-governance-platform.md)
retain approval, evidence-depth and negative-test boundaries.

[WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md) describes
the current platform. Implementing the approved amendment requires updating
that view and the current ownership contracts together.
