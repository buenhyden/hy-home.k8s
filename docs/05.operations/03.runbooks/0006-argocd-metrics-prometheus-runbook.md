---
title: "ArgoCD 메트릭 Prometheus 수집 복구 Runbook"
version: "3.0.6"
type: "operation/runbook"
status: "active"
owner: "platform"
updated: "2026-12-30"
artifact_id: "RUN-0006"
---

# ArgoCD 메트릭 Prometheus 수집 복구 Runbook

## 내용 계약

### 본문과 규칙

#### Trigger and Scope

##### Trigger

이 런북은 외부 Prometheus에서 ArgoCD 메트릭이 조회되지 않을 때 ArgoCD 쪽 원인을
진단하고 복구하는 절차를 제공한다.

- `argocd_app_info{cluster="k3d-hyhome"}`가 조회되지 않을 때
- `kubernetes-pods` job에서 ArgoCD component 일부가 빠졌을 때
- ArgoCD Helm chart를 업그레이드한 뒤

주된 원인은 세 가지다:

1. **ArgoCD pod 미기동**: component가 Running이 아니면 relabel 규칙이 target에서 뺀다.
2. **label 또는 port 변경**: chart 업그레이드로 `app.kubernetes.io/name`이나 metrics
   port가 바뀌면 `discovery.relabel "platform_pods"` 규칙과 어긋난다.
3. **수집 경로 장애**: 다른 k8s 메트릭도 함께 비어 있으면 ArgoCD 문제가 아니다.

##### Targets

ArgoCD 메트릭은 cluster 안 Alloy가 pod IP로 scrape해 외부 Prometheus로 remote
write한다.
job 이름은 `kubernetes-pods`이고 component는 `app` label로 구분한다. NodePort
static scrape(`30082-30086`)는 폐지되었다. Alloy 자체, remote write, egress 장애는
[RUN-0007](./0007-k8s-observability-runbook.md)가 소유한다.

| component (`app`) | container port |
| --- | --- |
| `argocd-application-controller` | `8082` |
| `argocd-server` | `8083` |
| `argocd-repo-server` | `8084` |
| `argocd-applicationset-controller` | `8080` |
| `argocd-notifications-controller` | `9001` |

관련 문서: [Alloy configuration](../../../gitops/platform/monitoring/alloy-k8s-logs.yaml)

#### Preflight

##### Authority

승인·권한 조건: 해당 없음 — 이 런북은 Preflight에 소유자·승인·권한 항목을 따로 정하지 않는다.

관련 문서: [Operations Policy](../02.policies/0004-observability-platform-operations-policy.md)

##### Environment

안전 점검: 해당 없음 — 이 런북은 Preflight에 백업·가용성·동시성·비밀 보호 항목을 따로 정하지 않는다.

#### Procedure

##### Steps

외부 Prometheus 쿼리는 [RUN-0007](./0007-k8s-observability-runbook.md)의
승인된 인증 조회 경로로 외부 observability 운영자에게 요청한다. 여기서는
PromQL과 비밀값을 제외한 집계 결과만 공유한다. 인증 경로가 없으면 쿼리
결과를 `DEFER`하고 아래 Kubernetes metadata 대조를 진행한다.

###### Procedure 1: 범위 판단

PromQL: `count by (job) (up{cluster="k3d-hyhome"})`

job 자체가 없으면 ArgoCD가 아니라 수집 경로 문제다. RUN-0007로 이동한다.

###### Procedure 2: ArgoCD component target 확인

PromQL: `up{cluster="k3d-hyhome",namespace="argocd"}`

```bash
kubectl get pods -n argocd -L app.kubernetes.io/name
```

- 빠진 component의 pod가 Running이 아니면 pod 상태부터 복구한다.
- pod는 Running인데 target이 없으면 Procedure 3으로 이동한다.

###### Procedure 3: label과 port 대조

```bash
kubectl get pods -n argocd \
  -o custom-columns='NAME:.metadata.labels.app\.kubernetes\.io/name,PORTS:.spec.containers[*].ports[*].containerPort'
rg -n 'argocd-\(' gitops/platform/monitoring/alloy-k8s-logs.yaml
```

위 표와 다르면 `gitops/platform/monitoring/alloy-k8s-logs.yaml`의 `platform_pods`
규칙을 고치고 커밋한 뒤 reconciliation으로 반영한다.

```bash
# operator-triggered reconciliation only
argocd app sync platform-monitoring
```

| Step | Action | Expected Result | On Failure |
| --- | --- | --- | --- |
| 1 | 범위 판단: 쿼리 결과에서 `kubernetes-pods` 등 job이 조회되는지 본다. | 승인된 Prometheus 조회에서 해당 job이 반환된다. 인증된 조회가 불가능하면 `DEFER`로 기록한다. | job 자체가 없으면 ArgoCD가 아니라 수집 경로 문제이므로 RUN-0007로 이동한다. |
| 2 | ArgoCD component target 확인: 다섯 component의 target과 pod 상태를 확인한다. | 위 표의 component 다섯 개가 `up == 1`로 조회된다(Verification > Expected Results). | 빠진 component의 pod가 Running이 아니면 pod 상태부터 복구하고, Running인데 target이 없으면 Procedure 3으로 이동한다. |
| 3 | label과 port 대조: pod label과 port를 위 표와 대조한다. | 실제 pod label·container port가 위 component 표의 수집 대상과 일치한다. 정적 대조만으로 target `up`을 주장하지 않는다. | 위 표와 다르면 `platform_pods` 규칙을 고치고 커밋한 뒤 reconciliation으로 반영한다. |

##### Stop Conditions

중단 조건: 별도 목록 없음 — 이 런북은 중단 조건을 한곳에 모으지 않으며, 단계 안의 확인 조건은 Steps에 두고 실패 시 Escalation의 Next Owner와 Recovery or Forward Repair를 따른다.

#### Verification

##### Expected Results

| PromQL | 기대 관측 |
| --- | --- |
| `count by (app) (up{cluster="k3d-hyhome",namespace="argocd"} == 1)` | 위 표의 component 다섯 개 |
| `count(argocd_app_info{cluster="k3d-hyhome"})` | `gitops/apps/root`가 정의한 Application 수 이상 |

- **Signals**: ArgoCD component pod readiness, `up{namespace="argocd"}` by `app`, `argocd_app_info` count.

##### Unverified Conditions

현재 조회 결과가 없으면 이 런북의 원격 메트릭 수용을 `DEFER`한다.

- **Evidence to Capture**: query output, pod label and port listing, changed relabel rule diff.
- **Observed 2026-12-30 15:16:17 KST, REQ-0004 Telemetry scenario (five of five components, at least one application series): met.** On `k3d-hyhome`, with `main` at `81d69508`, `promtool query instant` in the external Prometheus container showed that `up{cluster="k3d-hyhome",namespace="argocd"}` was 1 for the application controller, ApplicationSet controller, notifications controller, repo server and server, and `count(argocd_app_info{cluster="k3d-hyhome"})` was 22. It follows the Argo CD 3.6.7 upgrade of 2026-12-29. The revision Argo CD had synced was not recorded; no other dependency was missing.

##### Lifecycle Traceability

| Promoted owner | Trigger or control | Evidence or recovery owner |
| --- | --- | --- |
| [Observability Platform Operations Policy](../02.policies/0004-observability-platform-operations-policy.md) | ArgoCD component targets or `argocd_app_info` are missing from the in-cluster collection. | Platform operator records component target, pod, and query evidence; GitOps owner restores ArgoCD pods or the Alloy relabel rule. |

#### Escalation

##### Next Owner

이 저장소의 운영 비상 연락·승인 담당자는 [Stage 05 Owners](../README.md#owners)를 따른다. 담당자 지정은 이 절차의 개별 실행 승인이 아니다.

에스컬레이션: ArgoCD pod 또는 Alloy relabel 규칙 복구는 GitOps owner, 근거 기록은 Platform operator가 맡는다(Lifecycle Traceability의 Evidence or recovery owner). Alloy 자체, remote write, egress 장애는 RUN-0007가 소유한다(Targets).

##### Recovery or Forward Repair

- Incorrect relabel rule changes should be reverted through GitOps.
- ArgoCD chart changes that renamed components are reverted through the chart pin in `infrastructure/bootstrap-local.sh`, or the relabel rule is updated to match.
- Do not reintroduce metrics NodePort Services; the static check rejects them.
