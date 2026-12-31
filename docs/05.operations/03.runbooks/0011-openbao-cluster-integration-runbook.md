---
title: "OpenBao Cluster Integration Runbook"
version: "1.2.2"
type: "operation/runbook"
status: "active"
owner: "platform"
updated: "2026-12-31"
artifact_id: "RUN-0011"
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
| hy-home.docker가 OpenBao 유지보수 창을 연다(snapshot·복원, server 업그레이드 또는 호스트 재부팅) | [OpenBao 유지보수 창](#openbao-window) |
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
- 재구축으로 적용할 Istio 버전 변경은 병합과 재구축을 한 작업으로 묶거나, 재구축까지 Istio Application의 자동 동기화를 멈춘다. 병합만 하면 실행 중인 클러스터에 바로 적용된다.
- 비밀 파일용 작업 디렉터리를 새로 만들고, 모든 절차를 같은 셸에서 이어 간다.

  ```bash
  umask 077
  export K8S_WORK=$(mktemp -d /tmp/bao-k8s.XXXXXX)
  echo "$K8S_WORK"
  ```


#### Procedure

##### Steps

| Step | Action | Expected Result | On Failure |
| --- | --- | --- | --- |
| 1 | 기존 클러스터를 삭제하고 잔여물을 확인한다 | container, network, volume 목록과 k3s 데이터베이스 폴더가 모두 비어 있다 | RUN-0001의 재구축 사전 점검에 따라 남은 container, network, volume을 지운다. 데이터베이스 폴더가 `MISSING`이나 `NOT EMPTY`이면 1번의 해당 조치를 하고 다시 확인한다 |
| 2 | 새 클러스터를 만든다 | 노드 4개가 Ready다 | 중단하고 `docker logs`로 노드 원인을 확인한다. 다시 만들기 전에 실패한 클러스터를 지우고 1번의 세 목록과 데이터베이스 확인을 반복한다 |
| 3 | 새 API 서버 CA를 파일로 내보낸다 | 인증서 fingerprint가 출력된다 | 빈 파일이거나 다른 context면 중단한다 |
| 4 | OpenBao client container를 시작하고 로그인한다 | 로그인이 오류 없이 끝난다 | 중단하고 OpenBao 로그인을 확인한다 |
| 5 | snapshot을 만들고 새 CA를 `auth/kubernetes/config`에 등록한다 | snapshot 파일이 있고 `https://192.168.0.13:6550`이 출력된다 | snapshot이 실패하면 등록하지 않는다. 중단하고 hy-home.docker OpenBao 담당자에게 넘긴다 |
| 6 | bootstrap 토큰을 파일로 발급한다 | 비어 있지 않은 토큰 파일이 있다 | 중단하고 OpenBao 권한을 확인한다 |
| 7 | 토큰이 읽는 경로를 확인한다 | 허용 경로는 읽히고 금지 경로는 403이다 | 금지 경로가 읽히면 토큰을 즉시 폐기하고 중단한다 |
| 8 | bootstrap을 실행한다 | 11/11까지 끝난다 | RUN-0001의 해당 단계 복구를 따른다 |
| 9 | ESO와 Application의 동기화를 확인한다 | 새로 동기화된 시각과 Ready가 확인된다 | RUN-0002의 복구를 따른다 |
| 10 | bootstrap 토큰을 폐기한다 | `revoked`가 출력된다 | 폐기를 확인하기 전에는 토큰 파일을 지우지 않는다 |

<a id="openbao-client"></a>

###### OpenBao client 시작과 로그인

Environment의 작업 디렉터리를 만든 셸에서 **hy-home.docker 저장소 루트로 이동해** 일회용 client를 띄운다. 브라우저가 다른 컴퓨터에 있으면 먼저 `ssh -L 8250:localhost:8250 <host>`로 포트를 넘긴다.

```bash
# operator-approved: starts a throwaway OpenBao client
IMG=$(docker compose config --images openbao)
docker run --rm -it --network host --user "$(id -u):$(id -g)" -e HOME=/tmp -e BAO_ADDR=https://openbao.hy.home.arpa -e BAO_CACERT=/ca.pem -v "$PWD/secrets/certs/rootCA.pem:/ca.pem:ro" -v "$K8S_WORK:/s/k8s" --entrypoint sh "$IMG"
```

```sh
# operator-approved, inside the OpenBao client container only
umask 077; mkdir -p /tmp/c
bao login -no-print -method=oidc -path=oidc role=home-admin
```

<a id="cluster-rebuild"></a>

###### 클러스터 재구축(새 API 서버 CA)

새 클러스터는 API 서버 CA가 새로 만들어진다. OpenBao가 이전 CA를 들고 있으면 ESO 로그인이 실패한다.

1. 먼저 저장 볼륨을 확인한다. `No resources found`가 나와야 삭제할 수 있다. 볼륨이 있으면 백업을 끝낸 뒤에 삭제한다. 연결 오류는 볼륨이 없다는 뜻이 아니므로 중단한다. 다만 `k3d cluster list`가 성공하고 `hyhome`이 없으면 이미 지워진 것이므로, 볼륨 확인과 삭제 명령을 건너뛰고 세 목록과 데이터베이스 확인부터 한다. 이번 작업의 2번에서 생성에 실패했고 아직 bootstrap하지 않은 클러스터라면, `docker logs`로 원인을 본 뒤 볼륨 확인을 건너뛰고 삭제 명령부터 실행한다.

   ```bash
   kubectl --context k3d-hyhome get pvc -A
   ```

   그다음 기존 클러스터를 삭제한다. 세 목록이 모두 비어야 한다. 컨테이너 종료가 늦어 삭제가 실패하면, 컨테이너가 `Exited`가 된 뒤 같은 명령을 한 번 더 실행한다.

   ```bash
   # operator-approved: deletes the cluster and every workload on it
   k3d cluster delete hyhome
   docker ps -a --filter name=k3d-hyhome
   docker network ls --filter name=k3d-hyhome
   docker volume ls --filter name=k3d-hyhome
   ```

   k3s 데이터베이스는 호스트 폴더 `/srv/k3d-hyhome/server-db`에 있어 클러스터를 지워도, 생성이 실패해 되돌려져도 남는다. 남은 채로 만들면 새 클러스터가 옛 상태로 시작하거나 토큰이 맞지 않아 뜨지 않을 수 있다. 새로 만들기 전에는 매번 확인하고, `EMPTY`가 나올 때만 다음 단계로 간다.

   ```bash
   sudo sh -c 'd=/srv/k3d-hyhome/server-db
   [ -d "$d" ] || { echo "MISSING"; exit 1; }
   out=$(ls -A "$d") || exit 1
   [ -z "$out" ] && echo "EMPTY" || { echo "NOT EMPTY"; exit 1; }'
   ```

   `MISSING`이면 `sudo install -d -m 0700 /srv/k3d-hyhome/server-db`로 만들고 다시 확인한다. `NOT EMPTY`이면 운영자가 옛 상태가 필요 없는지 확인한 뒤 폴더를 옮기고 빈 폴더를 만든다. 이 데이터베이스에는 클러스터의 Secret이 들어 있으므로 두 폴더 모두 root만 읽는다.

   ```bash
   # operator-approved: keeps the old datastore aside and starts empty
   sudo sh -eu -c 'd=/srv/k3d-hyhome/server-db
   ids=$(docker ps -aq --filter name=k3d-hyhome)
   [ -z "$ids" ] || { echo "STOP: k3d-hyhome containers still exist"; exit 1; }
   old="$d.old-$(date +%Y%m%d%H%M%S)"
   chmod 0700 "$d"
   mv -T "$d" "$old"
   install -d -m 0700 "$d"
   echo "saved: $old"'
   ```

   `saved:`가 나온 뒤 위 확인을 다시 실행한다.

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

4. [OpenBao client를 시작하고 로그인한다](#openbao-client). 5~7번과 10번은 그 container 안에서 실행하므로 끝까지 닫지 않는다.

5. snapshot을 만들고 새 CA를 등록한다. snapshot이 실패하면 등록하지 않는다.

   ```sh
   # operator-approved, inside the OpenBao client container only
   bao operator raft snapshot save /s/k8s/pre-change.snap && test -s /s/k8s/pre-change.snap && bao write auth/kubernetes/config kubernetes_host=https://192.168.0.13:6550 kubernetes_ca_cert=@/s/k8s/k3d-ca.crt disable_local_ca_jwt=true && bao read -field=kubernetes_host auth/kubernetes/config
   ```

6. 2시간짜리 bootstrap 토큰을 파일로 발급한다.

   ```sh
   # operator-approved, inside the OpenBao client container only
   bao write -field=token auth/token/create/k8s-bootstrap ttl=2h explicit_max_ttl=2h > /s/k8s/k8s-bootstrap.token
   ```

7. 토큰이 필요한 경로만 읽는지 확인한다. 출력에는 성공 여부만 나온다.

   ```sh
   # operator-approved, inside the OpenBao client container only
   T="$(cat /s/k8s/k8s-bootstrap.token)"
   if [ -n "$T" ]; then
     BAO_TOKEN="$T" bao token lookup >/dev/null 2>&1 && echo "lookup: ok"
     BAO_TOKEN="$T" bao read secret/data/platform/argocd >/dev/null 2>&1 && echo "allowed path: ok"
     if BAO_TOKEN="$T" bao read secret/data/hy-home/02-auth/keycloak >/dev/null 2>/tmp/c/forbidden.err; then echo "LEAK: revoke this token"; else grep -c 'permission denied' /tmp/c/forbidden.err; fi
   else echo "no token: issue it again"; fi
   unset T
   ```

   `lookup: ok`, `allowed path: ok`와 `1`이 나와야 한다. `lookup: ok`가 있어야 10번의 거절이 폐기의 증거가 된다. 다른 오류는 판정 불가이므로 중단한다.

8. **다른 터미널에서**, hy-home.k8s 저장소 루트로 이동해 bootstrap을 실행한다. `<path>`를 Environment에서 출력한 경로로 바꾸고 블록 전체를 한 번에 붙여 넣는다. 첫 줄들은 토큰을 화면에 출력하지 않고 클립보드에 넣는다(OSC 52). `Vault token:`에 붙여 넣는다. 터미널이 OSC 52를 지원하지 않으면 다른 창에서 `less "$K8S_WORK/k8s-bootstrap.token"`으로 열어 복사한다. `less`를 닫으면 화면에 남지 않는다.

   ```bash
   # bootstrap-only, operator-approved
   export K8S_WORK="<path>" VAULT_CA_FILE="$PWD/secrets/certs/rootCA.pem"
   test -s "$K8S_WORK/k8s-bootstrap.token" && printf '\033]52;c;%s\a' "$(base64 -w0 < "$K8S_WORK/k8s-bootstrap.token")" && ./infrastructure/bootstrap-local.sh
   ```

   `[5/11]`에서 MetalLB 설치가 `context deadline exceeded`로 끝나면 같은 명령을 한 번 더 실행한다. 새 노드가 이미지를 처음 내려받느라 시한을 넘긴 경우다.

9. 새 CA 등록 **이후의** 동기화를 확인한다. 재구축 전의 Ready 상태는 증거가 아니다.

   ```bash
   kubectl --context k3d-hyhome get clustersecretstore vault-backend
   kubectl --context k3d-hyhome get externalsecrets -A
   kubectl --context k3d-hyhome -n argocd get applications
   ```

10. client container에서 토큰을 폐기한다. `revoked`가 나올 때만 토큰 파일이 지워진다. 그다음 snapshot을 hy-home.docker의 `secrets/backup/openbao/`로 옮긴다.

    ```sh
    # operator-approved, inside the OpenBao client container only
    F=/s/k8s/k8s-bootstrap.token
    if [ -s "$F" ]; then
      BAO_TOKEN="$(cat "$F")" bao token revoke -self
      if BAO_TOKEN="$(cat "$F")" bao token lookup >/dev/null 2>/tmp/c/revoked.err; then echo "NOT REVOKED: keep the file and retry"
      elif grep -qE 'permission denied|invalid token' /tmp/c/revoked.err; then rm "$F" && echo "revoked"
      else echo "INDETERMINATE: keep the file"; fi
    else echo "no token file: the token was not revoked here"; fi
    ```

    1번에서 옛 데이터베이스를 옮겼다면, 9번 확인과 폐기가 끝난 뒤 이번 작업에서 `saved:`로 출력된 폴더를 모두, 하나씩 정확한 이름으로 지운다.

<a id="kiali-grafana-token"></a>

###### Kiali Grafana 토큰 재발급

토큰은 90일 동안 유효하다. 발급은 Grafana 관리자 비밀번호가 필요하므로 hy-home.docker RUN-0096의 5.1a를 따른다. 결과는 `$K8S_WORK/grafana-kiali.token`이다. 이전 토큰은 새 토큰을 확인할 때까지 지우지 않는다. 파일이 준비되면 [OpenBao client를 시작하고 로그인한다](#openbao-client).

```sh
# operator-approved, inside the OpenBao client container only
tr -d '\r\n' < /s/k8s/grafana-kiali.token > /tmp/c/value && test -s /tmp/c/value && bao kv put secret/platform/grafana-api token=@/tmp/c/value
```

Kiali는 시작할 때 토큰을 읽으므로 pod도 다시 만든다. 이전 Ready 상태는 새 토큰의 증거가 아니므로, 동기화 시각이 바뀌었는지 먼저 확인한다.

```bash
# operator-approved: 첫 조회와 요청이 성공하고, 동기화 시각이 바뀌고, Ready일 때만 synced가 나온다
state() { kubectl --context k3d-hyhome -n istio-system --request-timeout=5s get externalsecret kiali-grafana-auth -o jsonpath='{.status.refreshTime} {.status.conditions[?(@.type=="Ready")].status}'; }
resync() {
  BEFORE="$(state)" || return 1
  kubectl --context k3d-hyhome -n istio-system --request-timeout=5s annotate externalsecret kiali-grafana-auth force-sync="$(date +%s)" --overwrite || return 1
  for _ in $(seq 30); do
    NOW="$(state)" && [ -n "${NOW% *}" ] && [ "${NOW% *}" != "${BEFORE% *}" ] && [ "${NOW##* }" = "True" ] && return 0
    sleep 2
  done
  return 1
}
if resync; then echo "synced"; else echo "NOT SYNCED: 다시 만들지 않는다"; fi
```

`synced`가 나온 뒤에만 실행한다.

```bash
# operator-approved
kubectl --context k3d-hyhome -n istio-system delete pod -l app.kubernetes.io/name=kiali
```

Kiali가 Grafana에 연결되면 `$K8S_WORK/grafana-kiali.token`을 지운다.

<a id="slack-token"></a>

###### Slack 토큰

`$K8S_WORK/slack.token`을 편집기로 만든다. 토큰을 `echo`하지 않는다. Slack app의 Bot User OAuth Token이어야 한다. 파일이 준비되면 [OpenBao client를 시작하고 로그인한다](#openbao-client).

```sh
# operator-approved, inside the OpenBao client container only
tr -d '\r\n' < /s/k8s/slack.token > /tmp/c/value && test -s /tmp/c/value && bao kv put secret/platform/notifications slack_token=@/tmp/c/value
```

```bash
# operator-approved
kubectl --context k3d-hyhome -n argocd annotate externalsecret argocd-notifications-secret force-sync="$(date +%s)" --overwrite
kubectl --context k3d-hyhome -n argo-rollouts annotate externalsecret argo-rollouts-notification-secret force-sync="$(date +%s)" --overwrite
kubectl --context k3d-hyhome get externalsecrets -A | grep notification
```

Argo CD와 Argo Rollouts가 같은 값을 쓴다. 확인한 뒤 `$K8S_WORK/slack.token`을 지운다.

<a id="otlp-token"></a>

###### OTLP 토큰

Alloy는 token 파일의 내용을 그대로 보내므로 저장하는 값 끝에 줄바꿈이 없어야 한다. 아래 명령의 `tr -d`를 빼지 않는다.

클러스터의 Alloy가 HOME Alloy(`192.168.0.13:4322`)로 보낼 때 쓰는 값이다. 원본은 hy-home.docker의 `secrets/observability/alloy/k8s_otlp_token.txt`이고, 두 값이 다르면 전송이 401로 거부된다. [OpenBao client](#openbao-client)의 `docker run`에 `-v "$PWD/secrets/observability/alloy/k8s_otlp_token.txt:/s/k8s-otlp:ro"`를 더해 시작하고 로그인한다.

```sh
# operator-approved, inside the OpenBao client container only
tr -d '\r\n' < /s/k8s-otlp > /tmp/c/value && test -s /tmp/c/value && bao kv put secret/platform/k8s-otlp token=@/tmp/c/value
```

Alloy는 시작할 때 token을 읽으므로, 동기화 시각이 바뀐 것을 확인한 뒤 다시 시작한다.

```bash
# operator-approved: 첫 조회와 요청이 성공하고, 동기화 시각이 바뀌고, Ready일 때만 synced가 나온다
state() { kubectl --context k3d-hyhome -n monitoring --request-timeout=5s get externalsecret k8s-otlp-token -o jsonpath='{.status.refreshTime} {.status.conditions[?(@.type=="Ready")].status}'; }
resync() {
  BEFORE="$(state)" || return 1
  kubectl --context k3d-hyhome -n monitoring --request-timeout=5s annotate externalsecret k8s-otlp-token force-sync="$(date +%s)" --overwrite || return 1
  for _ in $(seq 30); do
    NOW="$(state)" && [ -n "${NOW% *}" ] && [ "${NOW% *}" != "${BEFORE% *}" ] && [ "${NOW##* }" = "True" ] && return 0
    sleep 2
  done
  return 1
}
if resync; then echo "synced"; else echo "NOT SYNCED: 재시작하지 않는다"; fi
```

`synced`가 나온 뒤에만 실행한다.

```bash
# operator-approved
kubectl --context k3d-hyhome -n monitoring rollout restart deployment/alloy-k8s-logs
```

<a id="openbao-window"></a>

###### OpenBao 유지보수 창

창의 순서와 명령은 hy-home.docker RUN-0105가 소유한다. 이 클러스터의 운영자는 그 창에 대한 승인을 받은 뒤 RUN-0105의 명령을 직접 실행하며, 여기에는 명령을 복사하지 않는다.

| 창 | 이 클러스터에서 할 일 | 완료 조건 |
| --- | --- | --- |
| snapshot·복원(RUN-0105 W3~W3a). server 업그레이드 창도 이 단계를 거친다 | Argo CD application controller, ApplicationSet controller, External Secrets를 이 순서로 정지하고, snapshot 직전에 정지 상태를 다시 확인한다. W3a가 `RESTORE_ACCEPTED`로 끝날 때까지 정지를 유지한 뒤 원래 replica로 되돌린다. server 업그레이드 창에서는 RUN-0105 W7 뒤의 Finish에서 되돌린다 | `ESO_GATE_PASS`가 출력되고, 모든 Application이 Synced/Healthy다(gate는 Application 3개만 본다) |
| 호스트 재부팅(hy-home.docker SPEC-0001 W4, 곧 RUN-0105 W8 Cold Boot). RUN-0105 W4는 server 업그레이드로 다른 단계다 | writer를 정지하지 않는다. 이 클러스터도 함께 다시 시작하므로 노드를 먼저 확인하고, API가 거부되면 [RUN-0001](./0001-argocd-platform-bootstrap-runbook.md)의 Docker daemon 재시작 복구를 따른다. unseal과 OpenBao Agent 재시작이 끝난 뒤 ExternalSecret과 Application을 확인한다 | 노드 4개가 Ready이고, `vault-backend`가 Ready이고, `vault-backend`를 쓰는 모든 ExternalSecret이 unseal 이후 시각에 `SecretSynced`이며, 모든 Application이 Synced/Healthy다 |

- **실행 방법:** server 업그레이드가 없는 창에서 RUN-0105의 window driver를 쓰면 `writers`와 `resume` 단계가 정지와 복구를 하므로 `k8s-writers.sh`를 따로 실행하지 않는다. 업그레이드 창에는 driver를 쓰지 않는다. driver 없이 할 때는 K8s Writer Stop 절과 Finish 절을 따른다.
- **정지 중 영향:** GitOps 조정과 비밀 갱신이 멈춘다. 기존 Kubernetes Secret은 남는다. `main`에 병합해도 클러스터에 반영되지 않는다.
- **상태 보존:** 정지할 때 출력된 `P01_K8S_STATE` 디렉터리에 원래 replica가 있다. tmpfs에 있어 마지막 로그인 세션이 끝나거나 재부팅하면 사라진다. 창의 보호 기록에 보존하고, Linger나 별도 로그인 세션을 유지하며, 복구 전에는 재부팅하지 않는다.
- **중단할 때:** 정지 확인이 실패하면 snapshot을 진행하지 않는다. 정지한 뒤 창을 일찍 끝내려면 driver를 `resume`부터 실행하고, 단계가 실패해 멈췄으면 RUN-0105의 Abort and Cleanup Rules와 driver가 출력한 복구 명령을 따른다. driver 없이 진행한 창은 일찍 끝내든 실패로 멈추든 Abort and Cleanup Rules에 따라 `k8s-writers.sh restore`로 복구한다. `WRITERS_RESTORED`는 replica 복구만 뜻하므로 ExternalSecret과 Application을 따로 확인한다. 복구가 실패하면 다시 정지하지 않고 원래 UID와 replica, 남은 pod, 담당자를 Task에 기록한다.
- **상태 확인:** Application의 Synced/Healthy와 ExternalSecret의 Ready는 멈추기 전 값일 수 있다. Application의 `.status.reconciledAt`은 writer 복구 또는 재부팅 이후인지, ExternalSecret의 `.status.refreshTime`은 writer 복구 또는 unseal 이후인지 함께 확인한다.
- **강제 갱신:** 원인을 조사한 뒤 별도 승인을 받아 대상마다 한 번만 한다. snapshot·복원 창에서는 RUN-0105의 Forced Refresh Fallback을 따른다. 재부팅 창에서는 정지 단계의 상태가 없어 `k8s-writers.sh force-refresh`를 쓸 수 없다. 갱신 주기가 1시간이므로 오류가 없으면 그만큼 기다린 뒤 판단한다.
- **대상 수:** `k8s-writers.sh`와 window driver는 `vault-backend`를 쓰는 ExternalSecret 수를 8개로 고정한다. 이 저장소에서 그 수를 바꾸면 다음 창 전에 hy-home.docker 담당자에게 알린다.

##### Stop Conditions

- 새 CA 파일이 비어 있거나 다른 클러스터의 것이다.
- bootstrap 토큰이 허용되지 않은 경로를 읽는다.
- DNS, TLS, timeout, sealed 오류로 판정할 수 없다. 이런 오류를 거절이나 폐기 성공으로 보지 않는다.
- OpenBao 앞에 SSO나 허용 목록을 두라는 요청이 있다.

#### Verification

##### Expected Results

- `vault-backend`가 Valid이고, 모든 ExternalSecret이 CA 등록 이후 시각에 `SecretSynced`다.
- 모든 Argo CD Application이 Synced/Healthy다.
- Istio 버전을 바꾼 재구축이면 STRICT mTLS, `adminer` canary, Kiali, telemetry와 tracing provider도 확인한다.
- bootstrap 토큰 조회가 403으로 거절된다.

##### Unverified Conditions

- **Observed 2026-12-03 (`k3d-hyhome`, Kubernetes 1.36.6)**: 클러스터 재구축을 이 순서로 실행했다. 노드 4개 Ready, Application 22개 Synced/Healthy, ExternalSecret 8개 `SecretSynced`, 인증서 5개 Ready였다. bootstrap 토큰 폐기는 운영자가 완료했다고 보고했다.
- **Observed 2026-12-27 (`k3d-hyhome`, Kubernetes 1.36.8)**: SSD 바인드 마운트 재구축에서 이 순서(삭제, 생성, CA 추출, snapshot 뒤 CA 등록, bootstrap 토큰 확인, bootstrap, 동기화 확인, 토큰 폐기)를 실행했다. 노드 4개 Ready, `vault-backend` Valid, ExternalSecret 8개 `SecretSynced`, 인증서 5개 Ready, Application 22개 Synced/Healthy였다. bootstrap 토큰 폐기와 snapshot 이동은 운영자가 완료했다고 보고했다. 재구축 직후 수 분 동안은 ESO webhook 준비 전이라 일부 Application이 일시 `OutOfSync`였고 Argo CD 재시도로 수렴했다.
- **Unobserved**: [OpenBao 유지보수 창](#openbao-window) 절은 2026-12-30에 hy-home.docker `6657cf2`의 RUN-0105, `k8s-writers.sh`와 SPEC-0001 계획을 읽고 썼으며 이 절의 순서로 실행한 적은 없다. SPEC-0001 W4가 가리키는 RUN-0105 Finish는 정지 단계가 만든 상태를 요구하므로, 정지가 없는 재부팅 창에는 쓸 수 없다. hy-home.docker가 정리할 때까지는 [클러스터 재구축](#cluster-rebuild) 9번의 조회 명령에 노드 상태와 위 상태 확인 항목의 두 시각을 더해 절의 완료 조건을 확인한다.
- **Unobserved**: 클러스터 재구축 1번의 데이터베이스 확인과 폴더 교체 명령은 2026-12-31에 검토로 추가했다. 임시 폴더에서만 시험했고 실제 재구축에서는 아직 실행하지 않았다.
- **Unobserved**: 2026-12-03 검토 뒤 고친 명령(CA 등록, 토큰 확인과 폐기, 클립보드 복사)은 아직 실행하지 않았다. Kiali Grafana, Slack, OTLP 토큰 절차는 hy-home.docker RUN-0096(2.1.0)에서 옮겼고 아직 실행하지 않았다.

##### Lifecycle Traceability

| Promoted owner | Trigger or control | Evidence or recovery owner |
| --- | --- | --- |
| [K8s GitOps Operations Policy](../02.policies/0001-k8s-gitops-operations-policy.md) | 클러스터 재구축 | 플랫폼 운영자가 노드, ESO와 Application 상태를 기록한다 |

#### Escalation

##### Next Owner

OpenBao 로그인, policy, role 또는 폐기 실패는 hy-home.docker의 OpenBao 담당자에게 넘긴다. 클러스터 생성과 bootstrap 실패는 플랫폼 운영자가 맡는다.

##### Recovery or Forward Repair

- **Kubernetes 버전:** `infrastructure/k3d/k3d-cluster.yaml`의 이미지, namespace의 `enforce-version`, 검사 스키마와 시험 클러스터 고정값을 함께 이전 버전으로 되돌려 병합하고 재구축을 다시 실행한다.
- **OpenBao:** 5번의 snapshot이 복구 지점이다. 복원은 hy-home.docker의 OpenBao 런북으로만 한다.
- **저장 데이터:** 클러스터를 지우면 영구 볼륨도 사라진다. [클러스터 재구축](#cluster-rebuild) 1번의 볼륨 확인이 재구축 전 조건이다.

## 적용과 확인

### 적용 방법

Trigger 표에서 상황을 고르고 그 절만 실행한다.

### 확인 기준

Verification의 결과를 새 CA 등록 이후 시각으로 확인한다. OpenBao 유지보수 창은 그 절의 완료 조건으로 확인하며, CA 등록과 bootstrap 토큰 항목은 적용하지 않는다.

## 관계와 출처

### 관련 문서

관련 문서와 정본 링크는 Targets에 있다.

### 외부 근거

hy-home.docker RUN-0096(hy-home.k8s Integration Runbook)이 OpenBao 쪽 원본 절차이고, RUN-0105(OpenBao 유지보수 창)가 창의 순서와 writer 정지 명령을 소유한다. 그 저장소가 정책과 비밀 원본을 소유한다.
