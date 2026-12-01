---
title: "Common Document Contract v9 and Governed Router Envelopes"
version: "1.0.5"
type: "sdlc/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-11-05"
layer: "architecture"
artifact_id: "ADR-0033"
retained_form: "adr-accepted-retained-form"
---

# ADR-0033: Common Document Contract v9 and Governed Router Envelopes

## Overview

One public Stage 99 document contract governs every governed Markdown
document. The adopted shared contract is `WORKSPACE-DOCUMENT-CORE` 1.1.0, kept at
`docs/99.templates/01.contracts/common-document-contract.json` and bound by the
Registry's `common_document_contract` section. The Registry's profiles are the
local adapters: each maps one repository profile to a common document kind and
adds the local path, frontmatter policy, sections, lifecycle binding,
relationships and template binding. The decision keeps snake_case fields,
governed identity-free README envelopes and profile-bound templates. It is a
scoped amendment to the README and Registry-shape clauses of ADR-0015 (removed
from the tree) and [ADR-0031](./0031-current-corpus-retention-and-validation-ownership.md);
their single-authority, current-corpus and package-local execution principles
remain in force.

## Context

The repository treats `.agents/governance/` as semantic policy authority and the
Stage 99 Registry as the sole machine owner of document classification.
Without one contract vocabulary the same facts would appear in Registry prose,
templates, validators and README conventions, and README routers would sit
outside the common metadata contract.

The Requirement Package integrates PRD, SRS and interface requirement
viewpoints. No local Release Record exists: the committed release owner is
`CHANGELOG.md` with `scripts/release.py`
([ADR-0048](./0048-local-qa-and-semver-release-ownership.md)).

## Decision

### Authority and public model

`.agents/governance/` and Stage 00 own meaning, approval, SDLC, lifecycle
obligations and authoring procedure. The agent role registry is
`.agents/roles/registry.json` and stays outside the document Registry. The
Stage 99 Registry owns exact paths, profile IDs, frontmatter policy, sections,
lifecycle binding, relationships and template binding. JSON Schema validates
Registry structure and frontmatter value grammar; templates project the
Registry contract and do not define it.

The adopted `WORKSPACE-DOCUMENT-CORE` 1.1.0 owns the shared document kinds
(`profile_kinds`), relation kinds and the profile exclusion list. Each Registry
profile is the adapter that binds a local profile to one of those kinds. A
profile with no common kind is declared as excluded or native rather than
forced into one. The shared contract never replaces a local profile's path,
section or lifecycle rule; the adapter holds them. The Registry's
`schema_version` is a Semantic Version
([ADR-0061](./0061-registry-schema-version-semver.md)) independent of the
shared contract version.

The public Registry keeps `$schema`, `$id`, `schema_version`, `profiles` and
`lifecycle_domains`, and carries the contract sections `readme_navigation`,
`document_language`, `shared_contract` and `common_document_contract`. Profile
families are `common`, `evaluation`, `governance`, `operation`, `reference` and
`sdlc`; modes are `authored`, `router`, `template`, `native` and `non-target`.
Fields use snake_case. Authored classification uses only `type`, whose value is
the profile's lowercase kebab-case `family/kind` ID.

### Governed Markdown envelope

Governed Markdown, including governed README routers, starts with the ordered
common prefix `title`, `version`, `type`, `status`, `owner` and `updated`. All
string, date, version and identity scalars use double quotes.

A numbered stage document declares its Registry-fixed `layer`. A profile with
stable identity declares `artifact_id`. Router READMEs declare neither
`artifact_id` nor lifecycle binding; their `status: active` is a routing
constant, not an artifact lifecycle state. Governance documents without stable
identity likewise omit `artifact_id`.

Document version starts at `0.1.0`. First stable approval raises it to
`1.0.0`; patch, minor and major changes describe correction, compatible
meaning growth and incompatible role or meaning changes respectively. Status
and version remain independent.

### Schema and template grammar

`contracts/frontmatter.schema.json` is the sole authored frontmatter scalar and
array grammar in this repository. The Registry owns per-profile required,
optional, forbidden, ordered, constant and enumerated facts.

Markdown value placeholders use "&#123;&#123;UPPER_SNAKE_CASE&#125;&#125;"; author guidance uses
`<!-- Author prompt: ... -->`; native templates use `__UPPER_SNAKE_CASE__`. A
template's `version: 0.1.0` is the initial version of the document it creates,
not a template revision. The Registry contract version owns template
evolution.

`docs/99.templates/templates/README.md` is the only human template catalog.
The Registry's `template_source` and relationship fields own the machine
binding. A required form has one source; an orphan, duplicate, missing or
unregistered form is invalid.

### Lifecycle and Release boundaries

Lifecycle domains remain profile-specific. Requirement Packages integrate
PRD/SRS/interface requirement viewpoints, and Spec, Plan and Task retain
separate behavior, ordering and execution-evidence ownership.

No `operation/release` profile or local Release Record exists. `CHANGELOG.md`
and `scripts/release.py` own release preparation and publication
([ADR-0048](./0048-local-qa-and-semver-release-ownership.md)); Tasks record
repository work, and hosted CI, provider and live evidence stay external and
are not inferred from local validation.

`docs/98.archive/` is unvalidated and outside the document inventory
([ADR-0053](./0053-unvalidated-archive.md)): no archive family, evidence mode,
generation-aware reader or archive validation applies.

### Reference-framework application

GitHub Spec Kit is applied to the Stage 03 clarify, Spec, Plan, Task,
implement and verify flow without replacing individual Task records.
Diátaxis shapes reader intent in Operations documents without replacing stage
taxonomy. C4 and arc42 guide proportional Architecture Description views.
ADR practice preserves one decision and successor lineage. Google SRE
principles shape factual incidents and blameless, tracked postmortems. No
external template is copied wholesale.

## Explicit Non-goals

- This decision does not change Kubernetes, GitOps, Helm, the OpenBao secret
  backend ([ADR-0041](../../../02.architecture/02.decisions/0041-openbao-secret-backend.md)),
  ESO, cloud, provider, secret, certificate or live-cluster state.
- It does not add a release document family, deployment procedure or hosted
  evidence claim.
- It does not move provider role or permission authority from
  `.agents/roles/registry.json` into the document Registry.
- It does not turn README prose or templates into a second machine authority.

## Consequences

Authors see one envelope and one placeholder grammar across governed Markdown.
README routers are machine-classified without receiving fake identities.
Validators report path, metadata, value, lifecycle, relationship and template
failures from one public model.

Because the shared contract and the local adapters are separate, a shared
contract edition change is a reviewed Registry binding change, and a local
profile change never rewrites the shared kinds. A current-only reader keeps the
validators simpler than a dual-generation reader.

Keeping external release evidence out of the document families avoids a
redundant family; a future audit need for a repository-local release record
requires a new decision, profile, lifecycle, template and consumer analysis.

## Alternatives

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

## Traceability

- **Requirement**: [REQ-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md) — REQ-0003-FR-0006, REQ-0003-FR-0012, REQ-0003-FR-0013, REQ-0003-FR-0014, REQ-0003-FR-0023

### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| ADR-0015 (removed from the tree), [ADR-0030](./0030-authority-first-sdlc-and-agent-governance-convergence.md), and [ADR-0031](./0031-current-corpus-retention-and-validation-ownership.md) | Scoped amendment of README envelope and public Registry-shape clauses; no full supersession | N/A — no current Spec package |

### Implementation Traceability

| Decision element | Implementation owner | Verification |
| --- | --- | --- |
| Shared contract and local profile adapters | `docs/99.templates/registry.json` (`common_document_contract`, `profiles`) and `docs/99.templates/01.contracts/common-document-contract.json` | strict Registry and authority validation |
| Public Registry model and lifecycle binding | `docs/99.templates/registry.json` and `contracts/document-profile.schema.json` | strict Registry and authority validation |
| Frontmatter value grammar and canonical quoting | `contracts/frontmatter.schema.json` and Markdown validator | positive corpus plus `FM-QUOTE` negative test |
| Template binding and placeholder grammar | Registry and `templates/` | parity, orphan, duplicate and residue tests |
| Router envelopes | Registry-selected current Markdown corpus | strict Markdown and link/owner validation |
| Archive | N/A — unvalidated ([ADR-0053](./0053-unvalidated-archive.md)) | N/A |
