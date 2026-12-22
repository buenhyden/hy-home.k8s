---
title: "Documentation Update Prompt Contract"
version: "1.1.0"
type: "governance/prompt"
status: "active"
owner: "platform"
updated: "2026-12-23"
---

# Documentation Update Prompt Contract

## 내용 계약

### 본문과 규칙

#### Overview

Identifier `doc-update`. Assemble the request that finds the canonical owner of
a changed statement and proposes a difference against it, so the correction
lands in one document instead of several copies.

#### Authority Boundary

This contract shapes a request and grants no write. The Stage 99 registry and
the [document authoring policy](../../docs/00.workspace/03.process/0002-document-authoring.md)
own profiles, sections and lifecycle states.

#### Inputs

| Input | Command | Why it is needed |
| --- | --- | --- |
| Changed path set | `git status --porcelain` | The owners the change touches |
| Local difference | `git diff` | The unstaged text that made a statement untrue |
| Staged difference | `git diff --cached` | The staged text that made a statement untrue |
| Owner candidates | `git ls-files docs/README.md 'docs/**/README.md' '.agents/*.md' '.agents/**/*.md'` | The routers that name canonical owners |

The subject input is `Changed path set`. When it is empty the contract
refuses. An untracked path (`??`) appears in no difference; read that file
unless the approval boundary excludes it.

Find the owner through the [domain index](../knowledge/domains.md), or the
[project map](../knowledge/project-map.md) for a repository folder. Then open
only the router and the owner it names, not every candidate.

#### Output

A proposed difference against one named owner path, with the reason the
statement changed. When several documents state the same fact, name the single
owner and the duplicates to remove instead of editing each copy. Keep the
owner's language and update its `version` and `updated` fields when it has them.

#### Validation

The document contract registry and the Markdown profile validator judge the
target path; the link and owner validator also judges a changed route.

#### Refusal Conditions

Refuse in these cases, which the builder cannot detect:

- No owner can be resolved. Decide the owner before writing text.
- The target is a retired subject, a file under unvalidated `docs/98.archive/`,
  or Git history, none of which is rewritten.
- The change would need reading credentials, secrets or environment dumps.
- The proposal would create a second document stating the same contract.

## 관계와 출처

### 관련 문서

- [Common Prompt Contracts](README.md)
- [Document Authoring](../../docs/00.workspace/03.process/0002-document-authoring.md)
- Document profiles and templates (`docs/99.templates/README.md`)
