---
title: "K8s GitOps Platform Operations Policy"
version: "2.3.1"
type: "operation/policy"
status: "active"
owner: "platform"
updated: "2026-12-31"
artifact_id: "POL-0001"
---

# K8s GitOps Platform Operations Policy

## 내용 계약

### 본문과 규칙

#### Purpose and Scope

##### Objective

이 문서는 Linux server 기반 로컬 k3d GitOps 플랫폼의 운영 통제를 정의한다.
여기서 multi-node 또는 HA는 production 고가용성 보장이 아니라
`infrastructure/k3d/k3d-cluster.yaml`의 `servers: 1`, `agents: 3` 로컬
검증 baseline을 뜻한다.

##### Applies To

- k3d cluster와 ArgoCD pull 기반 GitOps 운영
- ESO와 외부 OpenBao의 시크릿 경계
- 외부 PostgreSQL·Valkey·OpenBao 서비스 인터페이스와 management/development 경계
- Traefik, k8s 전용 router, AppProject, NetworkPolicy 통제
- repository 정적 검증과 승인된 runtime 검증의 증적 경계

- **Systems**: `infrastructure/`, `gitops/`, `.github/workflows/`
- **Roles**: Platform Owner, Security Reviewer, GitOps/Docs automation agents
- **Environment**: Linux server local cluster와 GitHub Actions

###### Exclusions

이 정책은 위 Applies To에 적은 범위 밖으로 제외한다고 따로 표시한 항목을 두지 않는다.

<a id="decision-reasons"></a>

###### 선택 이유와 버린 대안

이 표는 현재 선택의 배경 설명이며 새 규칙을 만들지 않는다. 통제는 아래 규칙 표가 소유한다. ingress controller를 고른 이유는 [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md#decisions-in-force)에 있다.

| 현재 선택 | 고른 이유 | 버린 대안과 이유 |
| --- | --- | --- |
| component 버전은 실행 소스가 소유 (`GITOPS-R023`) | 문서에 적은 버전은 업그레이드마다 낡지만, 소유 소스를 가리키면 계속 맞다. 대신 정확한 버전은 그 소스를 열어 확인해야 한다. | 문서에 새 버전을 적음: 다음 업그레이드에서 다시 낡는다. 옛 버전을 이력으로 둠: 현행 문서가 실제 pin과 어긋나고 지원이 끝난 버전을 가리킬 수 있다. |
| k3d network 대역 고정 (`GITOPS-R019`) | 고정하지 않으면 Docker가 재구축 때 다른 대역을 줄 수 있다. 실제로 대역이 NetworkPolicy의 API CIDR과 어긋나 ArgoCD가 API 접근을 잃었다. | Docker 자동 할당: 다른 network가 대역을 먼저 쓰면 주소가 바뀐다. |
| 단일 Linux 서버의 native Docker Engine (`GITOPS-R020`) | 실제 host가 Linux 서버 한 대이며, 사전 조건과 장애 경계를 실제 host에 맞춘다. | WSL2와 Windows portproxy를 전제한 이전 기준: 그런 경계가 실제 host에 없어 운영 절차를 잘못 이끈다. |
| 상태 저장소를 cluster 밖에 둠 (`GITOPS-R002`, `GITOPS-R003`) | cluster를 다시 만들어도 데이터 수명이 영향받지 않고, 이 저장소에 stateful operator와 백업이 필요 없다. 대신 외부 workspace의 장애에 종속되며, 운영자가 bootstrap과 live 검증 전에 `mng-valkey` 실행을 확인한다. | cluster 안으로 이전: 지속 스토리지, operator, 백업이 필요하고 재생성 때 데이터를 잃을 수 있으며, host가 한 대라 다중화해도 가용성 이득이 없다. |
| 외부 데이터 인터페이스는 management Valkey 하나 (`GITOPS-R002`, `GITOPS-R003`) | 현재 소비자가 있는 것은 ArgoCD가 쓰는 `mng-valkey`뿐이다. | HA PostgreSQL 경로 유지: 필요한 앱이 없고 선언한 포트가 실제 게시 포트와 맞지 않았다. 관리·개발 PostgreSQL로 전환: localhost에만 게시되어 닿지 않고, 노출을 넓히려면 보안 설계가 먼저 필요하다. 관리용은 운영 데이터와 앱 데이터가 한 instance에 섞인다. |
| SourceIntegrity와 commit SHA pin을 쓰지 않음 (`GITOPS-R021`) | 운영자가 한 명이고 force-push 흐름이 없으며 Git revert로 복구한다. `main`의 force-push는 GitHub 보호 규칙으로 막도록 정했고 2026-12-25 조회에서 적용을 확인했다. 그 규칙이 풀린 채 이력이 바뀌면 ArgoCD는 바뀐 이력을 그대로 reconcile한다. merge한 변경은 바로 reconcile된다. Git·chart·image 신원을 검증하지 않는 공백은 알고 받아들인 위험이다. GitHub 계정이나 token이 탈취되면 신뢰하지 않는 commit도 reconcile될 수 있다. 규칙에 적힌 조건 외에, SourceIntegrity가 chart나 image 서명 또는 경고 전용 mode를 지원하거나, 의도하지 않은 reconcile로 장애가 나거나, ArgoCD의 동기화 revision만으로 배포된 내용을 알 수 없게 되면 다시 본다. | SourceIntegrity strict: 원인인 가변 참조를 없애지 못하고 chart와 image는 다루지 않으며, 서명 관리가 필요하며, 실패하면 reconcile이 멈춘다. 경고 전용 mode는 결정 당시 확인되지 않았다. 기존 `signatureKeys`: 폐기 예정이고 ArgoCD 4.0에서 제거될 예정이라, 서명 검증을 도입한다면 SourceIntegrity를 쓴다. commit SHA pin: 가변 참조는 없애지만 자동 reconcile이 수동 승격으로 바뀌고, pin은 자기 commit을 가리킬 수 없어 항상 뒤처진다. promotion branch: 이 lab에 승격 관문이 필요 없고 branch 자체도 가변이다. pin 자동 갱신: 저장소에 commit을 되쓰는 장치가 필요하고, 배포된 revision은 ArgoCD에서 이미 확인할 수 있다. root Application만 pin: 하위 Application이 각자 `targetRevision`을 해석하므로 달라지는 것이 없다. |
| namespace별 Pod Security 수준 (`GITOPS-R022`) | 안전하다고 확인된 namespace는 `restricted`를 강제한다. Helm namespace가 기준에 맞는다는 것은 고정한 chart 버전에서만 확인된 사실이며, chart 업그레이드가 위반을 만들면 그 namespace의 수준을 다시 본다. `argocd`는 chart 회귀가 ArgoCD 자신을 막지 않도록 `enforce` 없이 `audit`·`warn`으로 관찰한다. `istio-system`은 `istio-cni-node` 때문에 `privileged`로 예외다. | 확인 없이 전체 `enforce`: 가정이 틀리면 정상 pod까지 거부된다. `warn`·`audit`만 사용: 이미 안전한 곳의 보호를 포기한다. `enforce` version 미고정: Kubernetes 업그레이드만으로 거부가 시작될 수 있다. `audit`·`warn` version 고정: 앞으로 강화될 기준을 미리 볼 수 없다. |
| ArgoCD를 Helm으로 설치하고 App-of-Apps와 ApplicationSet으로 선언 (`GITOPS-R024`) | 설치, 업그레이드, rollback 방식이 하나로 정해지고 AppProject 경계로 권한이 나뉜다. 대신 Helm values schema 변화를 계속 따라가야 한다. multi-cluster 관리와 ArgoCD plugin 확장은 범위 밖이다. | 공식 `install.yaml`에 kustomize patch: 외부 backend와 설정이 늘수록 patch가 복잡해진다. operator로 ArgoCD 설치: 로컬 범위에는 배울 것과 운영할 것이 과하다. |
| OpenBao를 쓰되 Kubernetes의 `vault-*` 이름은 유지 (`GITOPS-R004`~`GITOPS-R006`) | 외부 workspace가 Vault를 은퇴시켜 실제 backend에 맞췄다. 이름을 두면 변경이 endpoint에만 그친다. 대신 이름이 제품명과 다르고, OpenBao의 Vault API 호환이 깨지면 ESO provider 선택을 다시 본다. | 식별자까지 `openbao-*`로 변경: ClusterSecretStore, 모든 ExternalSecret, NetworkPolicy, 검증기를 한꺼번에 바꿔야 해 시크릿 동기화가 끊길 수 있다. Vault 유지: 존재하지 않는 backend를 가리킨다. |
| 외부 서비스는 host 주소와 게시 포트, gateway 이름으로 접근 (`GITOPS-R002`, `GITOPS-R005`) | 두 workspace가 docker network를 공유하지 않아 container를 다시 만들어도 계약이 깨지지 않고, OpenBao의 TLS를 검증한다. Prometheus와 Grafana는 외부 workspace가 host 포트로 게시하지 않기로 해 gateway 이름으로만 접근한다. 기계 client는 Prometheus의 `/api/v1/` 경로만 Basic Auth로 쓸 수 있고, 다른 경로는 로그인으로 넘어가므로 302 응답을 정상의 증거로 보지 않는다. 대신 외부 workspace의 포트 게시에 의존하고, bootstrap이 CoreDNS zone과 root CA ConfigMap을 관리해야 한다. | cluster를 자급자족하게 구성: 저장소와 시크릿 backend를 새로 소유해야 한다. 외부 container를 `k3d-hyhome`에 다시 연결: 외부 workspace 소유자의 결정과 충돌한다. |
| k8s 전용 router `192.168.0.14` (`GITOPS-R008`, `GITOPS-R018`) | k8s route를 이 저장소의 Ingress만으로 바꾸고, 외부 Traefik과 host 포트가 충돌하지 않으며, 이름만 봐도 응답하는 router를 안다. 대신 host에 주소가 하나 더 필요하고 LAN client가 새 이름을 해석해야 한다. 이 주소는 cluster를 만들 때 고정되어, 바꾸려면 cluster를 다시 만든다. | 외부 Traefik이 k8s route를 전달: route마다 두 저장소를 함께 바꿔야 해 운영자가 제외했다. 같은 주소의 다른 포트: 모든 URL에 포트가 붙고 OAuth redirect 설정이 복잡해진다. 이름을 MetalLB 주소로 해석: Docker bridge 주소라 LAN에서 닿지 않는다. |

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| GITOPS-R001 | Always | Required: External-service Service와 EndpointSlice desired state는 `gitops/platform/external-services/*.yaml`을 single source of truth로 삼는다. | PLAT-002 | none |
| GITOPS-R002 | Always | Required: K8s가 소비하는 외부 서비스 인터페이스는 검토한 `192.168.0.13` 경로를 따른다. OpenBao는 외부 Traefik `443`, 필수 ArgoCD Valkey는 management `mng-valkey`의 `valkey-external:6379` → host `26379`다. 이전 `postgres-ha`/`pg-router` write/read `15432/15433`은 폐기했다. Valkey cluster는 K8s 소비자가 없어 인터페이스 대상에서 계속 제외한다. EndpointSlice의 존재만으로 실제 runtime 접근을 판정하지 않는다. | PLAT-002 | none |
| GITOPS-R003 | Always | Required: 외부 Docker workspace의 `mng-pg`는 기본 `127.0.0.1:25432`, `dev-pg`는 기본 `127.0.0.1:25433`으로 host에 게시한다. `dev-valkey`는 Docker `dev_data_net` 내부 `6379`만 expose하고 host publish가 없다. 이 세 인터페이스와 외부 workspace의 LAB PostgreSQL·Valkey는 K8s Service/EndpointSlice 대상이 아니며, 폐기한 HA 경로를 대신하지 않는다. PostgreSQL localhost publish를 LAN 또는 K8s가 직접 접근할 수 있다고 간주하거나 임의로 재지정하지 않는다. 현재 Adminer는 기본 DB 서버를 지정하지 않으며, UI의 정상 응답은 DB 접속 증거가 아니다. K8s에서 PostgreSQL을 사용하려면 어느 instance든 목적, 연결 경로, NetworkPolicy, 인증·Secret, TLS, 운영자 증적을 갖춘 별도 설계와 승인이 필요하다. K8s는 DB 서비스를 기동하지 않으며 K8s의 LLM Wiki 배포는 NOT_SELECTED이고 Wiki 읽기 계약은 [REQ-0004-IF-0002](../../01.requirements/0004-current-local-gitops-platform.md)가 소유한다. | PLAT-002 | none |
| GITOPS-R004 | Always | Required: OpenBao는 시크릿의 단일 소스이며 문서, manifest, Git 저장소(이력 포함)에 평문 토큰, 비밀번호, API key를 저장하지 않는다. Kubernetes 식별자 `ClusterSecretStore` `vault-backend`와 ESO `vault` provider 이름은 유지한다. 이 `vault`는 제품이 아니라 API 계약을 뜻한다. KV 경로 `secret/platform/*`와 앱 경로([ONBOARD-R024](./0005-app-gitops-onboarding-policy.md))도 유지하고, OpenBao policy는 namespace와 경로별 최소 권한으로 둔다. | PLAT-003 | none |
| GITOPS-R005 | Always | Required: 호스트와 cluster 내부 ESO 모두 `https://openbao.hy.home.arpa`를 쓴다. cluster 안의 이름 해석은 CoreDNS custom zone이, 인증서 검증은 `external-secrets/openbao-ca` ConfigMap이 맡는다. | PLAT-003 | none |
| GITOPS-R006 | Always | Required: OpenBao Kubernetes auth는 현재 API endpoint, CA와 ESO token audience 경계를 소유 Runbook의 검증 대상으로 유지한다. OpenBao는 reviewer JWT 없이 ESO 자신의 token으로 TokenReview를 호출하므로, token은 `vault`와 API server audience를 모두 가져야 한다. k3d API는 `192.168.0.13:6550`에만 bind하고 이 주소가 인증서 SAN에 들어가므로, 바꾸려면 cluster를 다시 만들고 OpenBao의 `kubernetes_host`도 함께 바꾼다. | PLAT-003 | none |
| GITOPS-R007 | Always | Required: ArgoCD host는 `argo.hy-k8s.home.arpa`, TLS secret은 `argocd-local-tls`다. | PLAT-004 | none |
| GITOPS-R008 | Always | Required: k8s 플랫폼 UI와 앱은 `<name>.hy-k8s.home.arpa`로만 노출하고, k8s 전용 router(k3d serverlb, `192.168.0.14:80/443` → Traefik NodePort `30080/30443`)를 거친다. `hy-k8s.home.arpa/<name>`은 `gitops/platform/ingress-routes/`의 301 redirect가 소유한다. 외부 서비스 workspace의 Traefik은 k8s route를 싣지 않는다. | PLAT-004 | none |
| GITOPS-R009 | Always | Required: AppProject source/destination과 RBAC는 최소 allow-list, NetworkPolicy는 필요한 DNS·HTTPS·external-service egress만 허용한다. | PLAT-005 | none |
| GITOPS-R010 | Always | Required: CD는 ArgoCD pull/reconciliation이 소유한다. GitHub Actions와 로컬 gate는 정적 검증 증적이며 배포 완료 증적을 대신하지 않는다. 외부 서비스 인터페이스를 지우는 변경은 `main` 병합 전에 자동 prune의 영향을 확인하고, 병합 뒤에는 옛 리소스 제거와 남은 필수 인터페이스의 상태를 확인한다. | PLAT-006 | none |
| GITOPS-R011 | 검토된 변경일 때 | Allowed: 검토된 Git desired state 변경과 ArgoCD reconciliation | PLAT-006 | none |
| GITOPS-R012 | Always | Allowed: read-only 진단과 소유 Runbook에 따른 복구 | RUN-0002 | none |
| GITOPS-R013 | 명시적 human approval과 증적이 있을 때 | Allowed: 명시적 human approval과 증적을 갖춘 bootstrap/break-glass 작업 | Semantic review | none |
| GITOPS-R014 | Always | Disallowed: 평문 시크릿 커밋, 승인 없는 권한 확장, wildcard AppProject 허용 | PLAT-003, PLAT-005 | none |
| GITOPS-R015 | Always | Disallowed: 로컬 파일 또는 정적 PASS만으로 runtime 배포·복구 완료 선언 | PLAT-006 | none |
| GITOPS-R016 | Always | Disallowed: k3d agent 동시 재시작 또는 production HA로의 과장된 증적 표현 | PLAT-001 | none |
| GITOPS-R017 | Always | Disallowed: Git desired state 없이 EndpointSlice를 상시 수동 관리 | PLAT-002 | none |
| GITOPS-R018 | Always | Disallowed: 외부 서비스 workspace의 Traefik에 k8s route 추가 | PLAT-004 | none |
| GITOPS-R019 | Always | Required: k3d network `k3d-hyhome`은 `infrastructure/k3d/k3d-cluster.yaml`에서 `10.250.0.0/24`로 고정하고, node 주소는 동적이므로 manifest에 개별 node IP를 쓰지 않는다. MetalLB pool은 `infrastructure/ipaddresspool.yaml`의 `10.250.0.240`–`10.250.0.250`이고 Traefik LoadBalancer 주소는 서버 내부 검증용 `10.250.0.240`이며, 브라우저 진입은 router `192.168.0.14`다. 이 대역은 외부 Docker host의 workspace가 k3d용으로 예약한 범위 안에 있으므로, pool이나 Traefik 주소를 바꾸는 변경은 같은 delivery에서 외부 workspace의 예약 기록 갱신을 요청하고, subnet을 바꾸는 변경은 NetworkPolicy API CIDR, 검증기, 외부 예약을 함께 바꾼 뒤 cluster를 재구축한다. 옛 `172.18` 주소는 현재 값이 아니다. | PLAT-001, PLAT-004 | none |
| GITOPS-R020 | Always | Required: 플랫폼 baseline은 단일 Linux 서버의 native Docker Engine이다. host DNS, 방화벽, 외부 Traefik gateway, router 주소 할당은 운영자가 소유하며 저장소 정적 검증은 이를 관측하지 않으므로 실제 host 설정은 별도 관측 증적으로 기록한다. 자원 요청은 단일 host 예산 안에서 정하고 production 용량 보장으로 표현하지 않는다. | PLAT-001 | none |
| GITOPS-R021 | Always | Required: 이 저장소를 가리키는 Application과 ApplicationSet은 `targetRevision: main`을 자동 reconcile하며, 이는 단일 운영자 lab의 의도된 배포 모델이다. 외부 chart는 정확한 버전으로 pin한다. Argo CD SourceIntegrity(GPG 서명), commit SHA pin, promotion branch는 채택하지 않으며 AppProject에 `sourceIntegrity`를 설정하지 않는다. 다중 운영자·다중 환경 전환, 서명 또는 `main` 이력 재작성을 포함하는 전달 방식이 생기면 이 선택을 다시 검토한다. | PLAT-005, Semantic review | none |
| GITOPS-R022 | Always | Required: namespace의 Pod Security Admission 수준은 `gitops/platform/namespaces/namespace-*.yaml`의 `pod-security.kubernetes.io` label이 정본이며, namespace마다 자기 근거가 지지하는 가장 강한 mode를 쓴다. `enforce` label은 현재 Kubernetes minor에 `enforce-version`을 고정하고 `audit`/`warn`은 고정하지 않는다. 주입 namespace(`apps`, `traefik`)의 workload는 pod 수준 `seccompProfile: RuntimeDefault`를 설정한다. Istio가 주입하는 container에는 이 값이 없기 때문이다. Istio CNI를 끄면 `istio-init`이 `NET_ADMIN`·`NET_RAW`를 요구해 `restricted`가 pod를 거부한다. `argocd` namespace는 `Prune=false`로 채택하며 `enforce`를 걸지 않는다. 이 namespace가 prune되면 모든 Application과 ArgoCD 자신이 함께 삭제된다. label 선언만으로 CNI 효과나 주입 pod 기동을 증명하지 않는다. | PLAT-005 | none |
| GITOPS-R023 | Always | Required: component의 정확한 chart/application 버전은 각 Application manifest의 `targetRevision`이, bootstrap chart 버전은 `infrastructure/bootstrap-local.sh`가, k3s 버전은 `infrastructure/k3d/k3d-cluster.yaml`이 소유한다. 문서는 현재 버전을 상수로 복제하지 않고, 특정 시점의 관측 버전은 날짜와 관측 범위를 붙인 증적으로만 기록한다. | PLAT-006 | none |
| GITOPS-R024 | Always | Required: ArgoCD는 operator-approved bootstrap에서 Helm으로 설치·업그레이드하고, root App-of-Apps(`gitops/clusters/local/root-application.yaml`)가 `gitops/apps/root`의 Application을, ApplicationSet이 앱 workload Application을 선언한다. AppProject는 platform/apps 최소권한 allow-list를 유지하고 새 bootstrap 구현을 만들지 않는다. | PLAT-005, PLAT-006 | none |

| Rule ID | Level | Status |
| --- | --- | --- |
| GITOPS-R001 to GITOPS-R024 | required | active |

###### Control Register

| Control | Accountable role | Enforcement surface | Evidence |
| --- | --- | --- | --- |
| PLAT-001 topology | Platform Owner | `infrastructure/k3d/k3d-cluster.yaml` | `servers: 1`, `agents: 3`; inotify preflight `>= 512` |
| PLAT-002 external desired state | Platform Owner | `gitops/platform/external-services/*.yaml` | reviewed Service/EndpointSlice definitions |
| PLAT-003 secret boundary | Security Reviewer | OpenBao, ESO, secret scanners | no plaintext secret; approved OpenBao/ESO health evidence |
| PLAT-004 ingress and TLS | Platform Owner | Traefik (`nginx` IngressClass), k8s router, ArgoCD ingress | host, TLS secret, router bind and redirect agreement |
| PLAT-005 least privilege | Security Reviewer | AppProject, RBAC, NetworkPolicy | wildcard absence and destination/egress review |
| PLAT-006 validation | Change author | local validators and GitHub Actions | static PASS plus separately approved runtime evidence when required |

###### Required

- `GITOPS-R001`
- `GITOPS-R002`
- `GITOPS-R003`
- `GITOPS-R004`
- `GITOPS-R005`
- `GITOPS-R006`
- `GITOPS-R007`
- `GITOPS-R008`
- `GITOPS-R009`
- `GITOPS-R010`
- `GITOPS-R019`
- `GITOPS-R020`
- `GITOPS-R021`
- `GITOPS-R022`
- `GITOPS-R023`
- `GITOPS-R024`

###### Allowed

- `GITOPS-R011`
- `GITOPS-R012`
- `GITOPS-R013`

###### Disallowed

- `GITOPS-R014`
- `GITOPS-R015`
- `GITOPS-R016`
- `GITOPS-R017`
- `GITOPS-R018`

##### Exceptions

이 절은 Stage 05 전체의 live 변경 예외 기준이다. 다른 Policy는 자신의
component 고유 예외만 추가하고 이 기준을 반복하지 않는다.

`kubectl apply/patch/delete`, EndpointSlice patch, AppProject live 반영,
forced ArgoCD reconciliation, 외부 OpenBao 변경, 외부 Docker runtime,
host 주소와 이름 해석 변경은 즉시 복구가 필요하고 Platform Owner가 범위·기간·위험·rollback을 승인한
bootstrap 또는 break-glass 상황에서만 허용한다. 실행 후 실제 상태를 Git
desired state와 맞추고 승인·검증 증적을 남긴다. 예외는 만료 시 기본 통제로
복귀한다. 승인 결정 자체는
[Approval and Safety Policy](../../00.workspace/04.quality/0002-approval-and-safety.md)가
소유하며, Runbook은 이 예외 안에서 실행할 절차만 제공한다.

###### Approval and Review

예외의 승인과 검토 주체는 위 Exceptions의 승인 문장과 Ownership의 Responsibilities 표에 적혀 있다.

#### Enforcement

##### Mechanisms

| Control Area | Required Evidence | Runbook Owner |
| --- | --- | --- |
| Bootstrap and GitOps root | source path, revision, AppProject가 current Git 계약과 일치 | [RUN-0001](../03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |
| External endpoints | Service/EndpointSlice 이름, IP, 포트가 reviewed desired state와 일치 | [RUN-0001](../03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |
| OpenBao and ESO recovery | auth, network, ExternalSecret 상태와 plaintext 부재 | [RUN-0002](../03.runbooks/0002-argocd-eso-vault-recovery-runbook.md) |
| Static controls | affected validators와 hosted CI 결과; runtime claim과 분리 | [WS-QUA-0004](../../00.workspace/04.quality/0004-ci-cd-qa-reference-guide.md) |

월 1회 또는 topology, external endpoint, OpenBao auth, ingress/TLS, AppProject,
NetworkPolicy, CI workflow 계약이 바뀔 때 즉시 검토한다. 고정된 job 수나
문서 수가 아니라 현재 source와 semantic contract를 검토한다.
제품 품질의 표본·계산식·판정 목표는
[REQ-0004의 GitOps 재현성](../../01.requirements/0004-current-local-gitops-platform.md#quality-scenario-gitops-reproducibility),
[외부 인터페이스](../../01.requirements/0004-current-local-gitops-platform.md#quality-scenario-external-interface),
[단일 호스트 복구](../../01.requirements/0004-current-local-gitops-platform.md#quality-scenario-single-host-recovery)
시나리오가 소유한다. 이 정책의 manifest 값과 static PASS는 해당 목표의
설정 근거이며, reconciled 상태나 복구 시간을 측정한 결과가 아니다.

- [Platform Bootstrap Runbook](../03.runbooks/0001-argocd-platform-bootstrap-runbook.md)
- [ESO Recovery Runbook (RUN-0002)](../03.runbooks/0002-argocd-eso-vault-recovery-runbook.md)

##### Limits

이 정책의 매니페스트 값과 정적 PASS 결과는 REQ-0004 목표에 대한 구성 근거일 뿐, 측정된 reconcile 상태나 복구 시간이 아니다. 정적 통제 결과는 런타임 주장과 분리하며, 제품 품질의 표본·공식·목표는 이 정책이 아니라 REQ-0004 시나리오가 소유한다.

#### Ownership

##### Owner

현재 구조 설명과 소유 지도는 [로컬 GitOps 플랫폼 가이드](../01.guides/0005-local-gitops-platform.md)이고, 제품 요구는 [REQ-0004](../../01.requirements/0004-current-local-gitops-platform.md)가 소유한다.

###### Responsibilities

| Role | Responsibility | Escalation owner |
| --- | --- | --- |
| Platform Owner | GitOps desired state, external endpoint, runtime baseline을 승인한다. | Workspace Owner |
| Security Reviewer | OpenBao, RBAC, NetworkPolicy, 예외의 최소권한을 검토한다. | Workspace Owner |
| Change author | 정적 검증과 필요한 승인·runtime 증적을 handoff한다. | Platform Owner |

##### Review Triggers

변경 검토 시점은 위 Enforcement의 월 1회 및 계약 변경 시 검토 문단을 따른다.

##### Lifecycle Traceability

현재 플랫폼 구조의 설명은 위 가이드가 담고, 통제 의미는 이 정책이 소유한다.

| Promoted owner | Control owner | Enforcement surface |
| --- | --- | --- |
| N/A — 이 정책이 현재 통제의 지속 owner이며 승격 대상 상위 문서가 없다 | Platform Owner; Security Reviewer for secrets and exceptions | k3d topology, GitOps desired state, OpenBao/ESO, ingress, AppProject, NetworkPolicy, static and approved runtime evidence |
