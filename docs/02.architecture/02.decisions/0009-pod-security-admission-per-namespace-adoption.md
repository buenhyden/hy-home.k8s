---
title: "Pod Security Admission Per-namespace Adoption"
version: "2.0.3"
type: "product/architecture-decision"
status: "accepted"
owner: "platform"
updated: "2026-12-22"
artifact_id: "PROD-ADR-0009"
scope:
  subject: "hy-home.k8s"
  layer: "product"
created: "2026-12-14"
---

# PROD-ADR-0009: Pod Security Admission Per-namespace Adoption

## 문서 개요

### 목적과 독자

이 결정 기록은 제품 플랫폼 구성을 바꾸거나 검토하는 유지관리자와 AI Agent가 읽는다.

A former decision declined to apply Pod
Security Admission labels and recorded an ordering: install the Istio CNI node
agent, then apply non-rejecting `warn` and `audit`, then apply `enforce` per
namespace. Its reversal condition fired when the CNI agent was adopted.

This decision takes the question again with evidence that decision did not have, and
adopts labels — but not uniformly. Each namespace gets the strongest mode its own
evidence supports, and three namespaces are deliberately held back.

### 책임과 적용 범위

이 문서는 아래 결정 하나의 맥락, 대안, 선택과 영향만 소유한다. 규칙 본문은 연결된 정책 소유자가 가진다.

## 내용 계약

### 입력과 전제

적용 전에 현재 요청과 연결된 정책 소유자, 그리고 이 결정이 대체하거나 보완하는 결정을 읽는다.

### 본문과 규칙

#### 개발 맥락과 제약

##### Problem and Drivers

Four facts decide this, and two of them are constraints that decision could not see.

**Every workload now satisfies Restricted, except where Istio injects.** The
compliance survey found six Restricted shortfalls; all six were closed. Every
workload this repository deploys or configures passes both profiles as rendered
with this repository's own values.

**Istio's injected containers carry no `seccompProfile`.** The sidecar injection
template sets it only for gateways, never for `istio-proxy` or
`istio-validation`. Restricted's seccomp rule is satisfied by a pod-level value
or by every container setting one, so an injected pod reaches Restricted only if
its **pod** securityContext sets `seccompProfile`. Neither `adminer` nor the
`ingress-nginx` controller does — the latter renders no pod securityContext at
all. Restricted is therefore currently unreachable in `apps` and
`ingress-nginx`, though only two small edits away.

**The CNI adoption is not live-verified.** It is repository-static and
render-verified only. Nothing yet proves the agent installs on all four k3d
nodes, that redirection works, or that injected pods start. If it did not take
effect, injected pods still carry `istio-init` with `NET_ADMIN` and `NET_RAW`,
and `enforce: baseline` on those namespaces would reject every one of them.
Enforcing there now would convert an unverified change into an outage.

**Helm-owned compliance is version-bound.** The four non-injected Helm namespaces
pass Restricted at their current chart versions. That is a fact about those
versions, not a property of the charts. `enforce` there would turn a future chart
upgrade that regresses into a failed sync rather than a warning.

##### Decision Scope

One namespace was unavailable when this decision was taken: `argocd` holds pods
but was not GitOps-declared, because bootstrap installs that chart before GitOps
ownership exists, so a label there would have had no home in this repository.
That gap has since been closed — see the amendment under `Decision`.

And one is permanently exempt: `istio-cni-node` requires `NET_ADMIN`, `NET_RAW`,
`SYS_PTRACE`, `SYS_ADMIN`, `DAC_OVERRIDE` and a `/proc` hostPath on every node,
so `istio-system` can never satisfy Baseline. That is the recorded cost of the
CNI trade, not a defect.

#### 검토한 기술 대안

| Option | Benefit | Cost and Risk | Reason |
| --- | --- | --- | --- |

##### Considered Options

**Enforce Baseline everywhere now.** The evidence nearly supports it: every
workload passes Baseline post-CNI. Rejected because "post-CNI" is exactly the
unverified part. If the agent is not working on k3d, this rejects every injected
pod in the two namespaces that serve traffic. The gap between render-verified and
live-verified is precisely where this would fail.

**Enforce Restricted everywhere reachable, including the Helm namespaces.**
Tempting and currently true. Rejected because their compliance is a property of
pinned chart versions rather than of anything this repository authors, so the
first upgrade that regresses becomes a failed sync during an unrelated change.
`audit` surfaces the same regression without coupling it to an upgrade window.

**Keep `warn`/`audit` only, enforce nothing.** The conservative reading of
the former decision. Rejected because it declines free safety: `monitoring` and `platform`
are provably clean, independent of the CNI question and of any chart, and
enforcement there cannot reject anything that exists.

**Add the pod-level `seccompProfile` first and enforce Restricted on the injected
namespaces too.** Rejected for sequencing, not merit. Restricted on those
namespaces is worth having, but stacking it on top of an unverified CNI change
compounds two unknowns into one failure. Raise them after the Baseline warning
channel comes back clean.

**Pin nothing, or pin everything.** Pinning nothing lets a Kubernetes upgrade
start rejecting workloads with no repository change. Pinning everything hides the
fact that a future version would tighten. Splitting them is what makes the warning
channel useful.

##### Trade-offs

No separate cost-and-risk analysis exists apart from the options; each option's cost, risk and exclusion reason is stated with that option under Considered Options.

#### 선택과 근거

##### Chosen Option

Apply `pod-security.kubernetes.io` labels to the GitOps-declared namespaces, at a
level chosen per namespace from its own evidence.

| Namespace                                                       | `enforce`    | `audit` / `warn` |
| --------------------------------------------------------------- | ------------ | ---------------- |
| `istio-system`                                                  | `privileged` | `privileged`     |
| `monitoring`, `platform`                                        | `restricted` | `restricted`     |
| `cert-manager`, `external-secrets`, `headlamp`, `argo-rollouts` | none         | `restricted`     |
| `apps`, `ingress-nginx`                                         | none         | `baseline`       |

Pin `enforce-version` to the cluster's current minor and leave `audit` and `warn`
unpinned. An unpinned `enforce` can begin rejecting workloads after a Kubernetes
upgrade with no change to this repository; an unpinned `audit`/`warn` reports
what a future version would reject without acting on it. The pair gives stable
enforcement plus forward warning.

Enforce only where compliance is a property of manifests this repository controls
and does not depend on the unverified CNI change. `monitoring` holds two
repository-authored workloads with no injection; `platform` holds no pods at all,
so the label costs nothing and guards future additions.

Use `warn` and `audit` at `baseline` on the injected namespaces deliberately, not
as a placeholder. That channel is the live verification signal for the CNI
adoption: if the agent took effect, injected pods produce no warning; if it did
not, the `istio-init` capabilities warning appears on every one. This converts an
outstanding verification into an observable rather than an inspection.

##### Authority and Effect

`argocd` was excluded when this decision was taken because it was not
GitOps-declared. **That has since been amended.** The namespace is now declared
in `gitops/platform/namespaces/namespace-argocd.yaml` and carries `audit` and
`warn` at `restricted`, with no `enforce`.

Two constraints shape that amendment. The namespace is adopted with
`argocd.argoproj.io/sync-options: Prune=false`, because the owning Application
prunes and a pruned `argocd` namespace would delete every Application in it along
with Argo CD itself. And `enforce` is withheld for a stronger version of the
chart-version argument above: all ten `argo-cd` workloads pass Restricted at the
pinned version, but enforcing there would mean a regressing chart upgrade locks
Argo CD out of its own namespace.

##### Lifecycle Traceability

| Decision lineage                                                                    | Replacement relation                                                                                  | Affected Spec                                            |
| ----------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| N/A — the former staged-adoption decision after its reversal fired; Git history keeps it | Supersedes steps 2 and 3 of that decision, which Git history keeps as the reasoning that produced the ordering | N/A — standalone decision record with no execution scope |

#### 운영 영향 및 이관 대상

##### Impacts

The convention becomes enforced where it is safe and observed everywhere else. A
workload can no longer silently omit the hardening pattern in `monitoring` or
`platform`, which is the failure mode that let `adminer` escape it.

Two namespaces gain a live verification signal they did not have. The CNI
adoption's outstanding question is answered by whether Baseline warnings appear
in `apps` and `ingress-nginx`, without any risk of rejection.

`istio-system` is now explicitly and permanently `privileged`. Making that visible
in the namespace manifest is preferable to leaving it as an unstated default,
because a reader can see that the exemption is deliberate and why.

A chart upgrade that regresses compliance in the four `audit`-only namespaces will
warn rather than fail. That is the intended trade for this stage; promoting them
to `enforce` is a later decision with its own evidence.

##### Follow-up

**Explicit Non-goals**

- This decision does not enforce on any injected namespace, and does not claim the
  CNI adoption succeeded.
- It did not add the pod-level `seccompProfile` that `adminer` and the
  `ingress-nginx` controller need for Restricted; that was named as a separate
  change and has since been made. With it, both namespaces satisfy Restricted on
  the manifest, and the remaining barrier to raising them is the live CNI
  verification alone rather than two barriers.
- It did not label `argocd` or resolve that namespace's pre-GitOps ownership
  gap; both were done afterwards and are recorded as an amendment above. The
  broader pre-GitOps boundary — bootstrap installing charts before GitOps
  ownership exists — remains open and is the same boundary that left both
  bootstrap charts unpinned until Spec 059.
- It does not assess the Kiali operand, cert-manager ACME solver pods, or any
  other runtime-created pod spec.
- It asserts no admission outcome. No cluster was contacted.

Reversal is per-namespace and additive. Removing a label restores prior behavior
immediately, and no label here rejects a workload that runs today, with the single
exception of `monitoring` and `platform` — both verified Restricted-clean, one of
which has no pods.

## 적용과 확인

### 적용 방법

결정이 가리키는 정책, 기계 설정과 검사기에 그 내용을 반영한다.

### 확인 기준

연결된 정책과 검사기가 결정 내용과 일치하는지 확인한다. 정적 검사 결과는 live 동작의 근거가 아니다.

## 관계와 출처

### 관련 문서

관련 정책과 결정은 본문의 링크가 연결한다.

**Current-state clarification (2026-11-05).** The injected namespaces are `apps`
and `traefik`, both `baseline` at `audit` and `warn` with Istio injection. The
pod-level `RuntimeDefault` seccomp profile trigger is met in `apps` by the
`adminer` Rollout's pod `securityContext` and in `traefik` by the Traefik
chart's pod `securityContext` (see `platform-traefik-app.yaml`). The reversal
condition below therefore reads: reopen when the Baseline warning channel on
`apps` and `traefik` is observed clean, which unblocks `enforce: baseline`
there. The `audit`-only count is five, as noted on 2026-09-14.

**Current-state clarification (2026-10-27).** The `ingress-nginx` namespace named in this record is removed; the ingress controller is Traefik in the `traefik` namespace per [PROD-ADR-0018](./0018-ingress-nginx-replacement-with-traefik.md). The decision text below is preserved as history.

**Current-state clarification (2026-09-14).** After the argocd amendment the
`audit`/`warn`-only Helm namespaces are five, not four: `cert-manager`,
`external-secrets`, `headlamp`, `argo-rollouts` and `argocd`. The pod-level
`seccompProfile` reversal trigger named below has already been met for the
injected workloads, so the remaining barrier to Restricted there is live CNI
verification. This record replaces that former decision.

Reversal condition: reopen this decision when the Baseline warning channel on
`apps` and `ingress-nginx` is observed clean, which unblocks `enforce: baseline`
there; when the pod-level `seccompProfile` is added to those workloads, which
unblocks Restricted; or when a chart upgrade regresses one of the `audit`-only
namespaces, which is the event those labels exist to surface.

- **Requirement**: [`../../01.requirements/0004-current-local-gitops-platform.md`](../../01.requirements/0004-current-local-gitops-platform.md)
  (REQ-0004-FR-0014)
- **AD**: [`../01.descriptions/0003-current-local-gitops-platform.md`](../01.descriptions/0003-current-local-gitops-platform.md)

**Related Documents**

- A former decision — Pod Security Standards staged adoption (left the tree; Git history recovers it)
- [Istio CNI application](../../../gitops/apps/root/platform-istio-cni-app.yaml)

### 외부 근거

저장소의 정책과 결정이 이 기록의 근거다. 외부 자료는 참고 근거이며 권한을 만들지 않는다.
