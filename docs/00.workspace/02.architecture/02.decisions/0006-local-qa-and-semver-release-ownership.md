---
title: "Local QA and SemVer Release Ownership"
version: "2.0.2"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-15"
artifact_id: "WS-ADR-0006"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0006: Local QA and SemVer Release Ownership

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

Record the user-requested design for local quality validation and explicit
SemVer releases in the public `hy-home.k8s` repository. The operator accepted
this decision on 2026-11-03. Local QA and explicit SemVer release ownership
are implemented in `scripts/qa.py` and `scripts/release.py`. This decision establishes no release
publication, Project activation, authenticated remote setting or native hook
delivery.

The change is a scoped amendment to the delivery and CI-projection boundaries
of [WS-ADR-0002](0002-current-corpus-retention-and-validation-ownership.md) and
[WS-ADR-0004](0004-common-knowledge-and-prompt-surfaces.md). Their remaining owner,
document and approval contracts continue to apply. It does not supersede their
whole documents or rewrite their accepted text.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 현재 맥락과 결정 동인

##### Problem and Drivers

The previous delivery model combined local editing and index checks with
hosted QA and per-main-push SHA tags. Hosted full QA was later removed, leaving
its `NOT_RUN` evidence, an isolated hosted check and now-obsolete job
projections. A tag-triggered changelog artifact does not provide committed
release history. Small document edits also select broad checks whose
implementation-regression purpose differs from content conformance.

##### Decision Scope

The request owner now selects local QA, removal of obsolete or duplicate
execution after coverage transfer, and one SemVer tag/Release producer with
main release notes prepared through a PR. Working exact-index isolation,
bounded execution and sound result reuse should survive that change. The
repository's actual purpose is GitOps desired state, bootstrap
assets and external-service interfaces; other workspaces do not become test
targets merely because the same general request names them.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

- Keep local and hosted full QA at every delivery stage. This preserves an
  independent hosted observation but retains repeated work and conflicts with
  the selected local execution model.
- Remove failing or slow checks without transferring their unique rules.
  This reduces runtime but loses ongoing protection and obscures actual
  failures; consumer and coverage disposition are required instead.
- Run one full local suite for every edit and commit. This is simpler to
  select but makes routine document work depend on unrelated regressions and
  repeats the same successful leaves.
- Remove the whole evaluation evidence domain with its obsolete grader. This
  reduces maintained surfaces but loses the requested comparison and review
  capacity. Retain the evidence domain and its forms without recurring grading.
- Retain separate per-push SHA-tag and release producers. This preserves the
  old publication path but splits release identity and changelog ownership.
- Synchronize Issue, Spec, Task and Project bodies and statuses both ways.
  This provides editable copies but makes the authoritative execution state
  ambiguous and adds reconciliation machinery without a distinct owner.

##### Trade-offs

The costs and the reason each option was excluded are stated with that option under Considered Options.

#### 선택된 결정과 이유

##### Chosen Option

<a id="one-local-validation-graph"></a>

**One local validation graph**

The existing validation registry owns local gate identity, argv, affected
selection and profiles. Quality policy owns evidence classes, budgets, reuse
and delivery meaning; each validator owns its independent failure rule.
Checks cover document forms, templates, frontmatter, relations, links and
lifecycle, plus contracts for the repository's actual platform and tooling
surfaces. Reusable regression tests demonstrate those admitted contracts;
Spec or Task identities and past inventory counts are not recurring success
criteria.

Ordinary document edits select content conformance. A validator or shared
implementation change selects its meaningful named behavioral and
security regressions and affected purpose gates. The later user-directed
retirement removes the long local full/ci sweep and blanket unit discovery
from completion, including global QA-contract changes. An explicit audit
selects bounded named checks for its actual purpose and input rather than
reinstating the sweep. Required tools, execution time, output limits and
native execution approval are resolved before implementation.

Editing uses focused and affected checks. Logical commits validate the exact
index, required lint and format on that final index immediately before commit,
and the actual Commitizen message. Push is transport, and integration or
postmerge checks refresh only evidence whose input changed. A successful leaf
is reused only for identical declared bytes, configuration, tool identity,
scope, mode, trust and relevant base/history. Path equality alone is
insufficient. Parsing and Git reads may be shared within one run without
creating another state owner or weakening failure diagnostics.

The hosted `ci-summary` job owns branch metadata validation and its
branch-policy verdict. Missing metadata, an invalid PR base or source branch,
or an unexpected event/ref fails closed; PR branch policy is not applicable
on main. A separate hosted PR style check may run the same declared style
rules against its distinct merge SHA/run; it does not inherit local PASS.
Historical hosted full, unit and document-content QA stay `NOT_RUN` when
unexecuted and do not become current completion gates when the metadata
summary or style check succeeds. Deployment style
evidence requires an actual deployment workflow and run. Actual remote
required checks remain an observed external boundary.

**Coverage transfer before retirement**

Retire proven one-off, legacy, deprecated, duplicate, conflicting and
excessive execution by transferring each unique ongoing rule, removing its
caller and registration, then removing dedicated helpers, fixtures and tests.
Keep necessary results in the existing Task or historical evidence owner.
Do not create a replacement inventory ledger or a new test suite tied to this
Spec's identifiers.

The archive is unvalidated ([WS-ADR-0008](./0008-unvalidated-archive.md)), so
no recurring archive check or archive regression exists. A fixed migration
census or cutover completion proof is historical evidence unless a distinct
current consumer requires it. Prior failures or `NOT_RUN` results are not
rewritten.

**Retain evaluation evidence without recurring grading**

The fixed root-level evaluation corpus, the standalone grading runner and
its recurring registration are retired. The continuing evidence responsibility
belongs to `.agents/evaluations/` and its form responsibility to Stage 99. The
package holds `harnesses/`, `templates/`, `README.md` and `results.md` and no
runner; [WS-ADR-0005](0005-agent-contract-and-resource-ownership.md) clause 5 names
this owner, and the retired grading path is not reactivated.

Keep `.agents/evaluations/` as the evidence domain for actual comparisons of
the same task without and with a Skill. Harness task definitions, paired raw
outputs and scores remain distinct; `results.md` alone owns representative
aggregate scores, status, reviewer and date. Stage 99 owns their bounded
profiles and canonical forms, and the local templates router links to that
single form owner. Raw outputs are preserved as observations without format
rewrites; existing secret and safe-path controls still apply.

The common Skill index retains membership authority and common governance
retains evaluation procedure and stop conditions. Only actual evaluation
cycles update the outputs, scores and aggregate, with granularity, trial count,
signals, grader and criterion IDs, partial-score reasons and human calibration
recorded in the score. A representative aggregate requires its task, complete
paired outputs and score. Missing observations remain gaps, and changed
contracts require current criteria and distinct new evidence.

Retire the fixed synthetic grading runner and its recurring QA registration
after consumer disposition while retaining this evidence capacity. Existing
document gates check the authored profiles, links and relationships; they do
not grade outputs, validate scoring accuracy or establish full Skill coverage.
Supplied Skill contracts are reference inputs until separately admitted by
their current owners. Synthetic comparisons establish no native automatic
selection, actual command execution, authorization or runtime enforcement.

**One release producer and compatibility contract**

Retain Commitizen as the authored message contract through `.cz.toml` and
`.gitmessage`, with explicitly bounded generated-message exceptions. The
local `scripts/release.py` surface is the sole SemVer tag and GitHub Release
producer. It prepares main release notes in `CHANGELOG.md` on a
release-preparation branch for a main-targeted PR. Development pushes do not
publish versions or generate a competing changelog owner.

Publication binds one reviewed main commit, strict SemVer value, committed
changelog content and Release/tag identity. It refuses a nonmain source or
conflicting existing tag, never moves tags and never repeats QA as part of
publishing. Required assets are attached to the draft before publication, so
the sequence supports immutable Releases without claiming that the remote
setting is enabled. Existing `main-<full SHA>` refs stay historical and are
not moved or republished.

The public compatibility contract consists of supported CLI commands and
options, machine JSON schemas, governed document profiles and frontmatter,
GitOps desired state and external-service interfaces. For released 1.0-or-later
contracts, incompatible changes raise major, compatible additions raise minor
and compatible corrections raise patch. The operator chooses the initial 0.y
version and compatibility promise from reviewed release scope; the commit log
does not authorize an arbitrary first release. The release identifies the
repository contract rather than certifying deployment or runtime acceptance.

**Work and publication evidence**

Issues own requests and priorities, Specs own acceptance contracts, Tasks own
execution and actual evidence, and Projects display work. One-way metadata
and links connect these owners; complete Spec/Task copies and bidirectional
status overwrites are excluded. Remote field updates and Release publication
remain actual external operations with their applicable authority and evidence.

##### Authority and Effect

This record names no separate approver or approval date; its lineage is recorded under Lifecycle Traceability below and its effect is stated under Chosen Option.

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [WS-ADR-0002](0002-current-corpus-retention-and-validation-ownership.md) | Scoped amendment: local QA selection and delivery replace the CI-projection obligation; the single validation registry and remaining ownership contracts continue | N/A — no current Spec package |
| [WS-ADR-0004](0004-common-knowledge-and-prompt-surfaces.md) | Scoped amendment: local validation and explicit release ownership; common governance and provider boundaries continue | N/A — no current Spec package |
| [WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md) | Updated structural view; no whole-document supersession | N/A — no current Spec package |
| [WS-ADR-0005](0005-agent-contract-and-resource-ownership.md) | Scoped amendment: the exclusive evaluation runner it assigned to `.agents/evaluations/` is retired; the evidence domain and its forms continue | N/A — no current Spec package |

#### 긍정적·부정적 영향 및 후속 조치

##### Impacts

**Explicit Non-goals**

This decision does not change live Kubernetes, Argo CD, the OpenBao secret
backend (PROD-ADR-0012),
cloud or external service state, provider trust or credentials. It does not rewrite completed
Tasks, accepted predecessor decisions or existing tags. It does not create a
Release document family, a parallel QA registry or a competing progress ledger
of execution state; the work residue ledger of
[WS-ADR-0014](./0014-work-residue-ledger-amendment.md) is not one. It does not assert that local success satisfies
unobserved remote protection, nor weaken an observed native restriction.

Each delivery stage has an explicit responsibility, and small edits avoid
unrelated regression discovery. Release history has one committed owner and
one publisher. Preserved input identity and ongoing integrity contracts keep
the reduction reviewable and reversible through ordinary forward corrections.

Evaluation records remain reviewable without making every development change
run a synthetic grader. Maintainers must arrange actual paired trials and
scoring when an evaluation is needed; document conformance alone cannot show
that a Skill improves results or replace human calibration.

The repository gives up independent hosted full, unit and document-content QA
and per-push hosted attestation; hosted PR style remains a distinct final
defense for its own input.
Maintainers must provide local tools and retain meaningful local evidence.
Affected selection and reuse require accurate dependencies; a mistake can
omit a necessary check, so changes to that graph need focused refusal cases,
named unit regressions and the affected purpose gates. Release
publication still depends on authenticated remote state, and any existing
server-required checks need an explicitly observed transition.

##### Follow-up

No follow-up work or re-review condition is recorded in this decision; the work it excludes is listed under Explicit Non-goals in Impacts.

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

The decision applies the single-owner and retirement requirements
REQ-0003-FR-0001, REQ-0003-FR-0016, REQ-0003-FR-0024 and REQ-0003-FR-0030;
the delivery and evidence requirements REQ-0003-FR-0005, REQ-0003-FR-0017,
REQ-0003-FR-0018, REQ-0003-FR-0026 and REQ-0003-NFR-0002; the unvalidated-archive boundary
REQ-0003-FR-0027; release requirement REQ-0003-FR-0029; paired evaluation
requirement REQ-0003-FR-0031; and consumer migration
REQ-0003-IF-0001 in [REQ-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md).
[WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md) carries
the structural view.

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
