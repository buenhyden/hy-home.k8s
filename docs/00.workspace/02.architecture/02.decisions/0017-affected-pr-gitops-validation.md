---
title: "Affected Pull Request GitOps Validation"
version: "2.0.1"
type: "workspace/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-15"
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

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 현재 맥락과 결정 동인

##### Problem and Drivers

The PR metadata and style checks report evidence for different inputs. A PR
can change the repository's desired Kubernetes state while passing both checks.
The local GitOps identity validator already reads the declared resource graph
and rejects malformed, unsupported, missing or duplicate objects.

##### Decision Scope

This decision amends the hosted-validation clause of WS-ADR-0006. It covers
selection, execution and reporting of static GitOps identity validation on
main-targeting PRs. The existing local render, schema and operational checks
keep their respective input and authority boundaries.

#### 검토한 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |
| Local only | Avoids hosted work. | Leaves hosted GitOps assurance absent. | Not selected: the Problem states a PR can change desired Kubernetes state while passing the hosted metadata and style checks. |
| Separate leaf jobs | Isolates failure displays. | Duplicates checkout or setup for selected leaves. | not stated in this document |
| Shared PR job | Shares setup and preserves the required job name. The aggregate distinguishes what each leaf observed. | The workflow definition itself remains editable by a PR. | Chosen: the Decision reports style, CI lock and GitOps identity checks under the existing `style-pr` status. |

##### Considered Options

Keep local GitOps validation alone, add one hosted job per leaf, or share the
existing PR candidate job and environment.

##### Trade-offs

The benefit, cost and risk of each option are stated in the option table above.

#### 선택된 결정과 이유

##### Chosen Option

Use the existing `style-pr` status to report selected style, CI lock and
GitOps identity checks. Bind the reviewed base, head and merge identities and
compare both parents. Select checks from the cumulative base-to-merge diff.
The GitOps leaf calls the reviewed base's existing validator against candidate
data. The final step requires success for each selected leaf and a skipped
outcome for each unselected leaf.

##### Authority and Effect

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
permission and without persistent checkout credentials. The hosted aggregate
was observed on PR runs with the CI lock and GitOps leaves skipped for absent
affected paths. A hosted run
in which the CI lock or GitOps leaf is selected and executes remains
unobserved, and the first PR that changes `gitops/` or the CI lock owns that
observation. The workflow definition itself remains editable by a PR.

**Sources**

[WS-ADR-0006](./0006-local-qa-and-semver-release-ownership.md),
[REQ-0003 FR-0017](../../../01.requirements/0003-workspace-agent-governance-platform.md#functional-requirements)
and [WS-AD-0001](../01.descriptions/0001-workspace-agent-governance-platform.md).

##### Lifecycle Traceability

| Decision lineage | Replacement relation | Affected Spec |
| --- | --- | --- |
| [WS-ADR-0006 hosted validation clause](./0006-local-qa-and-semver-release-ownership.md#one-local-validation-graph) | Amends only the hosted validation clause; every other clause stays | N/A — no current Spec package |

#### 긍정적·부정적 영향 및 후속 조치

##### Impacts

Implemented in `.github/workflows/ci.yml` and accepted by the
operator on 2026-11-18. The changed GitOps scope gets an additional static
identity result on the exact PR merge input. A metadata edit still verifies
applicable candidate checks when same-input hosted evidence cannot be
authenticated.

##### Follow-up

The topology update reached `main` before any change to the CI dependency
lock, and the GitOps leaf was inapplicable on that candidate. A hosted run in which the
CI lock or GitOps leaf is selected and executes remains unobserved; the first
PR that changes `gitops/` or the CI lock owns that observation.

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
