---
title: "Commit Message Prompt Contract"
version: "1.0.6"
type: "governance/prompt"
status: "active"
owner: "platform"
updated: "2026-12-23"
---

# Commit Message Prompt Contract

## 내용 계약

### 본문과 규칙

#### Overview

Identifier `commit-message`. Assemble the request for a Conventional Commit
draft of work already staged. The user accepts, edits or discards the draft.

#### Authority Boundary

This contract shapes a request and grants no permission to stage, commit or
amend. The [Git policy](../../docs/00.workspace/03.process/0004-git.md) owns
commit scope and history rules.

#### Inputs

| Input | Command | Why it is needed |
| --- | --- | --- |
| Staged difference | `git diff --cached` | The only subject; the working tree is deliberately excluded |
| Staged path set | `git diff --cached --name-only` | Lets the draft name the owner boundary |
| Current branch | `git rev-parse --abbrev-ref HEAD` | The active work context |

The subject input is `Staged difference`. When it is empty the contract
refuses.

#### Output

One message: `type(scope): summary`, scope optional, imperative and specific,
preferably under 72 characters.

- **Type**: `feat`, `fix`, `refactor`, `style`, `docs`, `test`, `build`, `ci`,
  `perf`, `revert`, `chore`, `release` or `deps`.
- **Breaking change**: add `!` before the colon, or a `BREAKING CHANGE:` footer,
  only when the staged change breaks a public contract.
- **Body**: after one blank line, and only for a reason the subject does not
  make obvious.

State only what the staged difference shows; invent no evidence, issue number
or trailer. When it holds unrelated changes, say so and propose a split.

#### Validation

A draft is not a validated message. The commit-msg hooks judge the actual
message against [`.cz.toml`](../../.cz.toml), which owns the full grammar; the
Git policy states how to check a message no hook covers.

#### Refusal Conditions

The builder already refuses an empty subject and an input that fails, times
out, exceeds its limit or is not UTF-8. Refuse these yourself:

- The user has already written a message. Never rewrite an authored message.
- Describing the change would need unstaged or untracked content.

## 관계와 출처

### 관련 문서

- [Common Prompt Contracts](README.md)
- [Git Policy](../../docs/00.workspace/03.process/0004-git.md)
- [Prompt input builder](../../scripts/prompt-input.py)
