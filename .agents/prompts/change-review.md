---
title: "Change Review Prompt Contract"
version: "1.2.0"
type: "governance/prompt"
status: "active"
owner: "platform"
updated: "2026-12-23"
---

# Change Review Prompt Contract

## 내용 계약

### 본문과 규칙

#### Overview

Identifier `change-review`. Assemble a review request for the actual candidate
before commit or handoff. Judge the change against the current requirement and
its consumers, not the author's expected conclusion.

The builder collects only uncommitted differences. For a commit or pull request
candidate, the requesting author supplies the base-to-candidate diff.

#### Authority Boundary

This lens grants no write access and names no reviewer role. The agent registry
keeps permission classes; the approval policy keeps protected actions.

#### Inputs

| Input | Command | Why it is needed |
| --- | --- | --- |
| Local difference | `git diff` | The unstaged subject of the review |
| Staged difference | `git diff --cached` | The staged subject of the review |
| Changed path set | `git status --porcelain` | The owner boundaries touched, staged and unstaged |
| Whitespace check | `git diff --check` | Defects a reviewer should not find by eye |

The subject inputs are `Local difference` and `Staged difference`. When both
are empty the contract refuses.

The requesting author supplies once what Git cannot
([QUAL-R055](../../docs/00.workspace/04.quality/0001-quality.md#requirements)):

- the current user request, applicable Spec and design, acceptance IDs, and the
  behavior expected of affected consumers;
- the candidate and its base: branch, commit when one exists, changed paths and
  the full diff;
- the risk class with its reason (QUAL-R016), affected permissions and approved
  cost limits;
- for a governance, role, skill or provider change, the GitOps or
  infrastructure consumers it affects, or `none`; the reviewer checks that
  statement against `gitops/` and `infrastructure/`;
- checks observed on the candidate with their snapshot, known failures and
  unobserved scope; the reviewer does not rerun a check to repeat a PASS;
- for a re-review, the reviewed commit, the earlier findings and the
  `scripts/review_delta.py` result (QUAL-R054);
- the review surface and its source-write evidence when required.

Start a fresh context without the author's verdict or self-evaluation. A
medium-risk review needs a non-implementer. A high-risk review also needs
domain expertise and the verified read-only boundary of QUAL-R015, run through
the [independent review environment](../../docs/00.workspace/05.environment/0002-independent-review-environment.md).
Do not send one unchanged candidate to two paid providers by default.

#### Output

One finding per root cause, most severe first. Each gives:

- the file and line, and the defect in one sentence;
- the concrete condition under which it goes wrong;
- a grade under QUAL-R019 and QUAL-R053: `BLOCK`, `FIX`, or `NOTE` when no
  failure condition exists. Record an unproven suspicion with its uncertainty,
  never as `BLOCK`.

State plainly when there is no `BLOCK`. Close with the exact candidate and scope
reviewed, the review surface, enforcement (`enforced`, `failed`, `unobserved`,
`unsupported`), the source-write result (`denied`, `allowed`, `unobserved`) and
what was not verified. A verdict is neither an execution grant nor user
acceptance.

#### Validation

Check each finding against the candidate and its consumers before acting on it;
discard one that neither supports, but escalate a security suspicion to its
owner (QUAL-R053). A finding on an unchanged consumer names the
change that causes it. After a repair, recheck only the semantic delta and the
findings it touches (QUAL-R054).

#### Refusal Conditions

Refuse in these cases, which the builder cannot detect:

- The candidate includes an untracked file (`??`) whose content was not
  supplied; no difference shows it. Ask for the content or a commit candidate.
- The request wants a verdict on live cluster, hosted or provider-runtime
  behavior, which a local difference cannot establish.
- The review would read content the approval boundary excludes, such as
  credentials or environment dumps.

## 관계와 출처

### 관련 문서

- [Common Prompt Contracts](README.md)
- [Agent Responsibilities](../roles/README.md)
- [Quality and Evidence Policy](../../docs/00.workspace/04.quality/0001-quality.md)
