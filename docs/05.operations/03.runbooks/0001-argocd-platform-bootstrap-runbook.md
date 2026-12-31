---
title: "ArgoCD Platform Bootstrap Runbook"
version: "2.4.8"
type: "operation/runbook"
status: "active"
owner: "platform"
updated: "2026-12-31"
artifact_id: "RUN-0001"
---

# ArgoCD Platform Bootstrap Runbook

## 내용 계약

### 본문과 규칙

#### Trigger and Scope

##### Trigger

이 런북은 Linux server 기반 GitOps 플랫폼을 즉시 실행 가능한 체크리스트 순서로 부트스트랩하고, 오류 시그니처별 복구 절차를 제공한다.

- 신규 로컬 플랫폼 초기 구축
- 환경 재구축/복구
- 정책 검증 전 사전 점검

##### Targets

k3d 클러스터(`hyhome`, server 1 / agent 3, context `k3d-hyhome`) 구성, ArgoCD
설치, ESO/OpenBao 연동, 필수 management Valkey
(`valkey-external:6379` → host `26379`) 확인을 수행한다. Management와
development PostgreSQL은 별도의 host-loopback 선택 점검 대상이며 현재
K8s DB endpoint가 아니다.

관련 문서: **Incident and Postmortem Index**: [`../04.incidents/README.md`](../04.incidents/README.md); [로컬 GitOps 플랫폼 가이드](../01.guides/0005-local-gitops-platform.md)

#### Preflight

##### Authority

- 실행 운영자는 대상 k3d context, host 주소와 검토한 Git revision, 해당 bootstrap
  또는 복구 행위의 승인 범위와 현재 유효성을 먼저 확인한다. 클러스터 생성,
  Secret 생성, ArgoCD 로그인·동기화와 직접 적용은 이 문서 자체의 승인으로
  실행하지 않는다. 인증정보는 transcript와 Task에 남기지 않는다.

관련 문서: [로컬 GitOps 플랫폼 가이드](../01.guides/0005-local-gitops-platform.md)

##### Environment

Steps의 Checklist에서 호스트·CA 입력과 필수 Valkey 경로를 확인한다. 부트스트랩이나 복구 범위에 없는 변경은 중단한다.

#### Procedure

##### Steps

###### Checklist

- [ ] Linux server host의 native Docker Engine 정상 상태 (`docker context show`가 `default`)
- [ ] bootstrap 필수 CLI(`k3d`, `kubectl`, `helm`, `docker`, `curl`, `jq`, `openssl`, `rg`) 설치; `argocd` CLI는 운영 확인용
- [ ] `fs.inotify.max_user_instances` 512 이상 (bootstrap이 미달 시 중단)
- [ ] 외부 서비스 런타임은 별도 워크스페이스(repo)에서 기동됨 (`openbao`, `openbao-agent`, `mng-valkey`). Cluster는 management Valkey의 host `192.168.0.13:26379`에 닿는다(bootstrap이 이 도달성을 필수로 검사한다). 외부 `mng-pg`와 `dev-pg`의 기본 host publish는 각각 `127.0.0.1:25432`와 `127.0.0.1:25433`이고, `dev-valkey`는 Docker `dev_data_net` 안에서만 `6379`를 expose한다. 이 셋은 현재 K8s endpoint가 아니다. 과거 `postgres-ha`/`pg-router`와 Valkey cluster 절차는 현행 bootstrap 대상이 아니다
- [ ] k3d network `k3d-hyhome`은 `infrastructure/k3d/k3d-cluster.yaml`의 `subnet` `10.250.0.0/24`로 고정된다. 재구축이면 이전 cluster의 container·network·volume과 `/srv/k3d-hyhome/server-db`의 데이터가 남아 있지 않고, 재사용이면 그 network의 subnet이 고정값과 같다(4단계의 재구축 사전 점검)
- [ ] 새 cluster를 만들 때: `sudo`를 쓸 수 있고 `/srv/k3d-hyhome/server-db`가 빈 폴더로 있음. 폴더가 없을 때만 `sudo install -d -m 0700 /srv/k3d-hyhome/server-db`로 만든다(operator-approved). 비어 있지 않으면 RUN-0011 클러스터 재구축 1번을 따른다
- [ ] k8s router 주소 `192.168.0.14`가 host에 할당되어 있고, 외부 Traefik이 모든 주소의 80/443을 점유하지 않음
- [ ] (선택) `mng-pg` `127.0.0.1:25432`, `dev-pg` `127.0.0.1:25433`는 각 서비스 owner가 점검한다(bootstrap은 경고만 낸다). 이 localhost 결과를 K8s DB 접속으로 해석하지 않는다
- [ ] k3d API가 `192.168.0.13:6550`에 bind되고 인증서 SAN에 그 주소가 있음(`infrastructure/k3d/k3d-cluster.yaml`). 이전 설정(`0.0.0.0`)으로 만든 cluster는 재생성한다. OpenBao Kubernetes auth `kubernetes_host`도 `https://192.168.0.13:6550`
- [ ] OpenBao(`https://openbao.hy.home.arpa`, Vault API 호환) 접근 가능 및 unseal 상태
- [ ] 읽기 가능한 `VAULT_CA_FILE`과 대화형 `/dev/tty` 준비
- [ ] OpenBao의 `eso-read-platform` role에 `bound_audiences=vault` 설정(ESO ServiceAccount token은 `vault`와 API server audience를 함께 요청한다)
- [ ] OpenBao policy가 `infrastructure/vault/policies/eso-read.hcl`의 경로(`platform/argocd`, `platform/notifications`, `platform/prometheus-api`, `platform/grafana-api`, `platform/k8s-otlp`)를 읽기 허용
- [ ] `secrets/certs/cert.pem`, `secrets/certs/key.pem` 존재 및 ArgoCD host SAN 포함
- [ ] `secret/platform/argocd.valkey_password` 존재
- [ ] `secret/platform/notifications.slack_token` 존재. 없으면 알림 ExternalSecret이 Ready가 되지 않는다([RUN-0011](./0011-openbao-cluster-integration-runbook.md#slack-token))

1. 외부 런타임 연결성 및 OpenBao 상태를 점검한다.

   ```bash
   nc -z 192.168.0.13 26379
   # 해당 Docker 서비스의 host-loopback 준비를 선택 점검할 때만:
   # nc -z 127.0.0.1 25432 && nc -z 127.0.0.1 25433
   # 기존 cluster를 재사용할 때만(최초 실행에는 4단계 전까지 cluster가 없다):
   echo | openssl s_client -connect 192.168.0.13:6550 2>/dev/null |
     openssl x509 -noout -ext subjectAltName | rg '192\.168\.0\.13'
   curl --fail --silent --show-error --cacert secrets/certs/rootCA.pem \
     -o /dev/null -w '%{http_code}\n' \
     https://openbao.hy.home.arpa/v1/sys/health
   ```

2. 저장소의 OpenBao/ESO 계약을 값 조회 없이 정적으로 검증한다.

   ```bash
   "$HOME/.venvs/hyhome-validation/bin/python" scripts/validate-vault-eso-contracts.py --root .
   ```

3. ArgoCD TLS 인증서 입력을 확인한다.

   ```bash
   test -f secrets/certs/cert.pem
   test -f secrets/certs/key.pem
   openssl x509 -in secrets/certs/cert.pem -noout -ext subjectAltName | \
     rg 'argo\.hy-k8s\.home\.arpa|\*\.hy-k8s\.home\.arpa'
   ```

4. 부트스트랩 스크립트를 실행한다. 이 스크립트는 클러스터 생성, MetalLB·ArgoCD
   Helm 설치, namespace·Secret·ConfigMap 생성과 GitOps 루트 리소스 적용을 수행하는
   bootstrap-only 단계이며, ArgoCD가 클러스터를 소유한 뒤의 정상 변경 경로가 아니다.

   **재구축이면 아래 명령을 바로 실행하지 않는다.** RUN-0011 클러스터 재구축을 1번부터
   10번까지 따르며, bootstrap은 그 8번에서 실행한다.

   ```bash
   # bootstrap-only, operator-approved
   export VAULT_CA_FILE="$PWD/secrets/certs/rootCA.pem"
   ./infrastructure/bootstrap-local.sh
   ```

   스크립트는 토큰을 환경 변수나 명령 인자로 받지 않고 `/dev/tty`에서
   표시 없이 직접 입력받는다. `VAULT_ADDR`는 HTTPS여야 하고 CA 파일은
   읽을 수 있어야 하며(기본값 `secrets/certs/rootCA.pem`), 비대화형 또는 인증서 검증 생략 fallback은 없다.

   **재구축 사전 점검.** 기존 cluster를 지우고 다시 만들 때는 실행 전에
   잔여물이 없는지 확인한다. 세 목록이 모두 비어 있어야 한다.

   ```bash
   docker ps -a --filter name=k3d-hyhome
   docker network ls --filter name=k3d-hyhome
   docker volume ls --filter name=k3d-hyhome
   ```

   호스트 폴더 `/srv/k3d-hyhome/server-db`의 k3s 데이터베이스는 cluster를 지워도
   남는다. 새 cluster를 만들기 전에 [RUN-0011의 클러스터 재구축](./0011-openbao-cluster-integration-runbook.md#cluster-rebuild)
   1번에 따라 비어 있는지 확인한다. bootstrap도 새 cluster를 만들기 직전에 `sudo`로
   이 폴더를 읽어, 폴더가 없거나 비어 있지 않거나 읽을 수 없으면 중단한다.

   `k3d cluster delete`가 container를 멈추지 못해 잔여물이 남으면 container를
   먼저 지우고 그 다음 volume을 지운다. `docker rm`이 실패하면 `-f`를 쓰고,
   그래도 남으면 Docker daemon 재시작을 검토한다. daemon 재시작은 같은 host의
   hy-home.docker 서비스도 멈추므로 그 owner와 시점을 맞춘다.

   ```bash
   # operator-approved cleanup of a failed delete only
   docker rm <container-id>
   docker volume rm k3d-hyhome-images
   ```

   bootstrap은 cluster를 재사용할 때 `k3d-hyhome` network의 subnet이
   고정값과 다르면 RUN-0011 클러스터 재구축을 안내하며 중단한다. 고정 이전에 만든 cluster는
   RUN-0011 클러스터 재구축을 1번부터 10번까지 따라 다시 만든다. cluster를 지운 뒤
   바로 bootstrap을 실행하면 남은 데이터베이스 때문에 중단하고, 폴더만 비우고 실행하면
   새 CA 등록을 건너뛴다. 고정값을 바꾸는 변경은 반드시 `main`에 병합된
   뒤에 재구축한다. `root-platform`이 `main`을 동기화하므로 병합 전에 만든
   cluster는 이전 NetworkPolicy를 받아 API 접근을 잃는다.

   **노드 등록 시간 초과.** `[1/11]`에서 `Node k3d-hyhome-agent-N failed to get
   ready ... context deadline exceeded`로 끝나면 k3d가 모든 변경을 되돌린다.
   되돌려도 `/srv/k3d-hyhome/server-db`의 데이터는 남으므로 같은 명령을 바로 다시
   실행하지 않는다. host 부하로 한 노드가 대기 시한을 넘긴 경우가 많다. RUN-0011
   클러스터 재구축 1번의 세 목록과 데이터베이스 확인을 마치고, 2번의 생성 명령부터
   순서대로 진행한다. 2번은 대기 시한을 늘리고 되돌리기를 끄므로, 그 명령이 실패하면
   `docker logs`로 원인을 본 뒤 1번으로 돌아간다. 이미 발급한 token이 있으면 같은
   `$K8S_WORK`와 client container를 쓰고 6번을 건너뛴다. 7번에서 `lookup: ok`가 나오지
   않으면 10번으로 폐기를 먼저 확인한 뒤 6번에서 새로 발급한다.

   network subnet은 `10.250.0.0/24`여야 하고, bootstrap은
   `[1/11] Reuse existing k3d cluster`를 출력한다. 이 경로는 bootstrap의 router
   주소·port 점검을 건너뛰므로 `ip -4 addr | rg '192\.168\.0\.14'`로 router
   주소를 따로 확인한다. 노드가 다시 실패하면 container가 남아 있으므로
   `docker logs k3d-hyhome-agent-N 2>&1 | tail -50`으로 원인을 모은다.

   **Istio sidecar 보정(`[10.5/11]`).** Argo CD는 Application 사이의 wave에서
   health를 기다리지 않으므로, 주입 대상 namespace(`apps`, `traefik`)의
   Deployment가 istiod보다 먼저 떠서 `istio-proxy` 없이 돌 수 있다. 그러면
   STRICT mTLS가 그 요청을 거부해 Traefik 경유 요청이 502가 된다. bootstrap은
   마지막에 istiod가 available이 되기를 기다린 뒤 sidecar가 없는 Deployment를
   다시 시작한다. 주입 webhook `istio-sidecar-injector`가 생길
   때까지도 기다린다. Deployment가 아닌 소유자(예: Argo Rollout)는 경고만
   낸다. 시한을 넘기면 경고만 내므로, 그때는 아래로 확인하고 해당 workload를
   다시 시작한다.

   ```bash
   kubectl -n traefik get pods -o 'custom-columns=NAME:.metadata.name,INIT:.spec.initContainers[*].name'
   # operator-approved: only for a Deployment whose pods lack istio-proxy
   kubectl -n traefik rollout restart deployment/traefik
   ```

   **OpenBao 입력과 `.env`.** OpenBao는 hy-home.docker의 Docker 서비스이며,
   `bao` 명령은 hy-home.docker RUN-0096(k8s integration)이 정한 일회용 OpenBao
   client container 안에서 OIDC 로그인 뒤 실행한다. bootstrap은 token을
   `/dev/tty`에서만 읽고, 환경의 `VAULT_ADDR`(https만 허용)와 `VAULT_CA_FILE`만
   쓴다. `VAULT_TOKEN`과 `VAULT_SKIP_VERIFY`는 읽지 않으므로, `.env`에서 이
   값들을 내보내도 bootstrap의 인증이나 CA 검증은 바뀌지 않는다. 다른
   `VAULT_ADDR`를 내보낸 shell에서는 기본값 `https://openbao.hy.home.arpa`가
   덮어써지므로 실행 전에 확인한다.

   **bootstrap token 발급.** hy-home.docker RUN-0096 5.6–5.7로 `k8s-bootstrap` role token을
   client container의 `/s/k8s/k8s-bootstrap.token`(host `$K8S_WORK`)에
   발급하고, 그 token 자신으로 `secret/data/platform/argocd` 읽기가 되는지
   확인한다. bootstrap의 `Vault token:` 입력에는 이 token을 넣는다. 다른
   token이나 이미 회수한 token을 넣으면 `[2/11]`의 OpenBao 읽기가 403으로
   거부된다.

   **재구축 뒤 OpenBao Kubernetes auth CA 재등록.** 새 cluster는 새 API server
   CA를 가지므로 ESO 인증 전에 [RUN-0011의 클러스터 재구축](./0011-openbao-cluster-integration-runbook.md#cluster-rebuild)을
   따른다. cluster를 이미 다시 만들었고 위에서 token도 발급했다면 token을 발급할 때 쓴
   `$K8S_WORK`와 client container를 그대로 쓴다. RUN-0011 Environment의 새 작업
   디렉터리를 만들면 token 파일을 찾지 못해 token이 회수되지 않는다. bootstrap
   전에는 그 절차의 3~5번(CA 내보내기, client 로그인, snapshot 뒤 등록)과
   7번(token 확인)만 실행한다. 4번에서 이미 로그인한 container가 있으면 새로
   시작하지 않는다. 7번에서 `lookup: ok`가 나와야 10번의 거절이 회수의 증거가
   된다. bootstrap이 끝난 뒤 9번(동기화 확인)과 10번(token 회수)을 실행한다. 1~2번은
   cluster를 지우고 다시 만들며, 6번은 token 파일을 덮어써서 먼저 발급한 token을
   회수할 수 없게 하므로 이때는 실행하지 않는다. snapshot이 실패하면 등록하지
   않는다. 원래 token을 쓸 수 없으면 OpenBao 관리자가 accessor로 회수한다. token
   값은 채팅, 로그, Task에 남기지 않는다.

5. Bootstrap 결과로 생성되는 ingress TLS secret을 확인한다.

   ```bash
   kubectl -n argocd get secret argocd-local-tls -o jsonpath='{.type}'
   ```

6. ArgoCD 루트 앱 및 GitOps 경로 계약을 확인한다.

   ```bash
   test "$(kubectl -n argocd get application root-platform -o jsonpath='{.spec.source.path}')" = 'gitops/apps/root'
   test "$(kubectl -n argocd get application root-platform -o jsonpath='{.spec.source.targetRevision}')" = 'main'
   kubectl -n argocd get applications,applicationsets
   ```

7. ESO 및 OpenBao 기반 비밀 동기화를 확인한다.

   ```bash
   kubectl -n external-secrets get pods
   kubectl -n argocd get externalsecret,secret argocd-external-valkey
   ```

8. 외부 서비스 Kubernetes 인터페이스를 확인한다.

   ```bash
   kubectl -n platform get svc,endpointslice
   kubectl -n platform get svc valkey-external -o yaml
   ```

   `gitops/platform/external-services`는 `valkey-external` 외에 Tempo와
   인증 Alloy OTLP(`4322`) Service/EndpointSlice를 포함한다. Loki와 PostgreSQL
   항목은 없다.

9. 필수 management Valkey 경로를 클러스터 내부에서 확인한다(operator-approved
   일회성 probe Pod). localhost에
   게시된 `mng-pg`/`dev-pg`나 Docker 내부 `dev-valkey`로 이 검사를 바꿔
   실행하지 않는다. 현재 PostgreSQL용 K8s Service가 없으므로 여기서
   DB 접속 검사를 시도하지 않는다. `platform` namespace는 Pod Security
   `restricted`를 강제하므로 probe Pod에 그 기준의 securityContext를 준다.

   ```bash
   # operator-approved temporary probe Pod only
   kubectl --context=k3d-hyhome -n platform run svc-probe --rm -it --restart=Never \
     --image=busybox:1.36 --overrides='{"spec":{"securityContext":{"runAsNonRoot":true,"runAsUser":65534,"seccompProfile":{"type":"RuntimeDefault"}},"containers":[{"name":"svc-probe","image":"busybox:1.36","stdin":true,"tty":true,"command":["nc","-zvw3","valkey-external","6379"],"securityContext":{"allowPrivilegeEscalation":false,"capabilities":{"drop":["ALL"]}}}]}}'
   ```

10. ArgoCD 접속 후 프로젝트 경계와 앱 상태를 확인한다. 로컬 `argocd` CLI는
    `bootstrap-local.sh`가 고정한 버전(chart 10.20.13, Argo CD v3.6.7)과 호환되는 것을 쓴다. 서버 로그인만 쓴다: 이 Argo CD는 외부 Valkey를
    cache로 쓰고 cluster 안 `argocd-redis` pod가 없어서 `argocd login --core`
    뒤의 `app diff`가 `cannot find ready pod with selector ... argocd-redis`로
    실패한다. admin 비밀번호는 화면에 출력하지 않고 입력 프롬프트로 넣는다.

    ```bash
    # CLI 설치(사용자 경로)
    # operator-approved
    curl -sSfL -o ~/.local/bin/argocd \
      https://github.com/argoproj/argo-cd/releases/download/v3.6.7/argocd-linux-amd64
    chmod +x ~/.local/bin/argocd
    argocd version --client --short

    # 서버 로그인(비밀번호는 입력 프롬프트로)
    # operator-approved
    argocd login argo.hy-k8s.home.arpa --grpc-web --username admin
    argocd proj list
    argocd app list
    argocd app diff platform-external-services
    ```

| Step | Action | Expected Result | On Failure |
| --- | --- | --- | --- |
| 1 | 외부 런타임 연결성 및 OpenBao 상태를 점검한다 | management Valkey 연결 검사가 성공하고 OpenBao health 응답이 unsealed 상태다 | OpenBao가 sealed(status=503)이면 unseal 후 health를 다시 확인한다; 그 밖에는 중단하고 Escalation의 Next Owner(플랫폼 운영 정책 예외 경로)와 Recovery or Forward Repair를 따른다 |
| 2 | 저장소의 OpenBao/ESO 계약을 값 조회 없이 정적으로 검증한다 | 계약 검증기가 종료 코드 0을 반환한다. 이 결과는 live secret 동기화 증거가 아니다 | 중단하고 Escalation의 Next Owner(플랫폼 운영 정책 예외 경로)와 Recovery or Forward Repair를 따른다 |
| 3 | ArgoCD TLS 인증서 입력을 확인한다 | cert.pem과 key.pem이 존재하고 ArgoCD host SAN을 포함한다 | 중단하고 Escalation의 Next Owner(플랫폼 운영 정책 예외 경로)와 Recovery or Forward Repair를 따른다 |
| 4 | 부트스트랩 스크립트를 실행한다 | 4개 노드 Ready, argocd pod 정상, Traefik pod·svc 정상(NodePort 30080/30443, MetalLB 10.250.0.240) | bootstrap [2/11] 단계가 jq 오류로 중단되면 OpenBao 운영자가 경로·키·정책을 확인한 뒤 bootstrap을 재실행한다; 그 밖에는 중단하고 Escalation의 Next Owner(플랫폼 운영 정책 예외 경로)와 Recovery or Forward Repair를 따른다 |
| 5 | Bootstrap 결과로 생성되는 ingress TLS secret을 확인한다 | `argocd-local-tls`의 type이 `kubernetes.io/tls`다. Secret 내용은 출력하지 않는다 | 중단하고 Escalation의 Next Owner(플랫폼 운영 정책 예외 경로)와 Recovery or Forward Repair를 따른다 |
| 6 | ArgoCD 루트 앱 및 GitOps 경로 계약을 확인한다 | root-platform의 source.path가 gitops/apps/root이고 targetRevision이 main이다 | app path does not exist이면 gitops/apps/root 경로를 확인하고 앱을 재동기화한다; 그 밖에는 중단하고 Escalation의 Next Owner(플랫폼 운영 정책 예외 경로)와 Recovery or Forward Repair를 따른다 |
| 7 | ESO 및 OpenBao 기반 비밀 동기화를 확인한다 | 모든 namespace의 ExternalSecret과 ClusterSecretStore `vault-backend`가 Ready=True다 | WRONGPASS이면 ExternalSecret 재조정을 기다리고 지속되면 RUN-0002를 따른다; 그 밖에는 중단하고 Escalation의 Next Owner(플랫폼 운영 정책 예외 경로)와 Recovery or Forward Repair를 따른다 |
| 8 | 외부 서비스 Kubernetes 인터페이스를 확인한다 | management Valkey(valkey-external)만 현행 데이터 서비스 interface이며 PostgreSQL 항목은 없다 | 중단하고 Escalation의 Next Owner(플랫폼 운영 정책 예외 경로)와 Recovery or Forward Repair를 따른다; 외부 endpoint 복구는 External Endpoint Recovery를 따른다 |
| 9 | 필수 management Valkey 경로를 클러스터 내부에서 확인한다 | svc-probe에서 필수 management valkey-external:6379 연결 성공 | 중단하고 Escalation의 Next Owner(플랫폼 운영 정책 예외 경로)와 Recovery or Forward Repair를 따른다 |
| 10 | ArgoCD 접속 후 프로젝트 경계와 앱 상태를 확인한다 | argocd app list 및 sync 상태 확인 | 중단하고 Escalation의 Next Owner(플랫폼 운영 정책 예외 경로)와 Recovery or Forward Repair를 따른다 |

##### Stop Conditions

중단 조건: 별도 목록 없음 — 이 런북은 중단 조건을 한곳에 모으지 않으며, 단계 안의 확인 조건은 Steps에 두고 실패 시 Escalation의 Next Owner와 Recovery or Forward Repair를 따른다.

#### Verification

##### Expected Results

- [ ] `kubectl get nodes`에서 4개 노드 Ready 확인 (`CHECK_CONTROL_PLANE_ISOLATION=true bash infrastructure/verify/verify-cluster.sh`로 `k3d-hyhome-server-0` control-plane `NoSchedule` taint 및 L2 전용 MetalLB(`metallb-frr-k8s` 미존재) 확인)
- [ ] `kubectl -n argocd get pods` 정상
- [ ] `kubectl -n traefik get pods,svc` 정상(Traefik NodePort 30080/30443, MetalLB `10.250.0.240`); ingress controller는 Traefik이다
- [ ] `kubectl get svc,endpointslice -A | rg 'valkey-external'`에서 management
      Valkey만 현행 데이터 서비스 interface로 확인
- [ ] `kubectl get externalsecret -A`와 `kubectl get clustersecretstore vault-backend`가 모두 Ready=True
- [ ] `argocd app list` 및 sync 상태 확인
- [ ] `svc-probe`에서 필수 management `valkey-external:6379` 연결 성공.
      선택적 localhost PostgreSQL 점검 결과는 별도 host 증거로 기록

- **Signals**: ArgoCD health/sync, ESO sync status, pod readiness

###### Troubleshooting Matrix

| 에러 시그니처                                                                      | 진단 포인트                                  | 즉시 조치                                                      | 재검증                                                                                    |
| ---------------------------------------------------------------------------------- | -------------------------------------------- | -------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| `vault is sealed (status=503)`                                                     | OpenBao health code가 503                    | OpenBao unseal 수행 후 health 재확인                           | CA 검증을 사용하는 HTTPS health 요청                                                        |
| bootstrap `[2/11]` 단계가 `curl: (22) ... error: 403`으로 중단 | `Vault token:`에 `k8s-bootstrap` token이 아닌 token이나 회수된 token을 입력 | hy-home.docker RUN-0096 5.6–5.7로 token을 다시 발급하고 그 token 자신으로 읽기를 확인 | bootstrap 재실행(기존 cluster는 재사용) |
| bootstrap `[2/11]` 단계가 `jq` 오류로 중단                                          | `platform/argocd`의 `valkey_password` 누락 또는 토큰 권한 부족 | OpenBao 운영자가 경로·키·정책을 확인한다                      | bootstrap 재실행                                                                          |
| `WRONGPASS invalid username-password pair`                                         | ArgoCD secret과 OpenBao 값 불일치            | ExternalSecret 재조정 대기, 지속되면 [RUN-0002](./0002-argocd-eso-vault-recovery-runbook.md) | `kubectl -n argocd get externalsecret argocd-external-valkey` + ArgoCD 로그              |
| Application이 `dial tcp 10.43.0.1:443: connect: connection refused`로 `Failed` | `docker network inspect k3d-hyhome`의 subnet이 NetworkPolicy API CIDR(`10.250.0.0/24`)과 다름 | 고정값이 병합된 `main`에서 RUN-0011 클러스터 재구축을 1번부터 10번까지 실행 | Application Sync·Health와 network subnet 재확인 |
| Traefik 경유 요청이 모두 502 | Traefik pod의 `initContainers`에 `istio-proxy`가 없음(istiod보다 먼저 시작) | `kubectl -n traefik rollout restart deployment/traefik`(4단계 sidecar 보정) | `INIT`에 `istio-validation,istio-proxy`, 요청이 200 |
| `Node k3d-hyhome-agent-N failed to get ready ... context deadline exceeded` | host 부하로 노드 등록이 대기 시한 초과; k3d는 rollback함 | 폴더를 직접 비우지 않는다. RUN-0011 클러스터 재구축 1번의 세 목록과 데이터베이스 확인을 마친 뒤 2번부터 진행(4단계) | `kubectl get nodes` 4개 Ready |
| Docker daemon 재시작 뒤(host 재부팅에서도 가능) API가 거부되고 `docker inspect k3d-hyhome-server-0`의 `State.Error`가 `Address already in use` | `docker network inspect k3d-hyhome`에서 `k3d-hyhome-serverlb`가 `server-0`의 고정 주소(`k3d.node.staticIP` label)를 가짐 | operator-approved: `docker stop k3d-hyhome-serverlb`, `docker start k3d-hyhome-server-0`, `docker exec k3d-hyhome-server-0 kubectl get nodes`가 응답하면 `docker start k3d-hyhome-serverlb`. host의 API 포트 `6550`은 serverlb가 열므로 그 전에는 host `kubectl`이 실패한다. 데이터는 지우지 않는다. 2026-12-28의 주소 충돌에서 도출한 순서이며 이 절차 그대로 실행해 확인한 적은 없다 | `kubectl get nodes` 4개 Ready, 모든 pod Ready, HTTPS 엔드포인트 응답. Application 상태는 멈추기 전 값일 수 있으므로 `reconciledAt`이 갱신됐는지 확인 |
| `app path does not exist` (`root-platform`)                                        | `spec.source.path`와 원격 브랜치 구조 불일치 | `gitops/apps/root` 경로 확인 후 앱 재동기화                    | 절차 6의 `spec.source.path`·`spec.source.targetRevision` 정확한 값 비교 재실행              |

##### Unverified Conditions

- **Evidence to Capture**: 명령 출력, 이벤트 로그, 실패/복구 타임스탬프
- **Observed 2026-12-30 15:15:14~15:30:15 KST, REQ-0004 외부 인터페이스 시나리오(목표 99% 이상): 미충족.** 환경은 `k3d-hyhome`을 운용하는 호스트(192.168.0.13)이고 선언은 `main` `81d69508`이다. 도구는 `curl`(CA 검증 켬)과 bash TCP 연결이며, 15초 간격으로 61회, 요청당 제한 5초로 조회했다. OpenBao `/v1/sys/health` 61/61(200), Grafana `/api/health` 57/61(93.4%), Prometheus `/-/healthy` 60/61(98.4%, 게이트웨이 로그인으로 넘기는 302), Valkey 26379와 Tempo 3200의 TCP 연결 61/61, Alloy 4322의 TCP 연결 59/61(96.7%)이다. 합계는 359/366(98.1%)이고 Alloy를 빼면 300/305(98.4%)다. 이 구간에 15:16 호스트 I/O 정체와 15:18:46~15:19:28의 계획된 Alloy 재생성이 들어 있고, 각 실패의 원인을 따로 확인하지는 않았다. 빠진 것은 클러스터 pod에서의 조회와 Prometheus 본체의 응답이다(인증 없이 게이트웨이까지만 확인했다). 측정 때 Argo CD가 동기화한 revision은 기록하지 않았다. 다음 측정은 `inc-0002`의 호스트 정체가 해소된 뒤 한다.

##### Lifecycle Traceability

현재 플랫폼 구조의 설명은 위 가이드가 담고, 통제 의미는 [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md)이 소유한다.

| Promoted owner | Trigger or control | Evidence or recovery owner |
| --- | --- | --- |
| N/A — this runbook is the durable owner of the bootstrap procedure; no promoting upstream document | A new or rebuilt local cluster needs the current ArgoCD, ESO/OpenBao, TLS, and external-service contracts established and checked. | Platform operator captures bootstrap, ArgoCD/ESO, endpoint, and connectivity evidence and owns bounded ArgoCD rollback or configuration recovery. |

#### Escalation

##### Next Owner

이 저장소의 운영 비상 연락·승인 담당자는 [Stage 05 Owners](../README.md#owners)를 따른다. 담당자 지정은 이 절차의 개별 실행 승인이 아니다.

루트 Application을 재조정할 수 없거나 복구 범위에 승인되지 않은 변경이 필요하면
[플랫폼 운영 정책의 예외 경로](../02.policies/0001-k8s-gitops-operations-policy.md#exceptions)로 넘긴다.

##### Recovery or Forward Repair

`root-platform`은 `main`을 자동 동기화하며 prune과 self-heal을 사용한다.
운영자는 문제가 생긴 변경과 복구할 Git 리비전을 확인한다. 승인된 복구 PR로
해당 변경을 되돌린 뒤 자동 reconciliation을 관측한다. root와 영향을 받은
Application의 리비전·Sync·Health 및 해당 Expected Results를 다시 확인한다.

##### Recovery Procedures

- [ ] OpenBao 값을 명령 인자나 환경 변수로 브리지하지 않는다. OpenBao의
      경로/정책과 ESO readiness를 복구한 뒤 ExternalSecret 재조정을 기다리고,
      필요하면 위의 대화형 CA 검증 부트스트랩을 다시 실행한다.

- [ ] ArgoCD hard refresh로 캐시/상태 재평가 (`app get --hard-refresh`는 읽기 전용 점검이 아니라 Application 상태를 바꾸는 operator-triggered refresh다)

  ```bash
  argocd app get root-platform --hard-refresh
  # operator-triggered reconciliation only
  argocd app sync root-platform
  ```

- [ ] 외부 endpoint 복구는 아래 절차를, ESO auth 복구는
      [RUN-0002](./0002-argocd-eso-vault-recovery-runbook.md)를 따른다.

###### Address Coupling with hy-home.docker

k3d network 범위 `10.250.0.0/24`는 hy-home.docker의 network 구획
`10.250.0.0/16` 안에 있으며, 외부 Docker workspace가 그 범위를 k3d용으로
예약한다([POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md)의
`GITOPS-R019`가 통제를 소유한다). MetalLB pool
(`infrastructure/ipaddresspool.yaml`, 현재 `10.250.0.240`–`10.250.0.250`)이나
Traefik LoadBalancer 주소(현재 `10.250.0.240`)를 바꾸는 변경은 같은 delivery
안에서 외부 workspace의 `k3d-hyhome` 예약 기록 갱신을 요청한다. subnet 자체를
바꾸면 NetworkPolicy API CIDR, 검증기와 외부 예약을 함께 바꾸고
cluster를 재구축한다.

###### External Endpoint Recovery

이 절이 `gitops/platform/external-services`의 Service/EndpointSlice 복구
절차의 단일 owner다. 이 경로는 ArgoCD Application
`platform-external-services`가 관리하므로 기본 복구는 Git 수정, 리뷰,
reconciliation이다.

1. `kubectl -n platform get svc,endpointslice`의 주소와 port를
   `gitops/platform/external-services/*.yaml`과 대조한다. 주소는 host
   `192.168.0.13`이어야 한다.
2. Git desired state가 틀렸으면 그 파일을 고쳐 PR로 반영한 뒤
   reconciliation한다.

   ```bash
   # operator-triggered reconciliation only
   argocd app sync platform-external-services
   ```

3. ArgoCD가 기동하지 않아 reconciliation할 수 없을 때만 bootstrap과 같은
   입력을 직접 적용한다.

   ```bash
   # human-approved break-glass only
   kubectl apply -k gitops/platform/external-services
   ```

4. 적용 뒤 이 런북의 step 8, 9로 재검증하고, 직접 적용했다면 Git과 live
   상태가 같은지 ArgoCD diff로 확인한다.
5. `platform-external-services`는 EndpointSlice도 관리하므로 Git 변경은
   reconciliation으로 반영되고 Git에서 지운 slice는 prune된다. ArgoCD chart
   기본 `resource.exclusions`는 `discovery.k8s.io/EndpointSlice`를 제외하므로
   `infrastructure/argocd/values-local.yaml`이 그 제외를 없앤다. live
   `argocd-cm`에 반영된 것은 2026-12-22에 확인했다. slice 변경이 반영되지
   않으면 먼저 읽기 전용으로 제외 목록을 확인한다. `CiliumEndpointSlice` 한
   줄만 세어 `1`이어야 한다.

   ```bash
   kubectl -n argocd get configmap argocd-cm -o jsonpath='{.data.resource\.exclusions}' | rg -c EndpointSlice
   ```

   결과가 `1`이면 values는 정상이므로 다시 적용하지 않는다. Application의
   sync 상태·오류·diff와 Argo CD가 추적하지 않는 slice가 있는지 확인하고, step
   2의 reconciliation 뒤에도 다르면
   [POL-0001](../02.policies/0001-k8s-gitops-operations-policy.md)의 예외 경로로
   승인을 받는다. slice의 `ready` 상태는 diff에서 제외되므로
   `infrastructure/verify/verify-external-services.sh`로 따로 확인한다.

   ```bash
   argocd app get platform-external-services
   argocd app diff platform-external-services
   kubectl -n platform get endpointslice -o yaml | rg 'name:|tracking-id|port:'
   ```

   결과가 `1`이 아닐 때만 운영자가 values를 다시 적용하고 위 확인을 반복한다.

   ```bash
   # bootstrap-only (operator-approved Argo CD values upgrade)
   helm upgrade --install argocd argo/argo-cd --version 10.20.13 -n argocd -f infrastructure/argocd/values-local.yaml
   ```

###### Control-Plane Isolation and MetalLB L2-Only In-Place Update

재구축 없이 기존 클러스터에 `k3d-hyhome-server-0` control-plane taint,
`PriorityClass` 선적용, Argo CD `180s` reconciliation·리소스 상한·`platform-critical`,
MetalLB L2 전용(`frrk8s.enabled=false`)·`platform-critical`을 반영할 때는
승인된 운영 창구에서 아래 순서로 실행한다. 반영 후
`CHECK_CONTROL_PLANE_ISOLATION=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh`로
검증한다.

host I/O 대기가 낮고(`/proc/pressure/io`의 `some avg300` 20 미만) 모든 파드가 Ready일
때 시작한다. 단계마다 결과를 확인하고 다음 블록을 실행한다. 이미 taint와
`PriorityClass`가 적용된 클러스터에서 버전이나 프로브만 바꿀 때는 1단계를 건너뛴다.

1단계: 격리와 `PriorityClass`.

```bash
# operator-approved: isolate regular workloads from k3d-hyhome-server-0
kubectl taint nodes k3d-hyhome-server-0 node-role.kubernetes.io/control-plane=true:NoSchedule

# operator-approved: ensure cluster PriorityClasses exist before Helm upgrades
kubectl apply -f gitops/platform/namespaces/priority-classes.yaml
```

2단계: MetalLB.

```bash
# operator-approved: switch MetalLB to L2-only (disable unused frr-k8s), bound resources, set platform-critical, and tolerate host stalls in liveness
helm upgrade --install metallb metallb/metallb --version 0.16.2 -n metallb-system \
  --set frrk8s.enabled=false --set speaker.frr.enabled=false \
  --set controller.priorityClassName=platform-critical \
  --set speaker.priorityClassName=platform-critical \
  --set controller.resources.requests.cpu=25m --set controller.resources.requests.memory=64Mi \
  --set controller.resources.limits.cpu=200m --set controller.resources.limits.memory=256Mi \
  --set speaker.resources.requests.cpu=25m --set speaker.resources.requests.memory=64Mi \
  --set speaker.resources.limits.cpu=200m --set speaker.resources.limits.memory=128Mi \
  --set controller.livenessProbe.timeoutSeconds=5 --set controller.livenessProbe.failureThreshold=12 \
  --set speaker.livenessProbe.timeoutSeconds=5 --set speaker.livenessProbe.failureThreshold=12 \
  --wait --timeout=300s
kubectl -n metallb-system rollout status ds/metallb-speaker --timeout=300s
kubectl -n metallb-system rollout status deploy/metallb-controller --timeout=300s
```

3단계: Argo CD. 2단계의 업그레이드와 두 `rollout status`가 모두 성공한 뒤에만
실행한다. Argo CD 이미지를 받는 동안 speaker가 함께 교체되면 느린 디스크에서 시간
초과가 나기 쉽다. Argo CD가 교체되는 동안에는 동기화가 멈춘다.

```bash
# operator-approved: apply Argo CD 180s reconciliation, resource bounds, platform-critical, and stall-tolerant liveness
helm upgrade --install argocd argo/argo-cd --version 10.20.13 -n argocd \
  -f infrastructure/argocd/values-local.yaml \
  --wait --timeout=600s
```

`--wait`가 시간 초과로 끝나면 릴리스는 `failed`로 표시되지만 파드 교체는 계속되고
자동으로 되돌아가지 않는다. `kubectl -n <namespace> get pods`로 상태를 확인하고, 정체가
풀린 뒤 같은 명령을 다시 실행한다. `helm`이 도중에 끊겨 릴리스가 `pending-upgrade`에
남으면 재실행이 `another operation ... is in progress`로 거부된다. 이때는 아래 방법으로
마지막 정상 revision으로 되돌린 뒤 다시 올린다.

릴리스를 되돌릴 때 control-plane taint는 그대로 둔다. `helm history`로 되돌릴
revision을 확인하고 문제가 있는 릴리스만 되돌린다. `failed`가 아니라 전에 정상
동작한 revision을 고른다.

```bash
helm history argocd -n argocd
helm history metallb -n metallb-system

# operator-approved: return one release to the revision chosen above
helm rollback argocd <revision> -n argocd --wait --timeout=600s
helm rollback metallb <revision> -n metallb-system --wait --timeout=300s
```

되돌리면 그 revision의 프로브 값도 함께 돌아온다. 되돌린 상태를 유지하려면 Git의
변경도 되돌려야 다음 bootstrap이 새 버전을 다시 설치하지 않는다. taint 자체가
문제일 때만 운영자 승인 하에
`kubectl taint nodes k3d-hyhome-server-0 node-role.kubernetes.io/control-plane:NoSchedule-`로
해제한다.

###### Datastore Decision Gate (`t1`) and Cluster Rebuild Bundle

25시간 `k3s-db` 쓰기량 기준선(`t0 = 2026-12-26T09:03:58+09:00` → `t1 = 2026-12-27T10:03:58+09:00`)
실측 완료(`2026-12-27 12:04 KST` 관측: 최근 28시간 `Slow SQL`/`Transaction commit failed` 0건,
`k3d-hyhome-server-0` `RestartCount=0`, `state.db` `48MB`, 실측 쓰기량 약 `0.85 GiB/일`)에 따라
운영자는 **SQLite + SSD (`/srv/k3d-hyhome/server-db`) 유지**를 최종 확정했다.

| 조건 (`t1` 실측 및 SSD 이전 후 관측) | 권장 선택 | 근거 및 주의사항 |
| --- | --- | --- |
| SSD(`/srv/k3d-hyhome/server-db`) 적용 후 72시간 `k3d-hyhome-server-0` 무재시작 + Kine `Transaction commit failed` 0건(데이터스토어 선택 기준이며, 인시던트 종결 조건은 `inc-2026-0002`가 따로 정한다) | **SQLite + SSD 유지** (`8ab00bb3`, `t1` 확정) | 단일 컨트롤 플레인(256GB SATA SSD, 90GiB 여유)에서 실측 쓰기량 약 `0.85 GiB/일`로 embedded etcd 대비 SSD 쓰기량(TBW)과 RAM(~200MiB) 부담이 현저히 낮음. |
| SSD 이전 후에도 SQLite 단일 writer 잠금 충돌(`Transaction commit failed`) 재발 + `t1` 일일 SSD 쓰기 여유 충분 | **`--cluster-init` (embedded etcd) 전환** | 별도 ADR 승인 후 `k3d-cluster.yaml`에 `--cluster-init`을 추가해 병합하고, `RUN-0011` 클러스터 재구축을 1번부터 10번까지 따른다. |

1. **`t1` 관측 수집(읽기 전용)**: `k3d-hyhome-server-0` 가동 시간·재시작 횟수,
   Kine `Transaction commit failed` 재발 여부 및 `/proc/1/io` 쓰기량을 수집한다.

   ```bash
   docker ps --filter name=k3d-hyhome-server-0 --format '{{.Names}} {{.Status}}'
   docker inspect k3d-hyhome-server-0 --format 'RestartCount={{.RestartCount}} StartedAt={{.State.StartedAt}}'
   docker logs --since 25h k3d-hyhome-server-0 2>&1 | rg -c 'Transaction commit failed|Slow SQL' || true
   ```

2. **클러스터 재구축 시 번들링 절차(운영자 승인 필요)**:
   - `infrastructure/k3d/k3d-cluster.yaml`에 차기 재구축 번들이 선언되어 있다:
     - `/srv/k3d-hyhome/server-db:/var/lib/rancher/k3s/server/db` (`server:0` SSD 바인드 마운트, `8ab00bb3`).
     - `--disable=local-storage` (`server:*`): 클러스터 내 PVC/PV 0개(`GITOPS-R003`)이므로 미사용 `local-path-provisioner`를 제거.
     - `--kubelet-arg=image-gc-high-threshold=70` / `--kubelet-arg=image-gc-low-threshold=60` (`all`): HDD Docker 볼륨의 컨테이너 이미지 누적 완화.
   - 호스트 SSD 바인드 마운트 경로(`/srv/k3d-hyhome/server-db`, `8ab00bb3`) 존재와 소유권을 확인한다.

   ```bash
   # operator-approved host SSD directory creation before cluster rebuild
   sudo install -d -m 0700 /srv/k3d-hyhome/server-db
   df -Th /srv/k3d-hyhome/server-db
   ```

   - [RUN-0011 클러스터 재구축](./0011-openbao-cluster-integration-runbook.md#cluster-rebuild)을 1번부터 10번까지 순서대로 따른다. 새 CA 등록(5번)은 bootstrap(8번)보다 먼저 한다. bootstrap 뒤에 이 절차를 처음부터 다시 시작하면 새 클러스터가 지워진다. 끝나면 `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh`가 6/6 PASS인지 확인한다.
3. **재구축 없이 현 클러스터를 유지할 경우**:
   - 위 `Control-Plane Isolation and MetalLB L2-Only In-Place Update`의 `argocd`·`metallb` operator-approved `helm upgrade` 2건을 적용해 라이브 `argocd`/`metallb` 10개 파드에도 `platform-critical` `PriorityClass`를 유지하고, `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_PLATFORM_GUARDRAILS=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh`로 100% 라이브 반영을 검증한다.
