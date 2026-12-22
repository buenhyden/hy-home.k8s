---
title: "Documentation Update Prompt Contract"
version: "1.0.6"
type: "governance/prompt"
status: "active"
owner: "platform"
updated: "2026-12-22"
---

# Documentation Update Prompt Contract

## 내용 계약

### 본문과 규칙

#### Overview

Identifier `doc-update`. Assemble the request that locates the canonical owner
for a change and proposes a difference against it, so a correction lands at the
one document that owns the statement instead of being copied into several.

#### Authority Boundary

Profile selection, section contracts and lifecycle states belong to the Stage 99
registry and the document authoring policy. This contract routes a request to
them; it defines no form and overrides no profile.

#### Inputs

| Input | Command | Why it is needed |
| --- | --- | --- |
| Changed path set | `git status --porcelain` | Identifies which owners the change touches |
| Local difference | `git diff` | Shows what statement became untrue |
| Owner candidates | `git ls-files docs/README.md 'docs/**/README.md' '.agents/*.md' '.agents/**/*.md'` | Supplies the routers that name canonical owners |

The subject input is `Changed path set`. When it is empty the contract
refuses, because no statement has changed owner.

#### Output

A proposed difference against one named owner path, with the reason the
statement changed. Where more than one document states the same fact, the
output names the single owner and the duplicates to remove rather than editing
each copy.

#### Validation

The proposal is judged by the document contract registry and the markdown
profile validator on the target path, and by link and owner validation when it
changes a route. Retired subjects are not rewritten to match a new form.

#### Refusal Conditions

The builder's enforcement scope is stated in the [prompts README](README.md#inputs-and-outputs);
the requesting agent enforces the remaining conditions below.

- No owner can be resolved for the statement, which means the owner must be
  decided before the text is written.
- The target is a retired subject, a file under
  unvalidated `docs/98.archive/`, or Git history, none of which is rewritten.
- The proposal would create a second document stating the same contract.

## 관계와 출처

### 관련 문서

- [Common Prompt Contracts](README.md)
- [Document Authoring](../../docs/00.workspace/03.process/0002-document-authoring.md)
- Document profiles and templates (`docs/99.templates/README.md`)
