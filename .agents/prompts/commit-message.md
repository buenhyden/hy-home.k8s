---
title: "Commit Message Prompt Contract"
version: "1.0.5"
type: "governance/prompt"
status: "active"
owner: "platform"
updated: "2026-12-22"
---

# Commit Message Prompt Contract

## 내용 계약

### 본문과 규칙

#### Overview

Identifier `commit-message`. Assemble the request that produces a Conventional
Commit draft for work already staged. The draft is a proposal the user accepts,
edits or discards; nothing in this contract commits, amends or stages.

#### Authority Boundary

This contract shapes a request. It grants no permission to commit, and it does
not restate the Git policy that owns commit scope and history rules. The
builder that reads it runs only the commands named below.

#### Inputs

| Input | Command | Why it is needed |
| --- | --- | --- |
| Staged difference | `git diff --cached` | The subject of the message; the working tree is deliberately excluded |
| Staged path set | `git diff --cached --name-only` | Lets the draft name the owner boundary the change sits in |
| Current branch | `git rev-parse --abbrev-ref HEAD` | Supplies the active work context |

No other command is declared, and the builder runs no command outside this
list.

The subject input is `Staged difference`. When it is empty the contract
refuses and no draft is produced.

#### Output

One Conventional Commit message: a `type(scope): summary` subject in the
imperative, with optional scope. The type is one of the `.cz.toml`
`schema_pattern` types: `feat`, `fix`, `refactor`, `style`, `docs`, `test`,
`build`, `ci`, `perf`, `revert`, `chore`, `release`, `deps`. Use `type!:` or `type(scope)!:` only when the
staged change actually breaks the public contract; a
`BREAKING CHANGE:` or `BREAKING-CHANGE:` footer can describe that impact.
Unicode subject text, type capitalization and final punctuation are allowed
by the `.cz.toml` authored grammar. The subject must contain nonblank text
without embedded header line breaks; subject length and capitalization are
guidance rather than extra gates. Include a body for a
reason not obvious from the subject. Invent no trailing metadata or evidence
the staged difference does not show.

#### Validation

The draft is judged by Commitizen using [`.cz.toml`](../../.cz.toml).
Generation is not validation. Selected staged file QA checks the exact index;
the separate paired commit-msg checks validate the actual candidate message. A PR
title or hosted `style-pr` result is no substitute for that check, including
for a merge commit message. Follow
the [Git policy](../../docs/00.workspace/03.process/0004-git.md)
for validating the actual candidate message and observing active hooks;
workstation configuration is Task evidence, never a shared policy assumption.

#### Refusal Conditions

The builder's enforcement scope is stated in the [prompts README](README.md#inputs-and-outputs);
the requesting agent enforces the remaining conditions below.

- The staged difference is empty. No draft is produced, because a message
  describing nothing is worse than no message.
- A commit message the user has already written is present. The contract never
  rewrites an authored message.
- The request would require reading unstaged or untracked content to describe
  the change.

## 관계와 출처

### 관련 문서

- [Common Prompt Contracts](README.md)
- [Git Policy](../../docs/00.workspace/03.process/0004-git.md)
- [Prompt input builder](../../scripts/prompt-input.py)
