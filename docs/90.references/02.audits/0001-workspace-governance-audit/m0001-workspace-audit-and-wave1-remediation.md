---
title: "66-Item Workspace Governance Audit and Wave 1 Remediation"
version: "0.1.0"
type: "reference/audit"
status: "draft"
owner: "platform"
updated: "2027-01-01"
artifact_id: "AUD-0001-m0001"
---

# Reference: 66-Item Workspace Governance Audit and Wave 1 Remediation

## 문서 개요

### 목적과 독자

This Stage 90 audit member records the dated 66-item workspace governance audit of `hy-home.k8s` (`2026-12-31`, baseline `main` `9f61e4805`), its common versus repository-specific classification for cross-repository alignment with `Project-Template`, the Wave 1 repository-specific remediations committed on branch `antigravity/wave1-k8s-fixes` (`506261b9a` and `b52958285`), and the remaining deferred boundaries. Maintainers, `Project-Template` integrators, reviewers, and AI agents consume this record as factual evidence.

### 책임과 적용 범위

This audit member owns only the observed repository state, executed local verification results, and dated classification of findings and deferrals. It never defines active policy, runtime permissions, approval authority, or deployment readiness; canonical owners under `docs/00.workspace/`, `docs/01.requirements/`, `docs/05.operations/`, and `.agents/` retain sole normative authority.

## 내용 계약

### 입력과 전제

- Audit baseline: `main` commit `9f61e4805` (observed `2026-12-31`, synced with `origin/main`).
- Wave 1 remediation commits: `506261b9a` and `b52958285` on branch `antigravity/wave1-k8s-fixes` (observed `2026-12-31` to `2027-01-01`).
- Cross-repository alignment decisions received from `Project-Template`: `D1-A` through `D4-A` and `R1` through `R3`.
- Local validation runtime: `$HOME/.venvs/hyhome-validation/bin/python` (Python `3.14.11`).

### 본문과 규칙

#### Scope

##### Subject

This assessment covers the `hy-home.k8s` workspace governance surface across seven domains totaling 66 checklist items: Workspace Common (2), AI Agent (32), CI/CD (6), QA and Testing (4), Development and SDLC (4), Policy (3), and Documentation (15). Maintainers need a durable, dated baseline separating completed Wave 1 repository-specific defect fixes from items held under `SAFE-R004` or deferred to Wave 2 (`D4-A`, `Project-Template` `SPEC-0053` to `SPEC-0060`).

###### Reference Type

This document is a dated repository assurance assessment (`reference/audit`, `AUD-0001-m0001`) informing `hy-home.k8s` Wave 1 PR review, `SAFE-R004` operator disposition decisions, and Wave 2 common-standard synchronization with `Project-Template`.

###### Authority Boundary

This record can establish only repository-static file inspection, local test and QA command execution results on observed snapshots, and one live local Antigravity artifact-write observation. It cannot establish hosted GitHub Actions execution (`ci-summary`, `style-pr`), live k3d or Argo CD or OpenBao cluster state, raw secret values, or paired `noSkill` versus `withSkill` agent evaluation truth.

##### Read Coverage

The audit inspected tracked governance, agent, CI, QA, policy, and documentation files in `/home/hyunyoun/data/hy-home.k8s` on `2026-12-31`, followed by Wave 1 implementation and verification on `2026-12-31` to `2027-01-01`. Live cluster mutations, secret file contents (`.env`, `secrets/`), and external remote repository mutations were excluded.

###### Criteria and Inspected Surface

| Criterion | In-scope surface |
| --- | --- |
| Workspace and agent boundary separation (Common 01-02) | `docs/00.workspace/`, `.agents/`, `docs/99.templates/01.contracts/governance-ownership.json`, root and folder `AGENTS.md` / `CLAUDE.md` |
| AI agent runtime, hooks, memory, routing, and providers (AI Agent 01-32) | `.agents/{governance,roles,skills,prompts,knowledge,config,evaluations,providers,agents,hooks.json}`, `.claude/`, `.codex/`, `scripts/{workspace_memory,session_capture,session_analysis,request_brief,provider_write_guard,antigravity_hook,edit_feedback,work_parallel,work_forecast,work_observe,validate-agent-governance}.py` |
| CI/CD, QA, testing, and SDLC delivery (CI/CD 01-06, QA 01-04, SDLC 01-04) | `.github/workflows/*.yml`, `.pre-commit-config.yaml`, `.cz.toml`, `scripts/{qa,run-validation-lane,run-contract-tests,githooks/*}.py`, `scripts/validation/registry.json`, `docs/00.workspace/{03.process,04.quality,05.environment}/` |
| Security, version cooldown, and file naming policy (Policy 01-03) | `.gitleaks.toml`, `.secrets.baseline`, `.github/{dependency-policy.json,dependabot.yml,SECURITY.md}`, `scripts/{check-secret-handling.sh,validate-vault-eso-contracts.py,validate-github-actions-security.py,validation/dependency_release_age.py,check-upstream-versions.py,document-generator.py}` |
| Documentation, templates, lifecycle, and language contracts (Docs 01-15) | `docs/99.templates/{registry.json,01.contracts/*,02.templates/**}`, `docs/98.archive/`, `scripts/{document_contracts,document_language,document_lifecycle,validate-markdown-profiles,validate-document-lifecycle,validate-links-and-owners}.py` |

###### Sources

- Primary repository baseline: `hy-home.k8s` `main` `9f61e4805` (observed `2026-12-31`).
- Wave 1 local commits: `506261b9a` and `b52958285` on `antigravity/wave1-k8s-fixes` (observed `2026-12-31` to `2027-01-01`).
- Unmerged local worktree observed read-only: `.worktrees/design-package-spec` (`claude/design-place-decision`, commit `93a561f5e`, observed `2026-12-31`).

#### Findings

Observations below are kept strictly distinct from remediation verdicts and deferral boundaries. Across the 66 audited items, 32 items classify as pure common (`Project-Template`), 34 items classify as mixed common-plus-overlay, and 0 items require an independent non-standard core. Repository-specific assets to preserve as `hy-home.k8s` overlays comprise 4 roles (`k8s-implementer`, `gitops-reviewer`, `network-reviewer`, `observability-reviewer`), 6 K8s/GitOps skills, K8s/ESO/Conftest/k3d/upstream-chart validators, K8s native deny rules, `WS-ADR-0007` (`main`-only), `SAFE-R016` (CI-only), `WS-AD-0005`, `01.project/0001-glossary.md`, `05.environment/0003`, and Stage 05 policies `POL-0001` to `POL-0005`.

##### Evidence

| Observation | Source and input | Result |
| --- | --- | --- |
| TDD Red check before `antigravity_hook.py` fix | `"$HOME/.venvs/hyhome-validation/bin/python" -m unittest tests.test_antigravity_hook` on `9f61e4805` | Expected FAIL (2 failures: artifact dir path and `Edits` arg denied) |
| Focused unit regressions after Wave 1 code edits | `"$HOME/.venvs/hyhome-validation/bin/python" -m unittest tests.test_antigravity_hook tests.test_document_generator tests.test_dependency_release_age tests.test_check_upstream_versions tests.test_validate_ci_python_contract` | PASS (`159 tests`, `41.7s`) |
| Document language unit regressions | `"$HOME/.venvs/hyhome-validation/bin/python" -m unittest tests.test_document_language` | PASS (`35 tests`, `5.8s`) |
| Python static type check (`ty`) | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/validate-python-types.py --root .` | PASS (`0 findings` after fixing `language_payload` default argument) |
| Local affected QA for commit `506261b9a` | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick` over 32 changed paths | PASS (`gates=24`, `rc=0`) |
| Local staged QA and commit-msg hooks for `506261b9a` | Active `pre-commit` (`staged-qa`) and `commit-msg` (`commitizen`, `commit-message-exceptions`) | PASS (`32 files changed, +504/-74`) |
| Antigravity hook env fallback regressions and QA for `b52958285` | `unittest tests.test_antigravity_hook` (`16 tests`), `ty`, `qa.py quick` (`gates=12`, `paths=2`), active commit hooks | PASS (`2 files changed, +79/-21`) |
| Live Antigravity artifact write verification | `write_file` to session brain directory after `b52958285` fallback logic | PASS (live local observation confirming hook allows own conversation brain dir when `ANTIGRAVITY_APP_DATA_DIR` is absent from hook env) |
| Session capture expiry check | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/session_capture.py expire` | PASS (`content=0, sessions=0`; `.workspace-memory/sessions.sqlite3` `891 MiB` all within 30/90-day retention) |
| Hosted CI checks (`ci-summary`, `style-pr`) | Remote PR not created (`push` unapproved) | `NOT_RUN` |
| Paired K8s skill evaluation (`noSkill` vs `withSkill`) | `.agents/evaluations/results.md` (`0` observed cycles) | `NOT_RUN` |

##### Conflicts and Gaps

| Finding ID | Requirement | Evidence | Classification | Action | Owner | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| AUD-0001-F01 | Stage 99 generator round-trip for A02B profiles (`AUTHOR-R002`) | `scripts/document-generator.py` lacked `SUBJECT` and `CREATED`, rejecting all 10 `workspace/*` and `product/*` templates with `GENERATOR-PROFILE` | confirmed | Added `SUBJECT` and `CREATED` support and 10 A02B round-trip tests in `506261b9a` | platform | Closed locally in `506261b9a` (`test_document_generator` PASS); awaits PR merge |
| AUD-0001-F02 | PR cache warming for all `style-pr` hook environments (`QUAL-R001`) | `.github/workflows/cache-warm.yml` omitted K8s manifest and Dependabot sample paths, leaving `kube-linter` and `check-dependabot` unwarmed | confirmed | Added `gitops/clusters/local/root-application.yaml` and `.github/dependabot.yml` to `warm-paths.z` and contract assertion in `506261b9a` | platform | Closed locally in `506261b9a` (`test_validate_ci_python_contract` PASS); hosted warm run `NOT_RUN` |
| AUD-0001-F03 | Antigravity native hook compatibility (`SAFE-R017`) | `scripts/antigravity_hook.py` denied `edit_file` `Edits` and denied session artifact writes under `~/.gemini/antigravity-cli/brain/<id>` because hook env omitted `ANTIGRAVITY_APP_DATA_DIR` | confirmed | Allowed `Edits` and own conversation brain dir with symlink/traversal/cross-session/`run_command` denials in `506261b9a` and `b52958285` | platform | Closed locally with unit tests (`16 tests` PASS) and live artifact write observation; awaits PR merge |
| AUD-0001-F04 | R1 dependency security cooldown policy (`GIT-R009`) | `.github/dependency-policy.json` bypassed cooldown for all security advisories regardless of severity while `scripts/check-upstream-versions.py` hardcoded `security_fix=False` | confirmed | Added `security_bypass_min_severity: "high"` and `security_bypass_min_cvss: 7.0`, updated `dependency_release_age.py`, `check-upstream-versions.py`, `0004-git.md`, and unit tests in `506261b9a` | platform | Closed locally in `506261b9a` (`test_dependency_release_age` and `test_check_upstream_versions` PASS); awaits PR merge |
| AUD-0001-F05 | Korean template prompt language enforcement (`AUTHOR-R016`) | `validate-markdown-profiles.py:2583` stripped `<!-- 작성 규칙: ... -->` while `document_language.py:25` matched only `<!-- Author prompt: ... -->`, hiding 2 English prompts in 13 Korean templates | confirmed | Matched both markers in `document_language.py`, preserved Korean template prompts in `validate-markdown-profiles.py`, and localized 13 Korean templates in `506261b9a` | platform | Closed locally in `506261b9a` (`test_document_language` `35 tests` PASS); English templates wait on Wave 2 D2-A alignment |
| AUD-0001-F06 | Accurate workspace and provider documentation (`SDLC-R013`) | `WS-AD-0003`, `.agents/providers/antigravity/provider.md`, `WS-ADR-0003`, and `0001-sdlc.md` had stale counts (`17` vs `18` skills, `9` vs `17` `subagent: true`), retired `layer` prose, and missing `antigravity/` task branch prefix | confirmed | Corrected all four documents in `506261b9a` | platform | Closed locally in `506261b9a` (`qa.py quick` `24/24` PASS); awaits PR merge |
| AUD-0001-F07 | Protected worktree and receipt cleanup (`SAFE-R004`) | `.worktrees/design-package-spec` holds unmerged `WS-ADR-0020` commit `93a561f5e` (`SPEC-0007 WORK-001`), and `.git/request-briefs/` holds 200+ historical JSON files | gap | Preserved both untouched under `SAFE-R004` pending explicit operator disposition | operator | Operator confirms keep/merge/remove for `93a561f5e` and approves stale receipt pruning |
| AUD-0001-F08 | Cross-repo common governance, D2-A language, template flattening, `.claude/skills` rendering, and runtime memory migration (`D1-A` to `D4-A`, `R3`) | `validate-agent-governance.py` enforces `.claude/skills/*` symlinks and fixed `.agents/` layout; `registry.json` (`24,854` lines) keeps `english-first` on Stage 01/03 and Korean envelope on `.agents/`; `sessions.sqlite3` is `891 MiB` and POSIX-only | conflict | Deferred to Wave 2 (`Project-Template` `SPEC-0053` to `SPEC-0060`) and `SPEC-0007` coordination to avoid duplicating common core under `D4-A` | platform | Wave 2 common brief synchronized and all contract suites pass |
| AUD-0001-F09 | Paired K8s skill evaluation and continuous evals (`QUAL-R024`) | `.agents/evaluations/results.md` has `0` observed cycles; no automated eval/trajectory/red-team runner exists | gap | Keep as `NOT_RUN` (synthetic trials forbidden) and schedule a real paired K8s skill evaluation plus Wave 2 CI eval integration | agent-evaluator | First real paired cycle recorded in `.agents/evaluations/results.md` |

| Finding ID | Finding or gap | Fact or hypothesis | Severity |
| --- | --- | --- | --- |
| AUD-0001-F01 | A02B template generation failed for all 10 workspace and product architecture profiles | observed fact | high |
| AUD-0001-F02 | `cache-warm.yml` failed to warm `kube-linter` and `check-dependabot` hook environments | observed fact | medium |
| AUD-0001-F03 | `antigravity_hook.py` blocked `edit_file` `Edits` and Antigravity session artifacts | observed fact | high |
| AUD-0001-F04 | Dependency cooldown lacked High/Critical CVSS severity gating and upstream checker hardcoded `security_fix=False` | observed fact | high |
| AUD-0001-F05 | Korean template prompt language checks were bypassed due to comment marker mismatch | observed fact | medium |
| AUD-0001-F06 | `WS-AD-0003`, `antigravity/provider.md`, `WS-ADR-0003`, and `0001-sdlc.md` drifted from tracked files | observed fact | low |
| AUD-0001-F07 | Unmerged worktree `93a561f5e` and 200+ stale `.git/request-briefs/` files await operator authorization | observed fact | medium |
| AUD-0001-F08 | D2-A language rules, `.agents/` English alignment, `.claude/skills` rendering, `relation_kinds`, and cross-OS memory migrations await Wave 2 (`D4-A`) | observed fact | high |
| AUD-0001-F09 | Zero observed skill evaluation cycles and no continuous eval/tracing flywheel | observed fact | medium |

#### Actions

##### Owners

| Remediation | Owner | Due or decision date |
| --- | --- | --- |
| Push `antigravity/wave1-k8s-fixes` (`506261b9a`, `b52958285`) and open PR to observe hosted `ci-summary` and `style-pr` | operator | deferred pending operator push approval (`SAFE-R004`) |
| Decide disposition of `.worktrees/design-package-spec` (`93a561f5e`, `WS-ADR-0020`) and stale `.git/request-briefs/` cleanup | operator | deferred pending operator approval (`SAFE-R004`) |
| Upstream `Project-Template` common core feedback (`SPEC-0055` `Edits` + brain dir fallback, `SPEC-0059` A02B/comment markers, `SPEC-0057` `sessions.sqlite3` size cap) | platform | `2027-01-01` (handed off to `Project-Template`) |
| Execute Wave 2 synchronization (`D1-A` to `D4-A`, `R3`, D2-A language and `.agents/` cleanup, cross-OS memory migration) | platform | deferred pending `Project-Template` `SPEC-0053` to `SPEC-0060` completion |
| Run first observed paired `noSkill` vs `withSkill` K8s skill evaluation | agent-evaluator | deferred pending dedicated evaluation session |

##### Acceptance Conditions

Local static verification passed for commits `506261b9a` (`qa.py quick` `24/24`, `159` unit tests, `35` language tests, `ty`, active `staged-qa` and `commit-msg` hooks) and `b52958285` (`qa.py quick` `12/12`, `16` hook tests, `ty`, active commit hooks), plus one live Antigravity artifact write observation. Hosted CI (`ci-summary`, `style-pr`), independent review, remote merge, and paired K8s skill evaluation remain `NOT_RUN` and stay with the operator and reviewers.

###### Review and Freshness

Refresh this pack by adding a new member (`m0002-...`) after `antigravity/wave1-k8s-fixes` merges and hosted CI is observed, or when Wave 2 (`SPEC-0053` to `SPEC-0060`) synchronizes into `hy-home.k8s`. Current truth for each policy and validator remains with its canonical Stage 00, Stage 99, `.agents/`, and `scripts/` owners.

## 적용과 확인

### 적용 방법

Use this audit member as a dated factual reference when opening the Wave 1 pull request, resolving `SAFE-R004` disposition decisions, and scoping Wave 2 synchronization from `Project-Template`.

### 확인 기준

Validate structure, language, links, and registry pack membership with `scripts/validate-document-contract-registry.py --root . --mode strict`, `scripts/validate-markdown-profiles.py --root . --mode strict`, `scripts/validate-links-and-owners.py --root .`, and `scripts/qa.py quick`.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| cites | [AUD-0001 Pack README](./README.md) |
| cites | [02.audits Collection README](../README.md) |
| cites | [WS-AD-0003](../../../00.workspace/02.architecture/01.descriptions/0003-agent-governance-provider-and-runtime-architecture.md) |
| cites | [WS-ADR-0003](../../../00.workspace/02.architecture/02.decisions/0003-common-document-contract-v9.md) |
| cites | [WS-PRC-0001 SDLC Policy](../../../00.workspace/03.process/0001-sdlc.md) |
| cites | [WS-PRC-0004 Git Policy](../../../00.workspace/03.process/0004-git.md) |
| cites | [WS-QUA-0001 Quality Policy](../../../00.workspace/04.quality/0001-quality.md) |
| cites | [WS-QUA-0002 Approval and Safety Policy](../../../00.workspace/04.quality/0002-approval-and-safety.md) |
| cites | [Antigravity Provider Notes](../../../../.agents/providers/antigravity/provider.md) |

- [Reference Maintenance Runbook](../../../00.workspace/06.maintenance/0001-reference-maintenance-runbook.md)

### 외부 근거

No external source was adopted directly. All observations derive from tracked files and local verification commands in `hy-home.k8s`.
