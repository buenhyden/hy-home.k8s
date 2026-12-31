---
title: "선택형 제품 검증 환경 가이드"
version: "1.1.1"
type: "workspace/environment-spec"
status: "active"
owner: "platform"
updated: "2026-12-31"
artifact_id: "WS-ENV-0003"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-12"
---

# 선택형 제품 검증 환경 가이드

## 문서 개요

### 목적과 독자

개발자는 현재 변경이 소비하는 Application과 최소 의존 집합을 선택한다.
환경 운영자는 호스트 자원, 격리, 권한과 정리 대상을 확인한다. 두 역할
모두 실제 run ID와 현재 Git revision을 기록한다.

이 문서는 `how-to` 가이드다. 독자는 지원되는 작은 구성의 선택·렌더·API
검사와, 허용된 경우에만 실제 기동·준비도·정리를 각각 수행한다. 실패와
미관측은 원래 상태 그대로 결과 Task에 남긴다.

**Boundaries**

현재 `test_cluster.py`는 선택한 로컬 Kustomize Application의 dependency
closure, loopback API와 전용 kubeconfig, run 소유 cleanup을 제공한다.
[공용 admission](../../../scripts/environment_admission.py)은 같은 계정과
호스트의 직접 실행과 [dispatcher](../../../scripts/work_parallel.py), 독립
clone과 linked worktree를 하나의 상태에서 합산해 활성 구성 합집합과
CPU·메모리·논리 디스크를 원자적으로 예약한다. Git checkout은 편집을
분리할 뿐 OS sandbox가 아니다. 직접 `up`(host 경로)은
[환경 adapter](../../../scripts/test_cluster_environment.py)로 소유 내부
Docker network를 isolated gateway mode와 IPv6 꺼짐으로 만든다. 호스트는
그 bridge에 주소를 두지 않고, node는 그 network 하나에만 붙으며,
`kubectl`은 node 안에서 자기 API로 실행된다. node CPU·메모리와 namespace
quota를 적용하고, 만료 timer를 자원 생성 전에 무장하며, 소유 자원의
부재를 확인한 뒤에만 예약을 푼다. 디스크는 15초마다 node 사용량을 재는
watchdog이 예산 초과 또는 측정 실패 세 번에 node를 멈추는 polling 상한이며
kernel quota가 아니다. 제품 NetworkPolicy는 생산 LAN의 외부 서비스로 가는
egress를 허용하므로, 이 isolated network 경계가 정책 아래에서 host와
LAN을 막는다. 원격 chart·CRD 의존 구성과 App-of-Apps root는 현재
`catalog`에서 거절된다. 구현과 합성 회귀는 제품 기능 성공이 아니다.
호스트 외부 방화벽, 전역 Docker 설정, 운영 credential, 생산 endpoint 요청,
모든 Application 동시 실행은 절차의 입력이 아니다.

**Agent Environment**

에이전트 자신의 작업 환경은 이 가이드가 정하는 제품 검증 환경이 아니다.
그것은 네이티브 세션의 권한, 읽기·쓰기, 검토와 취소 경계이며
[에이전트 실행 정책](../../../.agents/governance/agent-execution.md)과
[승인 및 안전 정책](../04.quality/0002-approval-and-safety.md)이 소유한다. 문서만
바꾸는 변경은 클러스터 기동을 요구하지 않는다. 어떤 작업도 전체 플랫폼을
한 번에 시작하지 않으며, 선택 집합의 합집합으로 전체를 기동하는 것도
포함한다.

## 내용 계약

### 본문과 규칙

#### 지원 OS 및 툴체인 매트릭스

현재 판본과 입력을 다음과 같이 확인한다. `doctor`의 출력은 호스트
사전 점검이며 제품 pod의 실제 readiness가 아니다.

```bash
git rev-parse HEAD
docker --version
k3d version
kubectl version --client
python3 scripts/test_cluster.py doctor
python3 scripts/test_cluster.py catalog
```

도구를 실행할 Python과 현재 동기화된 checkout을 기록한다. Python 검증
의존성은 [WS-ENV-0001](./0001-local-validation-environment.md)의 hash lock과
별도 checkout 밖 venv를 따른다. 선택 환경의 전용 kubeconfig와 loopback API를
사용하고 현재 사용자의 기본 context를 변경하지 않는다. Docker 이미지와
chart의 cache, pull 필요 여부를 분리해 기록한다. 제품 pod 기동 전에
CPU·메모리·디스크·시간의 실제 시행 가능한 한도와 생산 LAN 격리 경계를
확인한다.

#### AI Agent 샌드박스 및 권한 경계

현재 요청이 허용한 대상과 시간, 소유 자원을 먼저 확인한다. 실제 Docker
container 또는 k3d cluster 생성, 네트워크 probe, 이미지 pull은 각
대상·executor·rollback과 현재 권한을 결과 Task에 남긴 후 수행한다. 전역
방화벽이나 Docker daemon 변경을 이 가이드에서 암묵적으로 허가하지 않는다.
제품 서비스에는 운영 kubeconfig, Docker socket, secret 또는 host mount를
전달하지 않는다. 새 계정·결제·root 권한 또는 다른 제품 환경을 암묵적으로
추가하지 않는다.

#### 러너(Runner) 및 시크릿 경계

번호는 아래 표의 단계와 같다. 클러스터 생성, 이미지 pull과 실제 probe는 대상, 실행자, 되돌리기와 현재 권한을 Task에 남긴 뒤에만 한다.

<!-- DIAGRAM:START id="selective-cluster-run-flow" type="process"
mermaid:
flowchart LR
  SELECT["1 대상 선택<br/>catalog 대조"]
  PLAN["2 의존 확인<br/>plan"]
  ADMIT{"3 자원 예약<br/>한도 안인가"}
  ISOLATE{"4 LAN 격리와<br/>디스크 상한 확인"}
  PROBE{"5 실제 probe<br/>두 경로 통과"}
  BLOCK["기동하지 않음<br/>사유 기록"]
  RUN["6 workload 시작<br/>readiness 확인"]
  DOWN["7 소유 확인<br/>정리 · lease 해제"]
  SELECT ==> PLAN
  PLAN ==> ADMIT
  PLAN ==>|"전체 선택"| BLOCK
  ADMIT ==>|"예"| ISOLATE
  ADMIT ==>|"아니오"| BLOCK
  ISOLATE ==>|"예"| PROBE
  ISOLATE ==>|"아니오"| BLOCK
  PROBE ==>|"예"| RUN
  PROBE ==>|"아니오"| DOWN
  RUN ==> DOWN
-->

![선택형 클러스터는 대상 선택, 의존 확인, 자원 예약, 생산 LAN 격리와 디스크 상한 확인을 차례로 통과해야 기동하고, 금지 경로와 허용 경로의 실제 probe가 모두 통과해야 workload를 시작한다. probe가 통과하지 못하거나 실행이 끝나면 소유를 확인하고 정리한다](../02.architecture/03.diagrams/selective-cluster-run-flow.svg)

<!-- DIAGRAM:END -->

| Step | Action | Expected Result | On Failure |
| --- | --- | --- | --- |
| 1 | 현재 Git revision, `catalog`와 아래 Application 표를 대조하고 정확한 선택 이름을 적는다. | root와 미지원 경로가 섞이지 않은 최소 후보가 나온다. | source나 namespace가 다르면 표를 현재 root YAML에 맞춰 갱신한다. chart 버전은 표가 아니라 root YAML에서 읽는다. |
| 2 | `plan`으로 선택과 의존 closure를 확인한다. 전체, wildcard, App-of-Apps root 및 분할 선택으로 전체를 우회하는 요청은 거절한다. | 선택된 closure와 거절 사유가 기록된다. | `unsupported`는 이유와 필요한 chart/CRD controller만 별도 준비한다. |
| 3 | 직접 `up`과 dispatcher가 같은 admission을 쓰는지, 활성 run의 closure 합집합·CPU·메모리·디스크·시간 예약을 호스트 실측 예산과 대조한다. | 한도 초과는 spawn 전에 거절되고 모든 실행이 하나의 상태를 소비한다. | 잠금·lease 소유 또는 경계가 애매하면 기동을 보류하고 lease를 보존한다. |
| 4 | 생산 LAN 차단을 확인한다. IPv6, 기본 route, proxy, 소유하지 않은 NIC, mount/socket 노출도 확인한다. | 격리 경계와 host watchdog의 디스크 polling 상한이 확인된다. | 한쪽이라도 없으면 모든 live k3d node 기동을 차단한다. Namespace/NetworkPolicy만 고른 경우도 예외가 아니다. |
| 5 | 선택한 경로만 render하고 API dry-run 결과를 기록한다. 실제 namespace와 policy를 적용한 뒤에는 임시 통제 probe pod 하나로 금지 경로와 허용 경로를 각각 확인한다. | render, API, 실제 두 경로의 결과가 구분된다. | static 성공으로 LAN 격리를 대체하지 않는다. 생산 endpoint에 요청하지 않는다. |
| 6 | 실제 격리와 디스크 한도가 확인된 경우에만 제품 workload를 시작하고 선택한 readiness를 확인한다. run ID·label·namespace와 생성 자원을 기록한다. | 선택한 closure만 기동하고 readiness 근거가 남는다. | 실패·timeout은 실제 `failed`로 기록하고 소유 자원만 정리한다. watchdog이 node를 멈추면 `CLUSTER_DISK_LIMIT`로 실패한다. |
| 7 | `down` 또는 `sweep` 전에 run 소유 token과 container/cluster label을 검증한다. | 해당 run의 자원만 삭제되고 lease는 확인 후 해제된다. | 소유가 불분명하면 lease와 자원을 보존해 운영자 조사로 넘긴다. |

현재 구현의 `catalog`·`plan`·`doctor`는 읽기 중심 사전 점검이다.
`up`·`probe`·`down`은 실제 대상과 권한 확인 후에만 호출한다. 단일 실행의
Application 수 제한은 여러 직접/dispatcher 실행을 합산한 admission의
증거가 아니다. 선택한 chart 또는 CRD가 아직 지원되지 않으면 제품 전체
root 동기화로 우회하지 않는다.

#### 미지원·미관측 경계

`catalog`의 `unsupported`는 설치된 controller가 없거나 remote chart
렌더링을 현재 runner가 지원하지 않는 등 원인별로 다르다. `plan`의 거절은
전체 선택, closure 한도 또는 현재 지원 범위에서 발생할 수 있다. host
disk 공간이 충분해 보여도 실제 per-run hard cap이 없을 수 있다.
2026-11-20의 소유된 작은 Docker 진단에서는 Engine 29.9.2가
`storage-opt size=32M`을 받아들였으나, `alpine:3.24.3` 컨테이너가
40 MiB(41943040 bytes)를 `/quota-test`에 쓰고 exit 0으로 종료했다.
따라서 이 호스트·driver의 검사된 경로는 실제 hard disk cap이 `failed`다.
host 경로는 이 쓰기 상한 대신 node 디스크 watchdog을 쓴다.
NetworkPolicy allow는 합산되므로 추가 deny만으로 기존 production LAN
allow를 상쇄하지 못한다. 예약과 시뮬레이션만으로 hard cap을 증명하지
않는다.

지원 불가 기능은 해당 chart 판본·controller·CRD와 최소 selected scope를
정한 뒤 구현 owner에게 넘긴다. host 네트워크나 디스크 강제 기능이 없으면
제품 workload 기동을 멈추고 현재 실패·미관측을 분리해 기록한다. 기존
`up` 실패 후에는 PID만으로 lease를 지우지 않는다. 시작 전 durable intent,
child gate·tombstone·owner label의 실제 상태를 확인하고 애매하면 lease를
남긴다. 운영 권한이나 비용 범위가 바뀌면 그 대상만 별도로 결정한다.
Docker `size=32M` 실패는 그 경로의 현재 실패로 유지한다.

## 적용과 확인

### 확인 기준

각 단계는 `ready`, `failed`, `unsupported`, `missing`, `unobserved`,
`not-applicable`과 이유를 기록한다. 문서 draft, 정적 render, API dry-run,
실제 선택형 기동, 생산 LAN의 금지·허용 probe, cleanup 및 사용자 인수는
서로 별도 결과다. 통제된 두 경로 probe는 host 경로 run `p07host2`에서
통과했다. 제품 정책을 적용한 `apps`에서 내부 허용과 소유 host 거절을,
정책이 없는 namespace에서 `192.168.0.13`·`192.168.0.14` 거절을 각각
확인했다. 선택 가능한 Application에는 pod가
없으므로 제품 workload readiness는 아직 미관측이다. 관측 원문은
해당 선택형 환경 Task에 남아 있다.

2026-12-30 재관측(`doctor` `ready=true`, `docker 29.10.2`, `k3d v5.9.0`,
`kubectl v1.36.4+k3s1`, `catalog` 5개 지원 앱, `plan platform-external-services
platform-headlamp-config platform-ingress-routes` 4-app closure 확인)에서
운영자 승인 하에 `up`을 실행했다. 첫 시도(`env0003a`)는 k3s 노드 등록 지연으로
`kubectl wait`가 `no matching resources found`를 반환해 `_wait_for_ready_nodes`
재시도를 보완했다. 재시도(`env0003b`)는 호스트의 타 Docker 네트워크(`wtel_ai`,
`172.30.0.0/16`)가 소유 대역(`172.30.0.0/24`)과 겹쳐 소유 네트워크 생성 단계가
거절되었고, 잔류 자원 없이 정리(`status=[]`)됨을 확인했다. 따라서 나머지 3개
지원 앱(`platform-external-services`, `platform-headlamp-config`,
`platform-ingress-routes`)의 live 적용은 `unobserved`로 유지하며, 호스트
`172.30.0.0/24` 대역 충돌 해소 또는 비충돌 대역 결정 후 재실행한다.

현재 root Application의 source 개요는 아래와 같다. 이 표의 `main`은
움직이는 Git revision이며 pin이 아니다. 실제 검증에는 checkout HEAD를
따로 고정한다. chart 버전은 표에 적지 않으며,
`gitops/apps/root`에 있는 각 Application의 `targetRevision`이 소유한다(GITOPS-R023). `R`은 현재 로컬
render 지원, `U`는 `catalog`가 현재 거절, `X`는 전체 root 거절을 뜻한다.
`platform-namespaces`와 `platform-network-policies`는 run `p07host2`에서
실제로 적용됐고(pod 없음), 나머지 행의 API/live/readiness는 아직
미관측이며, 선택한 구성에서만 실제 검사한다. secret은 테스트 대체물을 요구하고 cleanup은
run token·label로 확인한 소유 자원에 한정한다.

| Application | Source and revision | Namespace | Current render and dependency | API/live/readiness | Secret and cleanup |
| --- | --- | --- | --- | --- | --- |
| platform-argocd-config | local `gitops/platform/argocd`, `main` | argocd | U: external-secrets.io CRD | unobserved | substitute; owned only |
| platform-cert-manager | chart `cert-manager` | cert-manager | U: remote chart | unobserved | substitute; owned only |
| platform-cert-manager-config | local `gitops/platform/cert-manager`, `main` | cert-manager | U: cert-manager.io CRD | unobserved | substitute; owned only |
| platform-cluster-config | local `gitops/clusters/local`, `main` | argocd | X: App-of-Apps root | not selected | no startup |
| platform-eso-config | local `gitops/platform/eso`, `main` | external-secrets | U: external-secrets.io CRD | unobserved | substitute; owned only |
| platform-external-secrets-operator | chart `external-secrets` | external-secrets | U: remote chart | unobserved | substitute; owned only |
| platform-external-services | local `gitops/platform/external-services`, `main` | platform | R: namespaces | unobserved | substitute; owned only |
| platform-headlamp | chart `headlamp` | headlamp | U: remote chart | unobserved | substitute; owned only |
| platform-headlamp-config | local `gitops/platform/headlamp`, `main` | headlamp | R: namespaces | unobserved | substitute; owned only |
| platform-ingress-routes | local `gitops/platform/ingress-routes`, `main` | traefik | R: namespaces | unobserved | substitute; owned only |
| platform-istio-base | chart `base` | istio-system | U: remote chart | unobserved | substitute; owned only |
| platform-istio-cni | chart `cni` | istio-system | U: remote chart | unobserved | substitute; owned only |
| platform-istiod | chart `istiod` | istio-system | U: remote chart | unobserved | substitute; owned only |
| platform-kiali | chart `kiali-operator` | istio-system | U: remote chart | unobserved | substitute; owned only |
| platform-kiali-config | local `gitops/platform/kiali`, `main` | istio-system | U: external-secrets.io CRD | unobserved | substitute; owned only |
| platform-monitoring | local `gitops/platform/monitoring`, `main` | monitoring | U: external-secrets.io CRD | unobserved | substitute; owned only |
| platform-namespaces | local `gitops/platform/namespaces`, `main` | argocd | R: no local prerequisite | applied in `p07host2`; no pod | substitute; owned only |
| platform-network-policies | local `gitops/platform/network-policies`, `main` | platform | R: namespaces | applied in `p07host2`; LAN probe passed; no pod | substitute; owned only |
| platform-rollouts | chart `argo-rollouts` | argo-rollouts | U: remote chart | unobserved | substitute; owned only |
| platform-traefik | chart `traefik` | traefik | U: remote chart | unobserved | substitute; owned only |

## 관계와 출처

### 관련 문서

| Promoted owner | Audience outcome | Operating surface |
| --- | --- | --- |
| N/A — no promoted owner | 선택형 검증 환경의 실제 LAN 거절 관측이 host 경로로 닫혔다. | 현재 checkout의 선택형 k3d 검증 |

### 외부 근거

추가 외부 조사는 이 가이드에 사용하지 않았다. 현재 root YAML와 runner의
실제 `catalog` 결과를 적용했다.
