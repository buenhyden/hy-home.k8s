---
title: "k8s Observability 복구 Runbook"
version: "3.2.0"
type: "operation/runbook"
status: "active"
owner: "platform"
updated: "2026-12-03"
artifact_id: "RUN-0009"
---

# k8s Observability 복구 Runbook

## 문서 개요

### 목적과 독자

이 런북은 k8s Observability 복구 Runbook 작업이나 장애를 수행·복구할 운영자와 검토자에게 실제 절차를 제공한다. 시작 조건은 [Trigger](#trigger)에 기록한다.

### 책임과 적용 범위

platform은 이 절차의 운영 범위를 유지한다. 대상은 [Targets](#targets), 사전 조건과 권한은 [Preflight](#preflight), 실행·복구는 [Procedure](#procedure)에서 확인한다.

## 내용 계약

### 입력과 전제

입력과 전제는 아래 역할별 본문의 해당 절에 기록한다.

### 본문과 규칙

#### Trigger and Scope

##### Trigger

이 런북은 cluster 안 Alloy(`monitoring/alloy-k8s-logs`)의 k8s 메트릭·로그·trace
수집과 전송에 장애가 났을 때 진단하고 복구하는 절차를 제공한다.

- 외부 Prometheus에서 `up{cluster="k3d-hyhome"}` 결과가 비었거나 job이 빠졌을 때
- `argocd_app_info`, `kube_pod_*`, `istio_requests_total`이 조회되지 않을 때
- Loki에서 `{cluster="hy-k8s"}` 쿼리 결과가 비어 있거나 Tempo에 mesh trace가 없을 때
- `alloy-k8s-logs` 파드가 `CrashLoopBackOff` 상태일 때
- Alloy 로그에 remote write 또는 `otelcol.exporter.otlphttp` 오류가 반복될 때

주된 장애 원인:

1. **remote write 실패**: 자격 증명이 외부 Traefik의 Basic Auth와
   맞지 않거나(401), 이름 해석·CA가 어긋나거나(`no such host`, `x509`), remote
   write receiver가 꺼져 있다(404).
2. **alloy-k8s-logs CrashLoop**: `readOnlyRootFilesystem` + storage 경로
   미설정, 또는 미지원 속성 사용
3. **egress 차단**: `monitoring` NetworkPolicy가 `192.168.0.13`의 `4322`/`443`이나
   API server `6443`을 허용하지 않는다.
4. **OTLP 인증 실패**: Secret `monitoring/k8s-otlp-token`이 없거나 값이 HOME의
   token과 다르거나(401), 값 끝에 줄바꿈이 있어 header가 깨진다.
5. **target 누락**: component의 label, container port, annotation이 바뀌어
   relabel 규칙에서 빠진다.
6. **AppProject destinations 미포함**: `monitoring` 네임스페이스가 AppProject에 없어
   Application 배포 실패

##### Targets

ArgoCD component별 확인은
[RUN-0008](./0008-argocd-metrics-prometheus-runbook.md)이 다룬다.

수집 경로(ADR-0046, ADR-0069):

- **로그와 event**: Kubernetes API → Alloy → OTLP 변환(resource attribute
  `k8s.namespace.name`, `k8s.pod.name`, `k8s.container.name`, `k8s.node.name`,
  `service.name`, `deployment.environment`) → `alloy-external`(host
  `192.168.0.13:4322`, OTLP/HTTP, bearer token). HOME 수신기가 이를 Loki label
  `namespace`, `pod`, `container`, `node`, `app`, `service_name`, `env`로 바꾸고
  `cluster="hy-k8s"`를 붙인다. event는 `job="kubernetes-events"`로 조회한다.
- **trace**: Istio sidecar → `alloy-k8s-otlp.monitoring:4317`(gRPC) → Alloy →
  같은 `alloy-external:4322`. Tempo에서 `cluster="hy-k8s"`로 구분된다.
- **token**: ESO가 OpenBao `secret/platform/k8s-otlp`(property `token`)에서
  `monitoring/k8s-otlp-token`을 만들고 Alloy가 `/etc/k8s-otlp/token`으로 읽는다.
  OpenBao 값 끝에 줄바꿈이 없어야 한다. Alloy는 파일 내용을 그대로 header로 보낸다.
- **메트릭**: Alloy가 pod IP와 API server proxy로 scrape한 뒤 외부 Traefik의
  Prometheus API `https://prometheus.hy.home.arpa/api/v1/write`로 remote write한다.
  Basic Auth는 `monitoring/prometheus-api-auth`(OpenBao `platform/prometheus-api`),
  CA는 `monitoring/hy-home-root-ca`다. 모든 series에 `cluster="k3d-hyhome"`가 붙는다.
  메트릭의 cluster 값은 로그·trace의 `hy-k8s`와 다르다.

| job | 대상 |
| --- | --- |
| `kubernetes-pods` | `prometheus.io/scrape` annotation pod(istiod, Istio sidecar), ArgoCD component([RUN-0008](./0008-argocd-metrics-prometheus-runbook.md) 표), argo-rollouts `8090`, kube-state-metrics `8080` |
| `kubelet` | 각 node의 `/api/v1/nodes/<node>/proxy/metrics` |
| `cadvisor` | 각 node의 `/api/v1/nodes/<node>/proxy/metrics/cadvisor` |

저장, 조회, dashboard, alert rule은 외부 observability workspace가 소유한다. 외부
Prometheus의 NodePort static scrape는 폐지되었다.

관련 문서: [Kiali Connectivity Runbook](./0007-kiali-observability-connectivity-runbook.md), [`../../../gitops/platform/monitoring`](../../../gitops/platform/monitoring)

#### Preflight

##### Authority

대상 클러스터와 namespace를 확인하고 읽기 권한으로 먼저 진단한다.
수동 ArgoCD sync는 운영자가 수행한다. 직접 적용은 대상·범위를 명시해
승인된 bootstrap 또는 break-glass에서만 수행한다.

관련 문서: [Observability Platform Policy](../02.policies/0005-observability-platform-operations-policy.md)

##### Environment

Loki 조회는 해당 endpoint에 접근할 수 있는 승인된 진단 환경에서 수행한다.
조회 예시에는 Bash, `curl`, `jq`가 필요하다.

#### Procedure

##### Steps

아래 절차는 전체 상태 진단, platform-monitoring App 복구, Alloy CrashLoop 복구,
remote write 복구, target 누락 복구 순서로 수행한다.

###### 정상 상태 기준값

| 항목 | 기준값 |
| --- | --- |
| alloy-k8s-logs 파드 | `1/1 Running` |
| 외부 Prometheus job | `kubernetes-pods`, `kubelet`, `cadvisor`가 `cluster="k3d-hyhome"`로 존재 |
| ArgoCD 메트릭 | `argocd_app_info{cluster="k3d-hyhome"}` 결과 수 ≥ `gitops/apps/root` Application 수 |
| node 메트릭 | `kube_node_info{cluster="k3d-hyhome"}` 결과 4건 |
| Loki k8s 로그 스트림 | `{cluster="hy-k8s"}` → 스트림 수 > 0, `pod`와 `container` label 존재 |
| Loki k8s event | `{cluster="hy-k8s", job="kubernetes-events"}` → 스트림 수 > 0 |
| Tempo mesh trace | `{ resource.service.name = "adminer.apps" }` → trace 존재 |
| AppProject destinations | `monitoring` 포함 |

###### Procedure 1: 전체 상태 진단

<a id="외부-prometheus-조회"></a>

**외부 Prometheus 조회**

외부 observability 운영자가 승인된 인증 조회 경로에서 아래 PromQL을 실행한다.
이 저장소의 Runbook은 비밀번호 파일을 읽거나 인증 helper를 만들지 않는다.
운영자는 쿼리, 조회 시각·범위, 성공/실패와 비밀값을 제외한 집계 결과만
Task 또는 사건 기록에 인계한다. 인증된 조회 경로가 준비되지 않았으면
Prometheus 결과는 `DEFER`하고 Kubernetes 쪽 진단을 계속한다.

| 진단 대상 | PromQL |
| --- | --- |
| job별 target | `count by (job) (up{cluster="k3d-hyhome"})` |
| ArgoCD Application 메트릭 | `count(argocd_app_info{cluster="k3d-hyhome"})` |

```bash
LOKI=http://192.168.0.13:3100

echo "=== alloy-k8s-logs 파드 ==="
kubectl get pods -n monitoring -l app.kubernetes.io/name=alloy-k8s-logs

echo "=== remote write 오류 ==="
kubectl logs -n monitoring -l app.kubernetes.io/name=alloy-k8s-logs --since=10m \
  | rg -i 'remote_write|prometheus.remote_write|level=error' | tail -5

echo "=== OTLP 전송 오류 (trace와 로그) ==="
kubectl logs -n monitoring -l app.kubernetes.io/name=alloy-k8s-logs --since=10m \
  | rg -i 'otlphttp|401|Unauthorized' | tail -5

echo "=== Loki k8s 로그 ==="
(
  set -o pipefail
  curl --fail --silent --show-error -G "$LOKI/loki/api/v1/query_range" \
    --data-urlencode 'query={cluster="hy-k8s"}' \
    --data-urlencode "since=15m" --data-urlencode "limit=1" \
    | jq -er 'if .status == "success" and (.data.result | type == "array")
              then .data.result | length
              else error("Loki query did not return a successful result") end'
)
```

출력은 제한된 조회에서 반환된 스트림 수다. 0은 이 조회에 스트림이 없음을 뜻한다.
명령이 실패하면 빈 결과와 구분해 조회 오류를 기록한다.

승인된 조회 경로가 401, `x509` 오류를 내거나 응답하지 않으면 Procedure 4로
이동하고, 실제 인증·TLS 복구는 외부 observability owner에게 넘긴다.

###### Procedure 2: platform-monitoring ArgoCD App 배포 복구

> **Agent execution boundary**: AppProject 직접 적용은 human-approved bootstrap 또는 break-glass 전용이다. Agent는 기본적으로 Git 파일 수정, 리뷰, ArgoCD reconciliation 계획, 증적 정리까지만 수행한다.

```bash
# AppProject가 현재 클러스터의 monitoring namespace를 허용하는지 확인
(
  set -o pipefail
  kubectl get appproject platform -n argocd -o json \
    | jq -e 'any(.spec.destinations[];
                 .server == "https://kubernetes.default.svc" and .namespace == "monitoring")'
)
```

대상 destination이 없으면 Git의 AppProject를 검토하고 그 매니페스트의
소유자인 `platform-cluster-config`가 검토된 변경을 반영할 때까지 기다린다.
수동 동기화가 필요하면 운영자가 수행한다.

```bash
# operator-triggered reconciliation only
argocd app sync platform-cluster-config
```

직접 적용 승인을 받은 경우에만 아래 명령을 사용한다.

```bash
# human-approved bootstrap or break-glass only
kubectl apply -f gitops/clusters/local/appproject-platform.yaml
```

위 destination 조회를 다시 실행해 `true`를 확인한 뒤 아래 단계로 진행한다.
조회가 실패하거나 `false`면 먼저 AppProject 반영 상태를 해결한다.

```bash
# namespace 먼저 배포 (operator-triggered reconciliation only)
argocd app sync platform-namespaces

# monitoring 리소스 배포 (operator-triggered reconciliation only)
argocd app sync platform-monitoring

# 배포 확인
kubectl get deploy,svc -n monitoring
```

###### Procedure 3: alloy-k8s-logs CrashLoop 복구

<a id="3-1-원인-파악"></a>

**3-1. 원인 파악**

```bash
kubectl logs -n monitoring -l app.kubernetes.io/name=alloy-k8s-logs --tail=30
kubectl describe pod -n monitoring -l app.kubernetes.io/name=alloy-k8s-logs
```

<a id="3-2-오류-시그니처별-조치"></a>

**3-2. 오류 시그니처별 조치**

| 오류 시그니처 | 원인 | 조치 |
| --- | --- | --- |
| `mkdir data-alloy: read-only file system` | `--storage.path` 미설정 | args에 `--storage.path=/var/lib/alloy` 추가 |
| `failed to list pods: Forbidden` | ClusterRole 권한 미할당 | ClusterRoleBinding 재적용 |
| `nodes/proxy` `Forbidden` | kubelet/cAdvisor proxy 권한 누락 | ClusterRole의 `nodes/proxy` get 확인 |
| `istio_requests_total` 없음(sidecar `15020` stats에도 없음) | istiod `meshConfig.defaultProviders`에 `metrics: [prometheus]`가 없어 stats filter가 생성되지 않음(값을 설정하면 chart 기본 metrics provider가 대체된다) | `gitops/apps/root/platform-istiod-app.yaml`의 `defaultProviders.metrics` 를 확인하고 `platform-istiod`를 reconciliation한 뒤 sidecar stats를 다시 조회한다(SPEC-0280) |
| `connection refused` to `alloy-external` `4322` | live EndpointSlice `alloy-external-1`가 Git보다 오래됨(ArgoCD chart 기본 `resource.exclusions`가 EndpointSlice를 제외해, 운영자가 Argo CD values upgrade(RUN-0001)를 실행하기 전에는 Git 변경이 반영되지 않는다), host `4322` 미공개, LAN guard 또는 egress 차단 | Procedure 4 |
| `otelcol.exporter.otlphttp` `401` | token Secret 없음, 값 불일치 또는 끝 줄바꿈 | Procedure 4의 token 복구 |
| `/etc/k8s-otlp/token` `no such file` 또는 `MountVolume.SetUp failed` | ExternalSecret `k8s-otlp-token` 미동기화 | Procedure 4의 token 복구 |

<a id="3-3-수정-후-재배포"></a>

**3-3. 수정 후 재배포**

`gitops/platform/monitoring/alloy-k8s-logs.yaml`을 고치고 커밋한 뒤 동기화한다.
Alloy는 mount된 설정을 다시 읽지 않으므로 `config.alloy`를 바꾸면 Deployment의
`checksum/config` annotation도 새 값으로 바꾼다. 그래야 pod가 다시 뜬다. 값이
다르면 `bash scripts/validate-infrastructure-contracts.sh`가 실패한다.

```bash
python3 -c "import hashlib,yaml; d=[x for x in yaml.safe_load_all(open('gitops/platform/monitoring/alloy-k8s-logs.yaml')) if x and x['kind']=='ConfigMap'][0]; print(hashlib.sha256(d['data']['config.alloy'].encode()).hexdigest())"
```

```bash
# 기본 경로: ArgoCD sync (operator-triggered reconciliation only)
argocd app sync platform-monitoring
```

별도로 승인된 break-glass에서만 아래 직접 적용을 사용한다.

```bash
# human-approved break-glass only
kubectl apply -f gitops/platform/monitoring/alloy-k8s-logs.yaml
```

###### Procedure 4: remote write와 OTLP 전송 경로 복구

`alloy-external` Service로는 즉시 `connection refused`이고 host 주소
`192.168.0.13:4322`로는 `401`이면, live EndpointSlice의 port가 Service와
다르다(2026-12-03 SPEC-0279 전환에서 관측). ArgoCD chart 기본
`resource.exclusions`는 EndpointSlice를 제외해 `Synced`로 보여도 Git의 slice
변경이 반영되지 않았다. `infrastructure/argocd/values-local.yaml`은 그
제외를 없앤다(SPEC-0280). 운영자가 [RUN-0001](./0001-argocd-platform-bootstrap-runbook.md)
External Endpoint Recovery step 5의 Argo CD values upgrade를 실행한 뒤에는
`platform-external-services`가 slice를 관리하므로 Git 변경은 일반
reconciliation으로 반영된다. 그 upgrade 전에만 port를 대조한 뒤 Git 파일을
직접 적용한다.

```bash
kubectl -n platform get endpointslice alloy-external-1 -o 'custom-columns=PORTS:.ports[*].port,PNAMES:.ports[*].name'
# operator-triggered reconciliation only (after the Argo CD values upgrade)
argocd app sync platform-external-services
# human-approved break-glass only (before the Argo CD values upgrade)
kubectl apply -f gitops/platform/external-services/alloy-external.yaml
```

```bash
# 1. 외부 route: 인증 없이 401이면 route가 살아 있다 (Linux server host에서)
curl -s -o /dev/null -w '%{http_code}\n' --cacert secrets/certs/rootCA.pem \
  https://prometheus.hy.home.arpa/api/v1/status/buildinfo
curl -s -o /dev/null -w '%{http_code}\n' -X POST http://192.168.0.13:4322/v1/logs

# 2. cluster 쪽 이름 해석, CA, 자격 증명
kubectl -n kube-system get configmap coredns-custom -o yaml | rg prometheus
kubectl -n monitoring get configmap hy-home-root-ca
kubectl -n monitoring get externalsecret prometheus-api-auth k8s-otlp-token

# 3. OTLP EndpointSlice와 monitoring egress(443, 4322)
kubectl -n platform get endpointslice alloy-external-1
kubectl -n monitoring get networkpolicy allow-egress-monitoring -o yaml | rg -A8 ipBlock
```

token 없이 보낸 `4322` 요청이 `401`이면 수신기와 LAN 경로가 살아 있다. 연결이
안 되면 HOME `alloy`나 LAN guard 문제이고 외부 workspace가 소유한다.

<a id="4-1-token-복구"></a>

**4-1. token 복구**

ExternalSecret `k8s-otlp-token`이 `SecretSynced`가 아니면 OpenBao
`secret/platform/k8s-otlp`의 `token` property와 ESO read policy
(`secret/data/platform/k8s-otlp`)를 확인한다. 값은 운영자가 OpenBao에 줄바꿈 없이
기록하고, 이 런북은 값을 읽거나 출력하지 않는다. 값을 고친 뒤 즉시 동기화가
필요하면 운영자가 아래를 수행한다. 교체한 token은 Alloy 재시작 뒤 읽힌다. ESO와
kubelet의 자동 갱신 시점은 검증되지 않았다.

```bash
# operator-approved: ESO 즉시 재동기화와 Alloy 재시작
kubectl -n monitoring annotate externalsecret k8s-otlp-token force-sync="$(date +%s)" --overwrite
kubectl -n monitoring rollout restart deployment/alloy-k8s-logs
```

판정 기준:

- route가 응답하지 않으면 외부 workspace의 Traefik `prometheus-api` router 문제다.
  이 저장소에서 고칠 수 없다.
- Alloy 로그의 remote write가 `401`이면 OpenBao `platform/prometheus-api`와 외부
  workspace의 Basic Auth가 어긋난 것이다. 외부 workspace가 값을 맞춘다.
- `404`면 `--web.enable-remote-write-receiver`가 꺼져 있다. 외부 workspace가 소유한다.
- `no such host`, `x509`면 [RUN-0002](./0002-argocd-eso-vault-recovery-runbook.md)의
  Steps 4단계로 `coredns-custom`이나 `hy-home-root-ca`를 재적용한다.
- Alloy 로그의 OTLP 전송이 `401`이면 4-1 token 복구를 따른다. HOME 쪽 token
  값은 외부 workspace와 운영자가 맞춘다.
- `alloy-external` EndpointSlice가 `192.168.0.13:4322`가 아니면
  [RUN-0001](./0001-argocd-platform-bootstrap-runbook.md)의 External Endpoint
  Recovery 절차를 따른다. NetworkPolicy가 틀렸으면 Git의
  `gitops/platform/network-policies/`를 고치고 reconciliation으로 반영한다.

###### Procedure 5: target 누락 복구

`kubernetes-pods` job에서 특정 component가 빠지면 label과 port를 relabel 규칙과
비교한다. ArgoCD component는 [RUN-0008](./0008-argocd-metrics-prometheus-runbook.md)이
소유한다.

```bash
kubectl get pods -n argo-rollouts -L app.kubernetes.io/name
kubectl get pods -n istio-system -l app=istiod \
  -o jsonpath='{.items[*].metadata.annotations.prometheus\.io/scrape}'
```

- argo-rollouts는 `discovery.relabel "platform_pods"`, kube-state-metrics는
  `discovery.relabel "kube_state_metrics"`의 `namespace;app.kubernetes.io/name;container port`
  규칙에 맞아야 한다. chart 업그레이드로 이름이나 port가 바뀌면 그 규칙을 고친다.
- kube-state-metrics scrape는 `honor_labels = true`다. 없으면 `namespace`가
  `monitoring`으로 덮이고 원래 값은 `exported_namespace`로 밀려난다.
- istiod와 Istio sidecar는 `prometheus.io/scrape` annotation으로 잡힌다.
- 외부 Prometheus 쪽에서 job 이름은 `kubernetes-pods`이고 component는 `app`
  label로 구분한다.

| Step | Action | Expected Result | On Failure |
| --- | --- | --- | --- |
| 1 | 전체 상태 진단: 외부 Prometheus, alloy-k8s-logs 파드, remote write와 OTLP 전송 오류, Loki 로그를 조회한다. | 정상 상태 기준값 표와 일치한다(파드 `1/1 Running`, job 세 개 존재, `{cluster="hy-k8s"}` Loki 스트림 수 > 0). | 승인된 조회 경로가 401, `x509` 오류를 내거나 응답하지 않으면 Procedure 4로 이동하고 인증·TLS 복구는 외부 observability owner에게 넘긴다. 인증된 조회 경로가 없으면 Prometheus 결과는 `DEFER`하고 Kubernetes 진단을 계속한다. 명령이 실패하면 빈 결과와 구분해 조회 오류를 기록한다. |
| 2 | platform-monitoring ArgoCD App 배포 복구: AppProject가 `monitoring` namespace를 허용하는지 확인한다. | destination 조회가 `true`이고 `monitoring` 리소스가 배포된다. | 조회가 실패하거나 `false`면 먼저 AppProject 반영 상태를 해결한다. destination이 없으면 `platform-cluster-config`가 검토된 변경을 반영할 때까지 기다린다. |
| 3 | alloy-k8s-logs CrashLoop 복구: 로그와 describe로 원인을 파악하고 오류 시그니처별로 조치한 뒤 재배포한다. | alloy-k8s-logs 파드가 `1/1 Running`이다. | 오류 시그니처별 조치 표를 따르고, `alloy-external` `connection refused`, OTLP `401`, token 파일 누락은 Procedure 4로 이동한다. `checksum/config` 값이 다르면 `validate-infrastructure-contracts.sh`가 실패한다. |
| 4 | remote write와 OTLP 전송 경로 복구: 외부 route, `4322` 응답, 이름 해석, CA, 자격 증명과 token Secret, `alloy-external` EndpointSlice, egress를 확인한다. | 해당 원인을 수정한 뒤 승인된 Prometheus 조회에서 대상 job이 확인되고 `{cluster="hy-k8s"}` Loki 제한 조회가 오류 없이 스트림을 반환한다. 외부 조회가 없으면 각각 `DEFER`다. | 판정 기준을 따른다. route 무응답, remote write `401`, `404`, `4322` 무응답은 외부 workspace가 소유하고, OTLP `401`은 4-1 token 복구로, `no such host`, `x509`는 RUN-0002 Steps 4단계로, EndpointSlice 불일치는 RUN-0001 External Endpoint Recovery로, NetworkPolicy 오류는 Git에서 고쳐 reconciliation으로 반영한다. |
| 5 | target 누락 복구: 빠진 component의 label과 port를 relabel 규칙과 비교한다. | `kubernetes-pods` job에 component가 `app` label별 target으로 나타난다(Verification > Expected Results). | chart 업그레이드로 이름이나 port가 바뀌었으면 해당 relabel 규칙을 고친다. |

##### Stop Conditions

중단 조건: 별도 목록 없음 — 이 런북은 중단 조건을 한곳에 모으지 않으며, 단계 안의 확인 조건은 Steps에 두고 실패 시 Escalation의 Next Owner와 Recovery or Forward Repair를 따른다.

#### Verification

##### Expected Results

```bash
echo "[1] alloy-k8s-logs"
kubectl get pods -n monitoring -l app.kubernetes.io/name=alloy-k8s-logs --no-headers \
  | awk '{print "  "$1": "$2" "$3}'
```

Loki 스트림은 전체 상태 진단의 조회를 사용하고 실행 결과를 함께 기록한다.

외부 운영자는 승인된 인증 경로에서 다음 PromQL을 조회하고 정상 상태
기준값과 대조한다.

| PromQL | 기대 관측 |
| --- | --- |
| `count by (job) (up{cluster="k3d-hyhome"})` | `kubernetes-pods`, `kubelet`, `cadvisor` |
| `count by (app) (up{cluster="k3d-hyhome",job="kubernetes-pods"})` | 수집 대상 component별 target |
| `count(argocd_app_info{cluster="k3d-hyhome"})` | 현재 root Application 수 이상 |
| `count(kube_node_info{cluster="k3d-hyhome"})` | 현행 k3d 4개 노드 |

- **Signals**: Alloy pod readiness, Alloy remote write and OTLP export errors, `up{cluster="k3d-hyhome"}` by job and app, Loki stream count for `{cluster="hy-k8s"}`, Tempo traces for mesh services.

##### Unverified Conditions

실제 쿼리 결과와 시각이 없으면 이 부분은 검증 완료가 아니다.

- **Evidence to Capture**: verification command output, ArgoCD Application status, Alloy logs, host port table.

##### Lifecycle Traceability

| Promoted owner | Trigger or control | Evidence or recovery owner |
| --- | --- | --- |
| [Observability Platform Operations Policy](../02.policies/0005-observability-platform-operations-policy.md) | In-cluster metric collection, remote write, ArgoCD metrics, Alloy log/event/trace collection, the authenticated OTLP export, or monitoring AppProject admission is degraded. | Platform operator captures pod, remote write, job, Loki, and ArgoCD evidence; GitOps owner restores cluster resources and the observability owner restores external Prometheus/Loki publication and settings. |

#### Escalation

##### Next Owner

이 저장소의 운영 비상 연락·승인 담당자는 [Stage 05 Owners](../README.md#owners)를 따른다. 담당자 지정은 이 절차의 개별 실행 승인이 아니다.

에스컬레이션: 클러스터 리소스 복구는 GitOps owner, 근거 수집은 Platform operator, 외부 Prometheus/Loki 게시와 설정 복구는 observability owner가 맡는다(Lifecycle Traceability의 Evidence or recovery owner). 외부 인증·TLS 복구는 외부 observability owner에게 넘긴다(Procedure 1).

##### Recovery or Forward Repair

- Monitoring manifest changes should be reverted through GitOps if relabel, remote write, or egress changes regress collection.
- External Prometheus, Loki, dashboard, and alert rule changes are reverted in the owning external workspace.
- AppProject destination changes require reviewed GitOps updates; direct cluster edits remain bootstrap/break-glass only.

## 적용과 확인

### 적용 방법

아래 역할별 본문에 기록된 사용 조건과 절차를 적용한다.

### 확인 기준

아래 역할별 본문의 검증·확인 조건과 그 한계에 따른다.

## 관계와 출처

### 관련 문서

관련 문서와 정본 링크는 아래 역할별 본문에서 확인한다.

### 외부 근거

외부 근거가 사용된 경우 아래 역할별 본문의 출처와 적용 범위에서 확인한다.
