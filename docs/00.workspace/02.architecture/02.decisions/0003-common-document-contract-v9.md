---
title: "Common Document Contract v9 and Governed Router Envelopes"
version: "2.1.5"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-31"
artifact_id: "WS-ADR-0003"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0003: Common Document Contract v9 and Governed Router Envelopes

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

One public Stage 99 document contract governs every governed Markdown
document. The adopted shared contract is `WORKSPACE-DOCUMENT-CORE` 1.3.0, kept at
`docs/99.templates/01.contracts/common-document-contract.json` and bound by the
Registry's `common_document_contract` section. The Registry's profiles are the
local adapters: each maps one repository profile to a common document kind and
adds the local path, frontmatter policy, sections, lifecycle binding,
relationships and template binding. The decision keeps snake_case fields,
governed identity-free README envelopes and profile-bound templates. It is a
scoped amendment to the README and Registry-shape clauses of a former decision (removed
from the tree) and [WS-ADR-0002](./0002-current-corpus-retention-and-validation-ownership.md);
their single-authority, current-corpus and package-local execution principles
remain in force.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The repository treats `.agents/governance/` as semantic policy authority and the
Stage 99 Registry as the sole machine owner of document classification.
Without one contract vocabulary the same facts would appear in Registry prose,
templates, validators and README conventions, and README routers would sit
outside the common metadata contract.

##### 결정 범위

The Requirement Package integrates PRD, SRS and interface requirement
viewpoints. No local Release Record exists: the committed release owner is
`CHANGELOG.md` with `scripts/release.py`
([WS-ADR-0006](./0006-local-qa-and-semver-release-ownership.md)).

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| One public contract with governed router envelopes | Authors see one envelope and one placeholder grammar | Not recorded | **Chosen** |
| Keep README frontmatter-free | Not recorded | Separate classification and validation conventions | Routers would stay outside the common metadata contract |
| A permanent dual reader for field vocabularies | Not recorded | Preserves a second contract indefinitely | Drift would become invisible |
| Rename `frontmatter.schema.json` | Not recorded | Path churn without a semantic change | The current name has one responsibility |
| Add `operation/release` | Not recorded | Adds a redundant document family | No consumer outweighs `CHANGELOG.md` and `scripts/release.py` |
| Let the shared contract replace the local adapters | Not recorded | Moves local paths and lifecycle binding into a shared document | Other workspaces also consume that document |

##### 대안 설명

**Keep README frontmatter-free.** Rejected because governed routers would remain
the only Markdown class outside the common metadata contract, forcing separate
classification and validation conventions.

**Retain a permanent dual reader for old and current field vocabularies.**
Rejected because accepting both in current proposals would make drift invisible
and preserve a second contract indefinitely.

**Rename `frontmatter.schema.json`.** Rejected: the current name has one
documented responsibility and no competing same-name schema in this repository;
a rename would add path churn without changing semantics.

**Add `operation/release` while normalizing Operations forms.** Rejected
because the repository has no demonstrated consumer that outweighs the
`CHANGELOG.md` and `scripts/release.py` owners.

**Let the shared contract replace the local profile adapters.** Rejected: it
would move local paths, sections and lifecycle binding into a document that
other workspaces also consume.

##### 비교와 배제 근거

One contract has to cover every governed document while local paths stay local. A
frontmatter-free README and a dual reader break the first condition, and replacing the
adapters breaks the second. The rename changes no meaning, and the release profile
has no demonstrated consumer.

#### 선택과 근거

##### 결정 내용

**Authority and public model**

`.agents/governance/` and Stage 00 own meaning, approval, SDLC, lifecycle
obligations and authoring procedure. The agent role registry is
`.agents/roles/registry.json` and stays outside the document Registry. The
Stage 99 Registry owns exact paths, profile IDs, frontmatter policy, sections,
lifecycle binding, relationships and template binding. JSON Schema validates
Registry structure and frontmatter value grammar; templates project the
Registry contract and do not define it.

The adopted `WORKSPACE-DOCUMENT-CORE` 1.3.0 owns the shared document kinds
(`profile_kinds`), relation kinds and the profile exclusion list. Each Registry
profile is the adapter that binds a local profile to one of those kinds. A
profile with no common kind is declared as excluded or native rather than
forced into one. The shared contract never replaces a local profile's path,
section or lifecycle rule; the adapter holds them. The Registry's
`schema_version` is a Semantic Version
([WS-ADR-0015](./0015-registry-schema-version-semver.md)) independent of the
shared contract version.

The public Registry (`docs/99.templates/registry.json`, currently SemVer
`22.x`) carries `$schema`, `$id`, `schema_version`, `profiles`,
`lifecycle_domains`, `readme_navigation`, `document_language`,
`shared_contract`, `common_document_contract`, `common_forms`,
`frontmatter_keys`, `frontmatter_dialect`, `work_residue`,
`relationship_contract`, `policy_rule_ids` and `reference_contract`. Profile
families are `common`, `evaluation`, `governance`, `operation`, `product`,
`reference`, `sdlc` and `workspace`; modes are `authored`, `router`,
`template`, `native` and `non-target`.
Fields use snake_case. Authored classification uses only `type`, whose value is
the profile's lowercase kebab-case `family/kind` ID.

**Governed Markdown envelope**

Governed Markdown, including governed README routers, starts with the ordered
common prefix `title`, `version`, `type`, `status`, `owner` and `updated`. All
string, date, version and identity scalars use double quotes.

Since edition 1.2.0 (adopted 2026-12-22) a document leaves out a common section
where its role form already holds the content. The contract's
`omittable_sections` names each role, the omitted section and the required role
section that holds it. A listed role also leaves out `관련 문서` and `외부 근거` when
its body carries them or there are none; every other role keeps all eight
sections. Before that,
README, runbook, policy, prompt and other documents carried about 480 sections that only
pointed at their role body. Edition 1.3.0 (adopted 2026-12-23) extends the rule to
the decision, architecture, requirement, role, rule, provider, workflow and
workspace forms, whose documents carried the same pointer sentences.

Workspace and product architecture profiles declare `scope` (`subject` and
`layer`) instead of a top-level `layer` key. A profile with
stable identity declares `artifact_id`. Router READMEs declare neither
`artifact_id` nor lifecycle binding; their `status: active` is a routing
constant, not an artifact lifecycle state. Governance documents without stable
identity likewise omit `artifact_id`.

Document version starts at `0.1.0`. First stable approval raises it to
`1.0.0`; patch, minor and major changes describe correction, compatible
meaning growth and incompatible role or meaning changes respectively. Status
and version remain independent.

**Schema and template grammar**

`docs/99.templates/01.contracts/frontmatter.schema.json` is the sole authored frontmatter scalar and
array grammar in this repository. The Registry owns per-profile required,
optional, forbidden, ordered, constant and enumerated facts.

Markdown value placeholders use "&#123;&#123;UPPER_SNAKE_CASE&#125;&#125;"; author guidance uses
`<!-- 작성 규칙: ... -->` (or legacy `<!-- Author prompt: ... -->` in native payloads); native templates use `__UPPER_SNAKE_CASE__`. A
template's `version: 0.1.0` is the initial version of the document it creates,
not a template revision. The Registry contract version owns template
evolution.

`docs/99.templates/README.md` is the only human template catalog.
The Registry's `template_source` and relationship fields own the machine
binding. A required form has one source; an orphan, duplicate, missing or
unregistered form is invalid.

**Reference-framework application**

GitHub Spec Kit is applied to the Stage 03 clarify, Spec, Plan, Task,
implement and verify flow without replacing individual Task records.
Diátaxis shapes reader intent in Operations documents without replacing stage
taxonomy. C4 and arc42 guide proportional Architecture Description views.
ADR practice preserves one decision and successor lineage. Google SRE
principles shape factual incidents and blameless, tracked postmortems. No
external template is copied wholesale.

##### 권한과 효력

**Lifecycle and Release boundaries**

Lifecycle domains remain profile-specific. Requirement Packages integrate
PRD/SRS/interface requirement viewpoints, and Spec, Plan and Task retain
separate behavior, ordering and execution-evidence ownership.

No `operation/release` profile or local Release Record exists. `CHANGELOG.md`
and `scripts/release.py` own release preparation and publication
([WS-ADR-0006](./0006-local-qa-and-semver-release-ownership.md)); Tasks record
repository work, and hosted CI, provider and live evidence stay external and
are not inferred from local validation.

`docs/98.archive/` is outside the document inventory for body validation
([WS-ADR-0008](./0008-unvalidated-archive.md)): no archive family, evidence mode,
or generation-aware reader applies, while archived durable records carry
mandatory `ARCHIVE-METADATA` alongside secret scanning (`DOCLIFE-R020`).

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| A former decision (removed from the tree), [WS-ADR-0001](./0001-authority-first-sdlc-and-agent-governance-convergence.md), and [WS-ADR-0002](./0002-current-corpus-retention-and-validation-ownership.md) | Scoped amendment of README envelope and public Registry-shape clauses; no full supersession | N/A — no current Spec package |

#### 결정의 결과

##### 영향

**Explicit Non-goals**

- This decision does not change Kubernetes, GitOps, Helm, the OpenBao secret
  backend (GITOPS-R004),
  ESO, cloud, provider, secret, certificate or live-cluster state.
- It does not add a release document family, deployment procedure or hosted
  evidence claim.
- It does not move provider role or permission authority from
  `.agents/roles/registry.json` into the document Registry.
- It does not turn README prose or templates into a second machine authority.

Authors see one envelope and one placeholder grammar across governed Markdown.
README routers are machine-classified without receiving fake identities.
Validators report path, metadata, value, lifecycle, relationship and template
failures from one public model.

Because the shared contract and the local adapters are separate, a shared
contract edition change is a reviewed Registry binding change, and a local
profile change never rewrites the shared kinds. A current-only reader keeps the
validators simpler than a dual-generation reader.

##### 후속 조치

Keeping external release evidence out of the document families avoids a
redundant family; a future audit need for a repository-local release record
requires a new decision, profile, lifecycle, template and consumer analysis.

## 관계와 출처

### 관련 문서

- **Requirement**: [REQ-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md) — REQ-0003-FR-0006, REQ-0003-FR-0012, REQ-0003-FR-0013, REQ-0003-FR-0014, REQ-0003-FR-0023

**Implementation Traceability**

| Decision element | Implementation owner | Verification |
| --- | --- | --- |
| Shared contract and local profile adapters | `docs/99.templates/registry.json` (`common_document_contract`, `profiles`) and `docs/99.templates/01.contracts/common-document-contract.json` | strict Registry and authority validation |
| Public Registry model and lifecycle binding | `docs/99.templates/registry.json` and `docs/99.templates/01.contracts/document-profile.schema.json` | strict Registry and authority validation |
| Frontmatter value grammar and canonical quoting | `docs/99.templates/01.contracts/frontmatter.schema.json` and Markdown validator | positive corpus plus `FM-QUOTE` negative test |
| Template binding and placeholder grammar | Registry and `docs/99.templates/02.templates/` | parity, orphan, duplicate and residue tests |
| Router envelopes | Registry-selected current Markdown corpus | strict Markdown and link/owner validation |
| Archive | `scripts/validation/archive_metadata.py` (`DOCLIFE-R020`, [WS-ADR-0008](./0008-unvalidated-archive.md)) | `ARCHIVE-METADATA` and secret scanning |
