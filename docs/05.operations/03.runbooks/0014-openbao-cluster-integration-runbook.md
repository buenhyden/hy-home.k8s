---
title: "OpenBao Cluster Integration Runbook"
version: "0.2.0"
type: "operation/runbook"
status: "in-review"
owner: "platform"
updated: "2026-12-03"
artifact_id: "RUN-0014"
---

# OpenBao Cluster Integration Runbook

## 문서 개요

### 목적과 독자

이 런북은 `hy-home.k8s` 클러스터와 OpenBao의 연결을 유지하는 운영자에게 실행 절차를 제공한다. 클러스터를 다시 만들 때의 새 API 서버 CA 등록이 중심이다.

### 책임과 적용 범위

이 런북은 클러스터 운영자가 실행하는 절차를 소유한다. OpenBao 서버, policy와 role, root 발급, 비밀 원본은 hy-home.docker가 소유하며 그쪽 절차는 hy-home.docker RUN-0096과 RUN-0085에 있다. OpenBao 쪽 값이 서로 다르면 RUN-0096을 따른다.

## 내용 계약

### 입력과 전제

운영자 OIDC 계정, hy-home.docker checkout, 이 저장소 checkout과 Docker가 필요하다.

### 본문과 규칙

#### Trigger and Scope

##### Trigger

| 상황 | 실행할 절 |
| --- | --- |
| hy-home.k8s 클러스터 재구축(새 API 서버 CA) | [클러스터 재구축](#cluster-rebuild) |
| Kiali의 Grafana 토큰 만료(90일) | [Kiali Grafana 토큰 재발급](#kiali-grafana-token) |
| Argo CD 알림용 Slack 토큰 설정 또는 교체 | [Slack 토큰](#slack-token) |
| HOME Alloy의 k8s OTLP 토큰 교체 | [OTLP 토큰](#otlp-token) |
| OpenBao auth mount, policy 또는 role 유실 | hy-home.docker RUN-0096 Phase 5 전체(root 세션이 필요하다) |
| Prometheus API 비밀번호 교체 | hy-home.docker RUN-0096이 BLOCKED로 둔 상태다. 해소 전에는 실행하지 않는다 |

##### Targets

- 클러스터 `k3d-hyhome`과 그 API `https://192.168.0.13:6550`
- OpenBao `https://openbao.hy.home.arpa`의 `auth/kubernetes/config`와 `secret/platform/*`
- [ArgoCD 플랫폼 부트스트랩 런북](./0001-argocd-platform-bootstrap-runbook.md), [ArgoCD/ESO/OpenBao 복구 런북](./0002-argocd-eso-vault-recovery-runbook.md)

#### Preflight

##### Authority

모든 변경 명령은 운영자가 승인하고 직접 실행한다. 클러스터 삭제는 에이전트에게 금지돼 있다. 토큰, 비밀번호와 KV 값은 채팅, 로그, Task에 남기지 않는다.

##### Environment

- 재구축하면 끝날 때까지 클러스터의 모든 서비스가 멈춘다. OpenBao 작업을 이어서 할 수 있을 때 시작한다.
- `infrastructure/k3d/k3d-cluster.yaml`의 변경은 먼저 `main`에 병합한다.
- 비밀 파일용 작업 디렉터리를 새로 만들고, 모든 절차를 같은 셸에서 이어 간다.

  ```bash
  umask 077
  export K8S_WORK=$(mktemp -d /tmp/bao-k8s.XXXXXX)
  ```

#### Procedure

##### Steps

| Step | Action | Expected Result | On Failure |
| --- | --- | --- | --- |
| 1 | 기존 클러스터를 삭제하고 잔여물을 확인한다 | container, network, volume 목록이 모두 비어 있다 | RUN-0001의 재구축 사전 점검에 따라 남은 container, network, volume을 지운다 |
| 2 | 새 클러스터를 만든다 | 노드 4개가 Ready다 | 중단하고 `docker logs`로 노드 원인을 확인한다 |
| 3 | 새 API 서버 CA를 파일로 내보낸다 | 인증서 fingerprint가 출력된다 | 빈 파일이거나 다른 context면 중단한다 |
| 4 | OpenBao client container에서 로그인하고 snapshot을 만든다 | snapshot 파일이 있다 | snapshot 없이 진행하지 않는다 |
| 5 | 새 CA를 `auth/kubernetes/config`에 등록한다 | `https://192.168.0.13:6550`이 출력된다 | 중단하고 hy-home.docker OpenBao 담당자에게 넘긴다 |
| 6 | bootstrap 토큰을 발급하고 검증한다 | 허용 경로는 읽히고 금지 경로는 403이다 | 금지 경로가 읽히면 토큰을 즉시 폐기하고 중단한다 |
| 7 | bootstrap을 실행한다 | 11/11까지 끝난다 | RUN-0001의 해당 단계 복구를 따른다 |
| 8 | ESO와 Application을 확인하고 토큰을 폐기한다 | 새로 동기화된 시각과 Ready가 확인되고 토큰 조회가 403이다 | 폐기를 확인하기 전에는 토큰 파일을 지우지 않는다 |

<a id="cluster-rebuild"></a>

###### 클러스터 재구축(새 API 서버 CA)

새 클러스터는 API 서버 CA가 새로 만들어진다. OpenBao가 이전 CA를 들고 있으면 ESO 로그인이 실패한다.

1. 기존 클러스터를 삭제한다. 세 목록이 모두 비어야 한다. 컨테이너 종료가 늦어 삭제가 실패하면, 컨테이너가 `Exited`가 된 뒤 같은 명령을 한 번 더 실행한다.

   ```bash
   # operator-approved: deletes the cluster and every workload on it
   k3d cluster delete hyhome
   docker ps -a --filter name=k3d-hyhome
   docker network ls --filter name=k3d-hyhome
   docker volume ls --filter name=k3d-hyhome
   ```

2. hy-home.k8s 저장소 루트에서 새 클러스터를 만든다. bootstrap이 이 클러스터를 재사용한다.

   ```bash
   # bootstrap-only, operator-approved
   k3d cluster create --config infrastructure/k3d/k3d-cluster.yaml --timeout 600s --no-rollback
   kubectl --context k3d-hyhome get nodes
   docker network inspect k3d-hyhome --format '{{range .IPAM.Config}}{{.Subnet}}{{end}}'
   ```

   subnet은 `10.250.0.0/24`여야 한다.

3. 공개 정보인 새 CA를 내보낸다.

   ```bash
   # operator-approved: writes the public cluster CA only
   kubectl --context k3d-hyhome config view --raw --minify -o jsonpath='{.clusters[0].cluster.certificate-authority-data}' | base64 -d > "$K8S_WORK/k3d-ca.crt"
   openssl x509 -in "$K8S_WORK/k3d-ca.crt" -noout -fingerprint -sha256
   ```

4. 같은 셸에서 **hy-home.docker 저장소 루트로 이동해** 일회용 client container를 띄운다. 브라우저가 다른 컴퓨터에 있으면 먼저 `ssh -L 8250:localhost:8250 <host>`로 포트를 넘긴다.

   ```bash
   # operator-approved: starts a throwaway OpenBao client
   IMG=$(docker compose config --images openbao)
   docker run --rm -it --network host --user "$(id -u):$(id -g)" -e HOME=/tmp -e BAO_ADDR=https://openbao.hy.home.arpa -e BAO_CACERT=/ca.pem -v "$PWD/secrets/certs/rootCA.pem:/ca.pem:ro" -v "$K8S_WORK:/s/k8s" --entrypoint sh "$IMG"
   ```

   5~7번과 마지막 토큰 폐기는 이 container 안에서 실행한다. 폐기할 때까지 container를 닫지 않는다.

5. 로그인하고 snapshot을 만든 뒤 새 CA를 등록한다.

   ```sh
   # operator-approved, inside the OpenBao client container only
   umask 077; mkdir -p /tmp/c
   bao login -no-print -method=oidc -path=oidc role=home-admin
   bao operator raft snapshot save /s/k8s/pre-change.snap
   bao write auth/kubernetes/config kubernetes_host=https://192.168.0.13:6550 kubernetes_ca_cert=@/s/k8s/k3d-ca.crt disable_local_ca_jwt=true
   bao read -field=kubernetes_host auth/kubernetes/config
   ```

6. 2시간짜리 bootstrap 토큰을 파일로 발급한다.

   ```sh
   # operator-approved, inside the OpenBao client container only
   bao write -field=token auth/token/create/k8s-bootstrap ttl=2h explicit_max_ttl=2h > /s/k8s/k8s-bootstrap.token
   ```

7. 토큰이 필요한 경로만 읽는지 확인한다. 출력에는 성공 여부만 나온다.

   ```sh
   # operator-approved, inside the OpenBao client container only
   T="$(cat /s/k8s/k8s-bootstrap.token)"; test -n "$T"
   BAO_TOKEN="$T" bao read secret/data/platform/argocd >/dev/null 2>&1 && echo "allowed path: ok"
   BAO_TOKEN="$T" bao read secret/data/hy-home/02-auth/keycloak >/dev/null 2>/tmp/c/forbidden.err && echo "LEAK: revoke this token" || grep -c 'permission denied' /tmp/c/forbidden.err
   unset T
   ```

   `allowed path: ok`와 `1`이 나와야 한다. 다른 오류는 판정 불가이므로 중단한다.

8. **다른 터미널에서**, hy-home.k8s 저장소 루트로 이동해 bootstrap을 실행한다. `Vault token:`에 `$K8S_WORK/k8s-bootstrap.token`의 토큰을 넣는다. 새 터미널에서는 `K8S_WORK`를 다시 지정한다.

   ```bash
   # bootstrap-only, operator-approved
   export VAULT_CA_FILE="$PWD/secrets/certs/rootCA.pem"
   ./infrastructure/bootstrap-local.sh
   ```

   `[5/11]`에서 MetalLB 설치가 `context deadline exceeded`로 끝나면 같은 명령을 한 번 더 실행한다. 새 노드가 이미지를 처음 내려받느라 시한을 넘긴 경우다.

9. 새 CA 등록 **이후의** 동기화를 확인한다. 재구축 전의 Ready 상태는 증거가 아니다.

   ```bash
   kubectl --context k3d-hyhome get clustersecretstore vault-backend
   kubectl --context k3d-hyhome get externalsecrets -A
   kubectl --context k3d-hyhome -n argocd get applications
   ```

10. client container에서 토큰을 폐기한다. 조회가 403으로 거절되면 폐기된 것이다. 그다음 토큰 파일만 지우고, snapshot은 hy-home.docker의 `secrets/backup/openbao/`로 옮긴다.

    ```sh
    # operator-approved, inside the OpenBao client container only
    BAO_TOKEN="$(cat /s/k8s/k8s-bootstrap.token)" bao token revoke -self
    BAO_TOKEN="$(cat /s/k8s/k8s-bootstrap.token)" bao token lookup
    rm /s/k8s/k8s-bootstrap.token
    ```

<a id="kiali-grafana-token"></a>

###### Kiali Grafana 토큰 재발급

토큰은 90일 동안 유효하다. 발급은 Grafana 관리자 비밀번호가 필요하므로 hy-home.docker RUN-0096의 5.1a를 따른다. 결과는 `$K8S_WORK/grafana-kiali.token`이다. 이전 토큰은 새 토큰을 확인할 때까지 지우지 않는다.

```sh
# operator-approved, inside the OpenBao client container only
bao kv put secret/platform/grafana-api token=@/s/k8s/grafana-kiali.token
```

Kiali는 시작할 때 토큰을 읽으므로 pod도 다시 만든다.

```bash
# operator-approved
kubectl --context k3d-hyhome -n istio-system annotate externalsecret kiali-grafana-auth force-sync="$(date +%s)" --overwrite
kubectl --context k3d-hyhome -n istio-system delete pod -l app.kubernetes.io/name=kiali
```

<a id="slack-token"></a>

###### Slack 토큰

`$K8S_WORK/slack.token`을 편집기로 만든다. 토큰을 `echo`하지 않는다. Slack bot 토큰(`xoxb-`)이어야 한다.

```sh
# operator-approved, inside the OpenBao client container only
bao kv put secret/platform/notifications slack_token=@/s/k8s/slack.token
```

```bash
# operator-approved
kubectl --context k3d-hyhome -n argocd annotate externalsecret argocd-notifications-secret force-sync="$(date +%s)" --overwrite
kubectl --context k3d-hyhome -n argocd get externalsecret argocd-notifications-secret
```

확인한 뒤 `$K8S_WORK/slack.token`을 지운다.

<a id="otlp-token"></a>

###### OTLP 토큰

클러스터의 Alloy가 HOME Alloy(`192.168.0.13:4322`)로 보낼 때 쓰는 값이다. 원본은 hy-home.docker의 `secrets/observability/alloy/k8s_otlp_token.txt`이고, 두 값이 다르면 전송이 401로 거부된다. 4번의 `docker run`에 `-v "$PWD/secrets/observability/alloy/k8s_otlp_token.txt:/s/k8s-otlp:ro"`를 더해 실행한다.

```sh
# operator-approved, inside the OpenBao client container only
bao kv put secret/platform/k8s-otlp token=@/s/k8s-otlp
```

```bash
# operator-approved
kubectl --context k3d-hyhome -n monitoring annotate externalsecret k8s-otlp-token force-sync="$(date +%s)" --overwrite
```

##### Stop Conditions

- 새 CA 파일이 비어 있거나 다른 클러스터의 것이다.
- bootstrap 토큰이 허용되지 않은 경로를 읽는다.
- DNS, TLS, timeout, sealed 오류로 판정할 수 없다. 이런 오류를 거절이나 폐기 성공으로 보지 않는다.
- OpenBao 앞에 SSO나 허용 목록을 두라는 요청이 있다.

#### Verification

##### Expected Results

- `vault-backend`가 Valid이고, 모든 ExternalSecret이 CA 등록 이후 시각에 `SecretSynced`다.
- 모든 Argo CD Application이 Synced/Healthy다.
- bootstrap 토큰 조회가 403으로 거절된다.

##### Unverified Conditions

- **Observed 2026-12-03 (`k3d-hyhome`, Kubernetes 1.36.6)**: 클러스터 재구축을 이 순서로 실행했다. 노드 4개 Ready, Application 22개 Synced/Healthy, ExternalSecret 8개 `SecretSynced`, 인증서 5개 Ready였다. bootstrap 토큰 폐기는 운영자가 완료했다고 보고했다.
- **Unobserved**: Kiali Grafana, Slack, OTLP 토큰 절차는 hy-home.docker RUN-0096(2.1.0)에서 옮겼고 아직 실행하지 않았다.

##### Lifecycle Traceability

| Promoted owner | Trigger or control | Evidence or recovery owner |
| --- | --- | --- |
| [K8s GitOps Operations Policy](../02.policies/0001-k8s-gitops-operations-policy.md) | 클러스터 재구축 | 플랫폼 운영자가 노드, ESO와 Application 상태를 기록한다 |

#### Escalation

##### Next Owner

OpenBao 로그인, policy, role 또는 폐기 실패는 hy-home.docker의 OpenBao 담당자에게 넘긴다. 클러스터 생성과 bootstrap 실패는 플랫폼 운영자가 맡는다.

##### Recovery or Forward Repair

- **Kubernetes 버전:** `infrastructure/k3d/k3d-cluster.yaml`의 이미지를 이전 버전으로 되돌려 병합하고 재구축을 다시 실행한다.
- **OpenBao:** 5번의 snapshot이 복구 지점이다. 복원은 hy-home.docker의 OpenBao 런북으로만 한다.
- **저장 데이터:** 클러스터에 영구 볼륨이 없으면 잃을 데이터가 없다. 재구축 전에 `kubectl get pvc -A`로 확인한다.

## 적용과 확인

### 적용 방법

Trigger 표에서 상황을 고르고 그 절만 실행한다.

### 확인 기준

Verification의 결과를 새 CA 등록 이후 시각으로 확인한다.

## 관계와 출처

### 관련 문서

관련 문서와 정본 링크는 Targets에 있다.

### 외부 근거

hy-home.docker RUN-0096(hy-home.k8s Integration Runbook)이 OpenBao 쪽 원본 절차다. 그 저장소가 정책과 비밀 원본을 소유한다.
