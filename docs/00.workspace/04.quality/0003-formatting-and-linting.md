---
title: "Formatting and Linting Policy"
version: "3.0.1"
type: "workspace/quality-standard"
status: "active"
owner: "platform"
updated: "2026-12-19"
artifact_id: "WS-QUA-0003"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-13"
---

# Formatting and Linting Policy

## 문서 개요

### 목적과 독자

Workers and reviewers use Formatting and Linting Policy for the rules in its stated scope.

### 책임과 적용 범위

적용 범위는 [품질 속성과 위험 등급](#품질-속성과-위험-등급)에, 규칙과 단계별 검증은 [단계별 검증 매트릭스](#단계별-검증-매트릭스)에, 예외와 한계는 [실패 처리 및 예외 기준](#실패-처리-및-예외-기준)에 둔다.

This policy owns which tool covers which file type, where a shared byte rule
is declared, and the discipline for suppressing a rule. It does not own lane,
result, or completion order, which belong to [quality](0001-quality.md); validator
selection, which belongs to the validation-surface registry; or the rules
inside a tool's own configuration. Terminal-document immutability belongs to
[document lifecycle](../03.process/0003-document-lifecycle.md).

- [Quality Policy](0001-quality.md)
- [Document Lifecycle Policy](../03.process/0003-document-lifecycle.md)
- [Git Policy](../03.process/0004-git.md)

**Responsibilities**

Responsibilities are stated under Owner and Requirements.

## 내용 계약

### 입력과 전제

Read the current request, owner and rule conditions before applying this policy.

### 본문과 규칙

#### 품질 속성과 위험 등급

<a id="purpose-and-scope"></a>

Each formatting and linting rule has one semantic owner. Git normalization,
editor hints and hook delivery may project that rule for their distinct jobs,
and each suppression states why it exists. A configuration file that no tool
reads is not a convention; it is drift that reads like one.

<a id="applies-to"></a>

`.gitattributes` owns Git text and line-ending normalization.
`.pre-commit-config.yaml` owns hook integration, including pinned revisions,
stages, arguments and exclusions. Its local staged and selected manual QA
invocations share the same rule owner; the hosted `ci-summary` job is not a
formatter. The separate PR-only `style-pr` job invokes both the selected style rule (`validate-selected-style.py`) and the selected non-style security/syntax hooks (`validate-selected-nonstyle.py`) from the reviewed base against its own merge input. The job also reports separately selected
hosted purpose and document-content checks under [QUAL-R006](0001-quality.md#requirements);
none of these results certifies a local QA run. `.editorconfig` reaches editors only and proves nothing
about committed bytes.

**Exclusions**

Exclusions of files from formatters and linters are stated under Requirements.

#### 단계별 검증 매트릭스

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| FMT-R001 | Always | Keep one semantic owner for each rule. Project it only where a complementary layer needs it: `.gitattributes` for Git normalization, `.editorconfig` for editor hints, and hook or tool configuration for validation and rewriting. Mirrored values across those layers are not separate rules; document their purpose and validate that the committed result agrees. | Semantic review | none |
| FMT-R002 | For an ordinary authored document or README router edit | For an ordinary authored document or README router edit, select only the applicable document-facing style rules on changed files. Keep the common diff and commit-message checks and the active hook chain; do not add shell, Python, infrastructure or whole-tree formatting merely because the file is Markdown. A change to a formatting rule or hook configuration needs its own focused contract regression under [quality](0001-quality.md#ordinary-document-selection). | `document-contract-tests` | none |
| FMT-R003 | Always | The selected lint and format rules form the `selected-style` gate. This policy owns only which tool enforces which rule; when and how often the gate runs, which snapshot it reads, and how a local, hosted or deployment result stays distinct belong to [quality](0001-quality.md#validation-lane-contract). Document form, language and the common envelope belong to [document authoring](../03.process/0002-document-authoring.md#requirements). | `selected-style` | none |
| FMT-R004 | When the last target of a tool disappears | Keep no configuration for a file type the repository does not contain. When the last target of a tool disappears, remove the tool and its configuration in the same change rather than leaving an unread file. | Semantic review | none |
| FMT-R005 | Always | Do not add a second tool that enforces a rule an existing tool already enforces. Extend the owner instead. | Semantic review | none |
| FMT-R006 | When the projection preserves an ownership boundary; before raising a tool revision | Explicitly declare file types or rules when that projection preserves an ownership boundary. A pinned tool may intentionally retain reviewed defaults. Before raising its revision, measure default changes, check whether they widen the rule set or claim another tool's file type, and validate the resulting corpus behavior before accepting the upgrade. | Semantic review | none |
| FMT-R007 | Always | Scope a rule by capability, not by exclusion. Prefer configuring a checker to understand a file shape over excluding the tree that has that shape. | Semantic review | none |
| FMT-R008 | Always | State a cause for every suppression and classify it as a deliberate authoring convention, a rule blocked by documents the lifecycle policy forbids editing, or living debt to be retired by fixing the documents. A bare disabled rule hides which of the three it is. | Semantic review | none |
| FMT-R009 | Always | Linters report. Shfmt, Ruff format and whitespace hooks rewrite their input files. QA runs them inside an isolated snapshot, detects changed bytes and fails without modifying the source tree/index. An explicitly approved fix uses the same pinned hooks with `--files` naming only reviewed source paths; inspect the diff, restage and refresh the affected evidence afterward. | `selected-style` | none |
| FMT-R010 | Always | ShellCheck and shfmt cover shell scripts under `scripts/`, `infrastructure/` and both provider hook directories, plus the extensionless `scripts/githooks/` entries (`pre-commit`, `commit-msg`, `pre-push`). Ruff's explicit Python type restriction keeps Markdown with its own reporting linter. | `.pre-commit-config.yaml` | none |
| FMT-R011 | Always | Never suppress a rule for a whole file when the conflict is one rule. A whole-file exemption silently drops every other rule on that file. | Semantic review | none |
| FMT-R012 | Always | Exclude `docs/98.archive/` from every auto-fixing formatter and from Markdown lint: it is unvalidated history. The three whitespace hooks share one hook-local exclusion for it, which also covers the raw paired-trial outputs `.agents/evaluations/harnesses/*/baseline.md` and `with-skill.md` (Markdown lint ignores the same files). Secret scanners are not excluded. | `.markdownlint-cli2.yaml` | none |

| Rule ID | Level | Status |
| --- | --- | --- |
| FMT-R001 | required | active |
| FMT-R002 | required | active |
| FMT-R003 | required | active |
| FMT-R004 | required | active |
| FMT-R005 | required | active |
| FMT-R006 | required | active |
| FMT-R007 | required | active |
| FMT-R008 | required | active |
| FMT-R009 | required | active |
| FMT-R010 | required | active |
| FMT-R011 | required | active |
| FMT-R012 | required | active |

#### 실패 처리 및 예외 기준

Exception and escalation conditions are stated under Requirements.

**Approval and Review**

Approval and review conditions are stated under Requirements.

A suppression is measured in a copy of the tracked corpus, not in the working tree, so a finding confined to terminal documents cannot be retired by editing and is only classified. The result holds for the measured hook revision and document states, and must be re-measured when a blocking document changes state or a hook revision moves. The hosted `ci-summary` job is not a formatter.

## 적용과 확인

### 적용 방법

Apply the rule, enforcement and exception clauses in the payload together.

Measure a suppression before changing it: remove it in a copy of the tracked
corpus outside the working tree, run the tool over that copy, and classify
each finding by the lifecycle status of the document holding it. Findings
confined to terminal documents cannot be retired by editing; findings in
current documents can. Re-measure when a blocking document changes state or
when a hook revision moves, and record the result in the owning Task.

### 확인 기준

Check named enforcement on actual input and report its evidence level accurately.

This policy changes as a governed-document change under the work lifecycle and the document lifecycle policy, with no adoption step of its own; if it needs one, state it here.

## 관계와 출처

### 관련 문서

The ownership and related documents in the payload link adjacent owners.

### 외부 근거

Repository decisions and cited sources support these rules; external sources alone grant no authority.
