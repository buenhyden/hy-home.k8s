---
title: "Affected Pull Request GitOps Validation"
version: "2.0.4"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-30"
artifact_id: "WS-ADR-0017"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-14"
---

# WS-ADR-0017: Affected Pull Request GitOps Validation

## 문서 개요

### 목적과 독자

이 결정 기록은 워크스페이스 작업 체계를 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

## 내용 계약

### 본문과 규칙

#### 맥락과 제약

##### 문제와 동인

The PR metadata and style checks report evidence for different inputs. A PR
can change the repository's desired Kubernetes state while passing both checks.
The local GitOps identity validator already reads the declared resource graph
and rejects malformed, unsupported, missing or duplicate objects.

##### 결정 범위

This decision amends the hosted-validation clause of WS-ADR-0006. It covers
selection, execution and reporting of static GitOps identity validation on
main-targeting PRs. The existing local render, schema and operational checks
keep their respective input and authority boundaries.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Local only | Avoids hosted work. | Leaves hosted GitOps assurance absent. | Not selected: 문제와 동인 states a PR can change desired Kubernetes state while passing the hosted metadata and style checks. |
| Separate leaf jobs | Isolates failure displays. | Duplicates checkout or setup for selected leaves. | not stated in this document |
| Shared PR job | Shares setup and preserves the required job name. The aggregate distinguishes what each leaf observed. | The workflow definition itself remains editable by a PR. | Chosen: 결정 내용 reports style, CI lock and GitOps identity checks under the existing `style-pr` status. |

##### 대안 설명

Keep local GitOps validation alone, add one hosted job per leaf, or share the
existing PR candidate job and environment.

##### 비교와 배제 근거

Local validation alone leaves the hosted gap this decision has to close. The shared job
closes it without a second setup and keeps the required job name.

#### 선택과 근거

##### 결정 내용

Use the existing `style-pr` status to report selected style, CI lock and
GitOps identity checks. Bind the reviewed base, head and merge identities and
compare both parents. Select checks from the cumulative base-to-merge diff.
The GitOps leaf calls the reviewed base's existing validator against candidate
data. The final step requires success for each selected leaf and a skipped
outcome for each unselected leaf.

##### 권한과 효력

P01 clarification, 2026-11-20: the current scoped user request extends the
existing selected PR job to affected purpose checks under D01. It retains
this decision's exact merge binding, stable required name and fail-closed
aggregation. The earlier base-tool-only execution method is replaced for
purpose checks by candidate validators and their regressions under the
read-only, no-secret job; style configuration and the Python dependency lock
remain reviewed-base inputs. This is the new requested implementation scope,
not retrospective acceptance or a new claim about the runs below. Current
selection and evidence rules are owned by QUAL-R006 in the
[quality policy](../../04.quality/0001-quality.md#requirements); the owning Task
records implementation, review and hosted results.

The operator accepted this decision on 2026-11-18, on the basis of the
implemented workflow and the observed aggregate runs. The workflow is
implemented in `.github/workflows/ci.yml` on `main` with read-only repository
permission and without persistent checkout credentials, and aggregates the
selected `style`, `nonstyle` (13 security/syntax hooks), and affected `purpose`
(including CI lock and static GitOps) leaves. Hosted runs selecting and
executing those leaves were subsequently observed for their own inputs (as
recorded in [REQ-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md)):
the CI lock check in PR #558 (2026-12-15) and the static GitOps checks in
PR #542 (2026-12-14) and PR #577 (2026-12-22). The workflow definition itself
remains editable by a PR.

**Sources**

[WS-ADR-0006](./0006-local-qa-and-semver-release-ownership.md),
[REQ-0003 FR-0017](../../../01.requirements/0003-workspace-agent-governance-platform.md#functional-requirements)
and [WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md).

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [WS-ADR-0006 hosted validation clause](./0006-local-qa-and-semver-release-ownership.md#one-local-validation-graph) | Amends only the hosted validation clause; every other clause stays | N/A — no current Spec package |

#### 결정의 결과

##### 영향

Implemented in `.github/workflows/ci.yml` and accepted by the
operator on 2026-11-18. The changed GitOps scope gets an additional static
identity result on the exact PR merge input. A title or body edit reruns
only `ci-summary`.

##### 후속 조치

Observed: hosted runs selecting and executing the CI lock leaf (PR #558,
2026-12-15) and static GitOps leaves (PR #542, 2026-12-14; PR #577, 2026-12-22)
have been recorded in `REQ-0003` for their respective inputs. Each future PR
retains its own SHA/run evidence without promoting an earlier hosted run to
other inputs or operator acceptance.
