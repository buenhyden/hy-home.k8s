---
title: "Platform Expansion Bootstrap Runbook"
version: "2.1.15"
type: "operation/runbook"
status: "active"
owner: "platform"
updated: "2026-12-27"
artifact_id: "RUN-0003"
---

# Platform Expansion Bootstrap Runbook

## 내용 계약

### 본문과 규칙

#### Trigger and Scope

##### Trigger

이 런북은 기본 플랫폼 위에 추가된 cert-manager, Istio, Kiali를 부트스트랩하거나 복구하기 위한 즉시 실행 가능한 체크리스트와 증상별 복구 절차를 제공한다.

- 신규 플랫폼 확장 컴포넌트 설치
- host 재시작 또는 k3d 클러스터 재생성 후 복구
- cert-manager ClusterIssuer NotReady 복구
- Istio/Kiali 배포 실패 복구

##### Targets

Ingress controller는 Traefik이다(Istio IngressGateway는 gateway를 선언하지 않아 비활성). Istio는 `base`, `cni`, `istiod` chart를 `https://blob.istio.io/istio-release/charts`에서 Application manifest가 선언한 판본으로 설치하도록 Git에 선언돼 있고, 플랫폼 호스트는 단일 Linux 서버(WSL2 자원 예산이 아니다)이다. 2026-12-02 `k3d-hyhome` 읽기 전용 관측에서 `istiod`와 `istio-cni`는 1.31.4로 실행 중이었고 세 Istio Application은 Synced/Healthy였다. 클러스터 재생성은 운영자 승인으로 실행하며, 이후 Istio 판본을 올릴 때도 Istio가 지원하는 minor 단계만 넘는다. Sidecar 주입은 namespace opt-in이며 `apps`와 `traefik`이 주입 대상, `monitoring`은 명시적 비주입이다. Kiali chart는 Application manifest가 선언한 판본이며 설치된 Istio가 요구하는 Kiali 최소 판본 이상이어야 한다. chart 저장소 `blob.istio.io`는 `istio-release.r2.istio.io`로 redirect하므로 Argo CD repo-server가 두 host 모두에 도달해야 한다. 재생성 뒤 확인은 아래 Steps의 "Istio 재구축 점검"을 따른다.

External Secrets Operator는 Application manifest가 선언한 chart와 `external-secrets.io/v1` 문서로 선언돼 있다. 1.x부터 ExternalSecret에 `externalsecrets.external-secrets.io/externalsecret-cleanup` finalizer가 붙는다. 1.0 미만으로 되돌리면 이 finalizer를 처리할 controller가 없어, ExternalSecret을 삭제할 때 finalizer를 직접 지워야 한다. chart 판본을 바꾸기 전후에는 아래 Steps의 "ESO chart 반영 점검"을 따른다.

기본 플랫폼 부트스트랩(`infrastructure/bootstrap-local.sh`, ArgoCD, ESO/OpenBao,
외부 서비스 endpoint)은 [RUN-0001](./0001-argocd-platform-bootstrap-runbook.md),
Headlamp 검증·복구는 [RUN-0004](./0004-rollouts-notifications-headlamp-runbook.md),
Kiali와 외부 observability 연결 복구는
[RUN-0005](./0005-kiali-observability-connectivity-runbook.md)이 소유한다.

관련 문서: **Guide**: [로컬 GitOps 플랫폼 가이드](../01.guides/0005-local-gitops-platform.md)

#### Preflight

##### Authority

플랫폼 운영자는 대상 클러스터와 승인 범위를 확인한다. CA Secret 재주입과
컨트롤러 재시작은 아래 Escalation의 bootstrap 또는 승인된 복구 조건을 따른다.

관련 문서: **Operations**: [`../02.policies/0002-service-mesh-cert-manager-policy.md`](../02.policies/0002-service-mesh-cert-manager-policy.md)

##### Environment

Steps의 Checklist에서 CA 입력과 외부 의존성을 확인한다. CA 개인 키는
승인된 Secret 입력에만 사용하고 명령 출력이나 운영 증적에 남기지 않는다.

#### Procedure

##### Steps

###### Checklist

- [ ] [RUN-0001](./0001-argocd-platform-bootstrap-runbook.md) checklist와 bootstrap 완료
- [ ] `secrets/certs/rootCA.pem` 존재 (cert-manager용)
- [ ] `secrets/certs/rootCA-key.pem` 존재 (ClusterIssuer CA key)
- [ ] `rootCA.pem`이 로컬 신뢰 저장소에 등록됨
- [ ] Prometheus API (Kiali): `https://prometheus.hy.home.arpa/api/v1/status/buildinfo`가 인증 없이 `401`(Basic Auth)
- [ ] Tempo 연결 (트레이싱): `nc -z 192.168.0.13 3200`
- [ ] trace·로그용 HOME 인증 OTLP 수신기 연결: `nc -z 192.168.0.13 4322`
  (sidecar trace는 in-cluster `alloy-k8s-otlp.monitoring:4317`로 가고 Alloy가
  token과 함께 `4322`로 보낸다)
- [ ] Grafana (Kiali용): `https://grafana.hy.home.arpa/api/health`가 `200`

0. k8s router 이름 해석 확인

   Kiali 호스트명 `kiali.hy-k8s.home.arpa`는 k8s 전용 router(`192.168.0.14`)가
   받는다. 이름 해석이 그 주소를 가리키는지 확인한다. host 주소와 이름
   해석은 operator-approved 작업이며 통제는
   [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md)이 소유한다.

1. 기본 플랫폼 부트스트랩을 [RUN-0001](./0001-argocd-platform-bootstrap-runbook.md)
   절차로 완료한다. `infrastructure/bootstrap-local.sh`가 cert-manager
   namespace와 `mkcert-root-ca` Secret을 함께 준비한다.

2. cert-manager ClusterIssuer 상태 확인

   ```bash
   kubectl -n cert-manager get deployment cert-manager
   test "$(kubectl get clusterissuer mkcert-ca-issuer \
     -o jsonpath='{.status.conditions[?(@.type=="Ready")].status}')" = True
   ```

3. Istio 가용성 확인

   ```bash
   kubectl get crd | grep istio.io | wc -l   # 10개 이상
   kubectl -n istio-system get deployment istiod
   ```

4. Kiali 가용성 + Prometheus 연결 확인

   ```bash
   kubectl -n istio-system get deployment kiali
   kubectl -n istio-system logs deploy/kiali | grep -i prometheus | tail -5
   ```

5. 아래 Verification의 정적 계약과 런타임 검사를 실행한다.

| Step | Action | Expected Result | On Failure |
| --- | --- | --- | --- |
| 0 | k8s router 이름 해석 확인 | 이름 해석이 k8s router 192.168.0.14를 가리킨다 | 중단하고 Escalation의 Next Owner(서비스 메시·cert-manager 운영 정책을 담당하는 플랫폼 운영자)와 Recovery or Forward Repair를 따른다 |
| 1 | 기본 플랫폼 부트스트랩을 RUN-0001 절차로 완료한다 | cert-manager namespace와 mkcert-root-ca Secret이 준비된다 | 중단하고 Escalation의 Next Owner(서비스 메시·cert-manager 운영 정책을 담당하는 플랫폼 운영자)와 Recovery or Forward Repair를 따른다 |
| 2 | cert-manager ClusterIssuer 상태 확인 | ClusterIssuer mkcert-ca-issuer Ready=True | READY=False이면 cert-manager ClusterIssuer NotReady 복구 절차를 따른다; CA 입력을 복구할 수 없거나 승인된 조치 뒤에도 준비되지 않으면 서비스 메시·cert-manager 운영 정책을 담당하는 플랫폼 운영자에게 넘긴다 |
| 3 | Istio 가용성 확인 | istio.io CRD 10개 이상, istiod deployment 가용 | CRD 없이 istiod 설치 오류이면 Istio CRD 복구 절차를 따르고, istiod CrashLoop/OOMKilled이면 해당 복구 절차를 따른다; 그 밖에는 중단하고 Escalation의 Next Owner(서비스 메시·cert-manager 운영 정책을 담당하는 플랫폼 운영자)와 Recovery or Forward Repair를 따른다 |
| 4 | Kiali 가용성 + Prometheus 연결 확인 | kiali deployment 가용 | Kiali Prometheus 연결 오류는 RUN-0005을 따른다; 그 밖에는 중단하고 Escalation의 Next Owner(서비스 메시·cert-manager 운영 정책을 담당하는 플랫폼 운영자)와 Recovery or Forward Repair를 따른다 |
| 5 | 아래 Verification의 정적 계약과 런타임 검사를 실행한다 | 정적 계약, ClusterIssuer, istiod·kiali deployment, TLS 접근 검사를 수행한다(기대 HTTP 코드는 이 문서에 명시 없음) | 중단하고 Escalation의 Next Owner(서비스 메시·cert-manager 운영 정책을 담당하는 플랫폼 운영자)와 Recovery or Forward Repair를 따른다 |

###### ESO chart 반영 점검

모든 항목은 운영자 관측이며, 실행하기 전에는 미관측이다. Secret 값은 기록하지 않는다. chart 판본은 Application manifest의 `targetRevision`이 소유한다.

반영(Argo CD reconcile) 전:

1. ESO 객체와 CRD를 백업한다(operator-approved). `kubectl get ... -o yaml` 결과는 비밀 값을 포함할 수 있으므로 승인된 위치에만 저장하고 문서에 붙이지 않는다.
2. ESO CRD의 `status.storedVersions`를 확인한다. 새 chart가 더 이상 정의하지 않는 버전이 있으면 반영 전에 migration한다. 저장 버전이 바뀐 뒤에는 이전 chart로 되돌리지 못할 수 있다.

   ```bash
   kubectl get crd -o custom-columns=NAME:.metadata.name,STORED:.status.storedVersions | grep external-secrets.io
   ```

3. ExternalSecret 객체를 삭제하지 않는다. `creationPolicy: Owner`는 대상 Secret까지 지운다.

반영 후:

1. 각 ExternalSecret과 `vault-backend`가 Ready인지 확인한다.

   ```bash
   kubectl get externalsecret -A
   kubectl get clustersecretstore vault-backend
   ```

Ready가 아니면 중단하고 Escalation의 Next Owner를 따른다.

0.17.0 반영 때의 관측 상태(2026-12-02, 운영자 실행 live, `k3d-hyhome`, 약 12:40-13:30Z):

- 저장소 밖 `v1beta1` client: 관측됨, 제한 있음. `kubectl get --raw /metrics`에서 `apiserver_request_total`을 `group="external-secrets.io"`, `version="v1beta1"`로 걸렀을 때 출력이 없었다. 계수기는 약 하루 전 API 서버 시작 이후만 담고, 제공하지 않는 version은 다른 label로 기록될 수 있어 소비자 부재의 증명은 아니다.
- 반영 전 백업: 해당 없음. ESO 0.17.0이 이미 반영돼 있었다.
- CRD conversion: 관측됨. `externalsecrets`, `secretstores`, `clustersecretstores`, `clusterexternalsecrets`의 `external-secrets.io` CRD 네 개 모두 `spec.conversion.strategy`가 `None`이었다.

###### Istio 재구축 점검

모든 항목은 클러스터 재생성 뒤 운영자가 실행하는 관측이며, 실행하기 전에는 미관측이다.

1. `istio-base`, `istio-cni`, `istiod` 세 Application이 `gitops/apps/root/platform-istio-*-app.yaml`에 고정된 `targetRevision`(현행 `1.32.2`, PROD-ADR-0025)으로 Synced/Healthy인지, `istiod`가 CNI redirection으로 동작하는지 확인한다.
2. STRICT mTLS가 선언대로 적용되는지 확인한다(주입된 workload 간 plaintext 요청이 거부되는지 포함).
3. `adminer` canary: 1.31의 native sidecar 주입으로 pod 모양이 바뀌어도 Rollout이 정상 진행되는지 확인한다.
4. Kiali가 Prometheus·Grafana에 연결되는지, telemetry 지표가 수집되는지, tracing provider(Tempo, Alloy OTLP)로 trace가 도달하는지 확인한다. 연결 복구는 [RUN-0005](./0005-kiali-observability-connectivity-runbook.md)을 따른다.

관측 상태(2026-12-02, 운영자 실행 live, 재생성하지 않은 기존 `k3d-hyhome`, 약 12:40-13:30Z):

- 1(CNI redirection): 관측됨. 주입된 `apps/adminer`와 `traefik/traefik` pod의 init container는 `istio-validation,istio-proxy`이고 `istio-init`은 없으며, `istio-cni-node` pod는 네 개였다.
- 2(STRICT mTLS plaintext 거부): 관측됨. 주입되지 않은 임시 namespace `mtls-probe`의 pod(curlimages/curl:8.11.1)에서 `curl http://adminer.apps.svc.cluster.local:8080`이 `000`, `Connection reset by peer`, exit 56으로 거부됐고 namespace는 이후 삭제했다. 2026-12-10 약 16:04Z에 같은 probe를 운영자가 다시 실행해 `000`, `Connection reset by peer`, exit 56을 관측했고 namespace를 삭제했다. 주입된 workload 사이의 plaintext는 시험하지 않았다. 첫 `kubectl wait`는 image pull이 22.8초 걸려 시간 초과했다.
- 3(adminer canary): 정상 상태만 관측됨; Rollout 진행은 실행하지 않았다. `kubectl -n apps get rollouts.argoproj.io`에서 adminer가 Healthy, ready 1, want 1이었다.
- 4(Kiali): 관측됨. Kiali 그래프(운영자, 웹 UI)가 `apps`의 adminer 트래픽을 보여 줬고, Kiali 로그에 24시간 동안 prometheus·grafana·tracing 오류가 없었다.
- 4(tracing end to end): 관측됨. istiod mesh config의 `defaultProviders.tracing`은 `[otel-tracing]`이고 `alloy-external.platform.svc.cluster.local:4317`을 가리킨다. adminer sidecar `config_dump`에 opentelemetry가 71회 나오고, sidecar `/clusters`의 `outbound|4317||alloy-external...::192.168.0.13:4317`은 cx_connect_fail 0, rq_total 4, rq_success 4, rq_error 0, healthy였다. Tempo(서버 A) 검색이 `traefik.traefik`(`adminer:8080/*`)을 root로 하고 `adminer.apps` span을 가진 trace `9b0bb30bf745e97dbd1c71da25faf07c`를 반환했으며, `resource.service.name` 값에 adminer.apps와 traefik.traefik이 있었다. 이 관측은 2026-12-02의 익명 `4317` 경로에 대한 것이다. 인증 OTLP 전환 뒤 provider는 `alloy-k8s-otlp.monitoring.svc.cluster.local:4317`을 가리키고, 새 경로는 2026-12-10 약 15:25Z(읽기 전용 관측, `k3d-hyhome`)에 end-to-end로 관측됐다. adminer Ingress로 보낸 요청의 trace `c25433c1cafb9a736ef5e79b43f21ca8`이 Tempo에서 `traefik.traefik` root와 `adminer.apps` span을 가졌다. 같은 관측에서 ESO는 2.15.0 controller 셋이 1/1이고 ExternalSecret 8개와 `vault-backend`가 Ready였다. <!-- pragma: allowlist secret -->
- 저장소 밖 잔여: 서버 A 쪽에서 발견된 사항은 `hy-home.docker`로 저장소 밖에서 넘겼고, 이 런북은 그 결과를 소유하거나 주장하지 않는다.

##### Stop Conditions

중단 조건: 별도 목록 없음 — 이 런북은 중단 조건을 한곳에 모으지 않으며, 단계 안의 확인 조건은 Steps에 두고 실패 시 Escalation의 Next Owner와 Recovery or Forward Repair를 따른다.

#### Verification

##### Expected Results

```bash
# 정적 계약
./scripts/validate-infrastructure-contracts.sh

# 런타임
kubectl get clusterissuer mkcert-ca-issuer
kubectl -n istio-system get deploy istiod kiali

# TLS 접근
curl --fail --silent --show-error --cacert secrets/certs/rootCA.pem \
  https://kiali.hy-k8s.home.arpa -o /dev/null -w '%{http_code}\n'
```

- **Signals**: ClusterIssuer readiness, Istiod/Kiali deployment availability, ArgoCD Application health.

##### Unverified Conditions

- **Observed 2026-12-02 (read-only, `k3d-hyhome`)**: ESO storedVersions(핵심 CRD `v1`만), v0.17.0 controller, ExternalSecret 7개와 `vault-backend` Ready; Istio CRD 15개, `istiod`·`istio-cni` 1.31.4, Kiali 2.10.0, ESO·Istio Application Synced/Healthy, `apps`의 STRICT PeerAuthentication과 adminer의 `istio-proxy` sidecar.
- **Observed 2026-12-02 (operator-run live, `k3d-hyhome`, 약 12:40-13:30Z)**: ESO CRD conversion `None`(네 CRD), 저장소 밖 `v1beta1` client는 API 서버 계수기 출력 없음(계수기가 약 하루분이고 미제공 version의 label이 다를 수 있어 제한적), adminer canary Rollout Healthy(ready 1, want 1), `istiod` CNI redirection(`istio-init` 없음, `istio-cni-node` 4개), unmeshed pod의 plaintext 거부(`Connection reset by peer`, exit 56), Kiali 그래프와 24시간 무오류 로그, tracing end to end(Alloy OTLP `rq_success 4`, Tempo trace `9b0bb30bf745e97dbd1c71da25faf07c`). 세부는 Steps의 각 관측 상태 목록에 있다.
- **Observed 2026-12-03 (operator-run live read-only, `k3d-hyhome`, 그날의 `main`, 약 01:55Z)**: node 4개 `Ready`(v1.35.0+k3s1); ArgoCD Application 22개 모두 Synced/Healthy(Git 경로는 그날의 `main`, chart는 ESO 0.17.0·Istio 1.31.4·Kiali 2.10.0·Rollouts 2.40.9·Traefik 42.1.3·cert-manager v1.17.2·Headlamp 0.41.0); 재시작 3회 초과 pod 없음; `vault-backend` Valid와 ExternalSecret 8개 모두 `SecretSynced`(인증 OTLP 전환이 더한 monitoring 항목 포함); adminer Rollout 1/1; `istiod`, `istio-cni-node` 4개, Kiali `Running`, sidecar 주입 namespace는 `apps`·`traefik`; `platform`의 Service와 EndpointSlice port가 Git과 같음(`alloy-external` 4322, `tempo-external` 3200, `valkey-external` 6379→26379); `alloy-k8s-logs` 10분 동안 전송 오류 0. 정상 상태 밖은 인증 OTLP 전환 확인에서 남은 `otlp-probe-*` pod 3개뿐이고, 약 54분 전 `istio-cni-node` 2개의 readiness 503 경고는 전환 시간대의 일시 상태로 지금은 재시작 없이 `1/1 Running`이다.
- **Observed 2026-12-03 (read-only, 재구축 뒤 `k3d-hyhome`, 약 09:16Z)**: 노드 4개 Ready(v1.36.6+k3s1); Application 22개 Synced/Healthy; cert-manager 1.21.3, ESO 2.15.0, Kiali 2.35.0; `vault-backend` Valid와 ExternalSecret 8개 `SecretSynced`; Kiali의 Prometheus 연결; adminer와 Traefik의 `istio-proxy` sidecar.
- **Observed 2026-12-27 (read-only, Phase 2 최신화 뒤 `k3d-hyhome`, `553ec1a8`)**: 노드 4개 Ready(v1.36.6+k3s1); Application 22개 Synced/Healthy(cert-manager `v1.22.0`, ESO `3.0.0`, Istio `1.32.2`, Kiali `2.36.1`, Rollouts `2.43.12`, Headlamp `0.47.0`, Traefik `43.4.0`; Bootstrap MetalLB `0.16.2`, Argo CD `10.20.4`/`v3.6.4`); ESO 핵심 CRD `storedVersions=["v1"]`, `vault-backend` Valid, ExternalSecret 8개 `SecretSynced`; `adminer:6.3.2` + `proxyv2:1.32.2` 네이티브 사이드카 카나리 `AnalysisRun` `Successful`·`Healthy`; `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_PLATFORM_GUARDRAILS=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh` 6/6 PASS. <!-- pragma: allowlist secret -->
- **Observed 2026-12-27 (read-only, SSD 바인드 마운트 재구축 뒤 `k3d-hyhome`, 약 06:20Z)**: 노드 4개 Ready(`v1.36.8+k3s1`, `rancher/k3s:v1.36.8-k3s1`), `/srv/k3d-hyhome/server-db` 바인드 마운트, `local-path-provisioner` 부재, `BestEffort` 파드 0개, Application 22개 Synced/Healthy, `vault-backend` Valid, ExternalSecret 8개 `SecretSynced`, 인증서 5개 Ready, `run-all.sh` 6/6 PASS, `argo`·`adminer`·`headlamp`·`kiali` HTTPS `200`과 `rollouts` `302`. 재구축 직후 첫 수 분 동안은 이미지 풀과 ESO·cert-manager webhook 준비 순서 때문에 일부 Application이 일시 `OutOfSync`/`Progressing`이었고 Argo CD 재시도로 스스로 수렴했다.
- **Not applicable**: 반영 전 백업은 ESO 0.17.0이 이미 반영돼 있어 실행하지 않았다.
- **Unobserved until run**: 클러스터 밖의 `v1beta1` client가 없다는 증명은 관측되지 않은 상태다(계수기 제한). 서버 B의 Tempo·Alloy 쪽 사항은 `hy-home.docker`로 넘겼으며 이 저장소에서 관측하지 않았다. 2026-12-03 점검이 다루지 않은 것: 외부 chart render(마지막 실행 2026-12-02). 2026-12-03 지표 확인에서 traefik에서 adminer로 가는 요청의 `istio_requests_total`이 `connection_security_policy="mutual_tls"`로 관측됐고, 같은 확인에서 이 cluster의 `istio_requests_total`이 HOME Prometheus에 들어왔다.
- **Evidence to Capture**: static contract output, relevant Kubernetes events, cert-manager logs, Kiali Prometheus connection logs.

##### Lifecycle Traceability

| Promoted owner | Trigger or control | Evidence or recovery owner |
| --- | --- | --- |
| [Service Mesh and cert-manager Operations Policy](../02.policies/0002-service-mesh-cert-manager-policy.md) | Initial expansion or recovery of cert-manager, Istio, or Kiali must preserve CA-secret, namespace-injection, and sync-wave controls. | Platform operator captures ClusterIssuer, ingress/TLS, deployment, and static-contract evidence; approved break-glass operator owns bounded recovery actions. |

#### Escalation

##### Next Owner

이 저장소의 운영 비상 연락·승인 담당자는 [Stage 05 Owners](../README.md#owners)를 따른다. 담당자 지정은 이 절차의 개별 실행 승인이 아니다.

CA 입력을 복구할 수 없거나 승인된 조치 뒤에도 ClusterIssuer가 준비되지 않으면
[서비스 메시·cert-manager 운영 정책](../02.policies/0002-service-mesh-cert-manager-policy.md)을 담당하는 플랫폼 운영자에게 넘긴다.

##### Recovery or Forward Repair

확장 변경을 되돌릴 때는 operator-approved 범위와 적용 전 Git 리비전을 확인한다.
기본 플랫폼 변경은 [RUN-0001의 롤백 절차](./0001-argocd-platform-bootstrap-runbook.md#recovery-or-forward-repair)를
따른다. 확장 Application 설정을 되돌린 뒤 이 런북의 Expected Results로 영향받은
컴포넌트와 Git·ArgoCD 상태를 다시 대조한다.

##### Recovery Procedures

###### cert-manager ClusterIssuer NotReady

**증상**: `kubectl get clusterissuer mkcert-ca-issuer` → `READY=False`

> **Execution boundary**: Secret 재주입과 controller 재시작은 bootstrap 또는 human-approved break-glass 전용이다.

```bash
# 1. rootCA Secret 존재 확인
kubectl -n cert-manager get secret mkcert-root-ca

# 2. Secret 없으면 재주입 (bootstrap/break-glass only)
kubectl -n cert-manager create secret tls mkcert-root-ca \
  --cert=secrets/certs/rootCA.pem \
  --key=secrets/certs/rootCA-key.pem \
  --dry-run=client -o yaml | kubectl apply -f -

# 3. cert-manager controller 재시작
kubectl -n cert-manager rollout restart deploy/cert-manager

# 4. ClusterIssuer Ready=True 대기 (최대 60초)
kubectl wait clusterissuer mkcert-ca-issuer \
  --for=condition=Ready --timeout=60s
```

###### Istiod CrashLoop / OOMKilled

**증상**: `kubectl -n istio-system get pods -l app=istiod` → CrashLoopBackOff 또는 OOMKilled

```bash
# 1. 자원 사용량 확인
kubectl -n istio-system top pod -l app=istiod

# 2. istiod 자원 값은 gitops/apps/root/platform-istiod-app.yaml의 inline Helm values가 소유한다.
#    POL-0002은 requests를 cpu 100m, memory 128Mi 아래로 낮추지 않는다.
#    값 조정이 필요하면 해당 Application을 수정·커밋한 뒤 ArgoCD sync로 반영한다.

# 3. 재시작 (operator-approved restart only)
kubectl -n istio-system rollout restart deploy/istiod
```

###### Kiali "No Prometheus" 오류

Kiali의 Prometheus·Grafana·Tempo 연결 복구는
[RUN-0005](./0005-kiali-observability-connectivity-runbook.md)을 따른다.

###### Istio CRD 없이 istiod 설치 오류

**증상**: `platform-istiod` ArgoCD app sync 실패 — CRD not found

```bash
# 1. istio-base sync 상태 확인
argocd app get platform-istio-base

# 2. operator-triggered reconciliation only (sync-wave 강제). --prune은 리소스를 삭제하므로 operator 승인이 필요하다
argocd app sync platform-istio-base --prune

# 3. CRD 설치 확인 후 istiod sync
kubectl get crd | grep istio.io | wc -l
# operator-triggered reconciliation only
argocd app sync platform-istiod
```
