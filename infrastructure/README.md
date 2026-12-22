---
title: "infrastructure"
version: "1.0.3"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-22"
---
# infrastructure

## 문서 개요

### 목적과 독자

이 README는 infrastructure의 사용·연결·검사 위치를 찾는 운영자와 기여자를 안내한다. 현재 역할은 [Service](#service)와 [Usage](#usage)에 기록한다.

### 책임과 적용 범위

platform은 infrastructure의 진입 경로를 유지한다. 이 경로의 파일과 경계는 [Purpose](#purpose), 사용 조건은 [Usage](#usage), 검사는 [Checks](#checks)가 설명한다.

## 내용 계약

### 입력과 전제

입력과 전제는 아래 역할별 본문의 해당 절에 기록한다.

### 본문과 규칙


> Linux server + k3d + 외부 서비스 연동 기반 로컬 플랫폼 인프라 자산을 관리한다.

#### Service

##### Purpose

이 디렉터리는 로컬 Kubernetes 플랫폼 부트스트랩에 필요한 인프라 설정을 담는다. Linux server/native Docker Engine/k3d 클러스터, 외부 서비스 연동 계약, ArgoCD 설치 값 파일, 라이브 검증 스크립트를 포함한다. 정적 계약 검사는 `scripts/`가, 회귀 테스트는 `tests/`가 소유한다.

이 경로는 로컬 k3d 플랫폼을 만들기 위한 실행 자산을 보관하지만, 정상 운영 변경은 `gitops/` 선언과 ArgoCD reconciliation을 통해 처리한다.

MetalLB bootstrap manifest는 별도 `metallb/` 디렉터리가 아니라 이 디렉터리 루트의 `ipaddresspool.yaml`, `l2advertisement.yaml` 두 파일로 관리한다.

```text
infrastructure/
├── argocd/                  # ArgoCD Helm values
├── k3d/                     # k3d 클러스터 설정
├── verify/                  # 라이브 클러스터 검증 스크립트와 그 유지 계약
├── vault/                   # Vault 정책 샘플
├── bootstrap-local.sh       # 로컬 플랫폼 bootstrap 진입점
├── coredns-custom.yaml      # OpenBao·Prometheus·Grafana 이름을 host 주소로 푸는 CoreDNS zone
├── ipaddresspool.yaml       # MetalLB 로컬 LoadBalancer 주소 풀
├── l2advertisement.yaml     # MetalLB L2 advertisement
└── README.md                # This file
```

- Stage 03 Spec 안내 (`docs/03.specs/README.md`)

###### Audience

이 README의 주요 독자:

- Operators
- Platform Engineers
- Documentation Writers

###### Infrastructure Coverage Matrix

이 표는 `infrastructure/`의 현재 bootstrap/runtime-support entrypoint와
운영 책임을 연결한다. `repository-quality` 게이트는 이 표가 실제
`argocd/`, `k3d/`, `verify/`, `vault/`, `AGENTS.md`, `CLAUDE.md`, `bootstrap-local.sh`,
`coredns-custom.yaml`, `ipaddresspool.yaml`, `l2advertisement.yaml` 표면과 동기화되어 있는지
검증한다.

| Area | Purpose and owner | Lifecycle and config | Dependencies, routes, secrets | Validation and operations |
| --- | --- | --- | --- | --- |
| `argocd/` | Local ArgoCD Helm values owned by platform maintainers. | Bootstrap-time values for ingress, TLS, and external Valkey integration. | Depends on k3d, ingress, mkcert CA, external Valkey, and Vault-backed secret flow. | Validate with `bash scripts/validate-infrastructure-contracts.sh`; live state requires ArgoCD and ingress/TLS checks. |
| `k3d/` | Local cluster configuration owned by platform maintainers. | Defines local k3d cluster shape, the k8s router bind `192.168.0.14:80/443` to NodePorts `30080/30443`, and the API bind `192.168.0.13:6550` that OpenBao Kubernetes auth calls (PROD-ADR-0016). | Depends on the Linux server host, native Docker Engine, k3d, and local network conventions (PROD-ADR-0013). | Validate by static review and live `infrastructure/verify/verify-cluster.sh` when a cluster is available. |
| `verify/` | Live cluster validation scripts owned by platform/ops maintainers. | Covers cluster, GitOps, external service, ingress/TLS, network policy, and secret verification. | Requires a bootstrapped k3d/ArgoCD environment and reachable external services. | Run `run-all.sh` only for intentional live validation; the repository-static contract check is `scripts/validate-infrastructure-contracts.sh`. |
| `vault/` | Vault policy samples owned by platform/security maintainers. | Stores least-privilege HCL policy material for ESO read access; the Rego manifest rules in `policy/` are a different owner and evaluator. | Depends on external Vault runtime and approved secret paths; never stores secret values. | Validate policy expectations through static contracts; live policy state requires external Vault verification. |
| `AGENTS.md` | Folder-level agent instructions, owned by platform maintainers. | Not a bootstrap or runtime asset. | Refers to `.agents/`, `.claude/` and `.codex/` role projections; holds no secrets. | Checked by the document registry and link validators. |
| `CLAUDE.md` | One-line `@AGENTS.md` import so Claude loads the folder agent instructions, owned by platform maintainers. | Not a bootstrap or runtime asset. | Imports the sibling `AGENTS.md` only; holds no secrets. | Checked by the repository quality pairing check. |
| `bootstrap-local.sh` | Local bootstrap entrypoint owned by platform maintainers. | Creates initial namespace, secret, MetalLB, and root GitOps application before ArgoCD owns desired state. | Depends on interactive `/dev/tty`, HTTPS Vault, a readable `VAULT_CA_FILE`, kubectl context, k3d, Helm, and local certificates. | Validate with `bash -n infrastructure/bootstrap-local.sh` and `"$HOME/.venvs/hyhome-validation/bin/python" scripts/validate-vault-eso-contracts.py --root .`; execution is human-approved bootstrap work, not normal agent mutation. |
| `coredns-custom.yaml` | CoreDNS zone owned by platform maintainers. | Bootstrap applies it to `kube-system` and restarts CoreDNS; it resolves `openbao`, `prometheus` and `grafana.hy.home.arpa` to the host address `192.168.0.13` (PROD-ADR-0016). Bootstrap also creates the gateway CA ConfigMaps `openbao-ca`, `hy-home-root-ca` and `kiali-cabundle`. | Depends on the external Traefik routes for OpenBao, the Prometheus API (Basic Auth) and Grafana, and on the k3s `coredns-custom` import. | Validate with `bash scripts/validate-infrastructure-contracts.sh`; live resolution requires a running cluster. |
| `ipaddresspool.yaml` and `l2advertisement.yaml` | MetalLB bootstrap manifests owned by platform maintainers. | Bootstrap-time LoadBalancer address pool and L2 advertisement. | Depends on local network range and MetalLB controller. | Validate manifests statically; live behavior requires cluster networking checks. |

##### Interfaces

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| Vault connection contract | 외부 Vault operator (Vault runtime) | ESO (TLS through the external Traefik) | [Bootstrap Boundary Matrix](#bootstrap-boundary-matrix) | Repo-static checks do not read secret values, write Vault policy, refresh Vault auth, or repair live Vault state. |
| PostgreSQL and Valkey connection contract | 외부 service workspace (PostgreSQL/Valkey runtime) | ArgoCD (management Valkey Service/EndpointSlice and ExternalSecret target) | [Bootstrap Boundary Matrix](#bootstrap-boundary-matrix) | Repo-static checks do not start external services, change Docker bind addresses, rotate credentials, or prove authenticated DB/K8s reachability. |

###### Bootstrap Boundary Matrix

이 표는 bootstrap-only 예외와 정상 GitOps 운영 경계를 분리한다. 정적 검증은
이 경계가 문서화되어 있는지 확인하지만, k3d 생성, ArgoCD 설치, root app
적용, Vault auth refresh, 외부 DB/Valkey runtime 관리를 자동 수행하지 않는다.

| Boundary | Repository responsibility | Operator / external responsibility | Allowed command surface | Verification / evidence | Failure boundary |
| --- | --- | --- | --- | --- | --- |
| `k3d cluster creation` | Owns `k3d/k3d-cluster.yaml`, bootstrap prechecks, and documented `k3d-hyhome` context contract. | Operator owns the Linux server shell, native Docker Engine context, port availability, and the human-approved bootstrap run. | `./bootstrap-local.sh` may call `k3d cluster create` during bootstrap-only execution. | Static README guardrails plus `k3d cluster list`, `kubectl config current-context`, and live `infrastructure/verify/verify-cluster.sh`. | Repo-static checks do not create, delete, or repair clusters; wrong Docker/kubectl context remains operator-owned. |
| `ArgoCD installation` | Owns `argocd/values-local.yaml`, bootstrap script install flow, and ArgoCD ingress/TLS configuration contract. | Operator owns Helm/kubectl execution, certificate inputs, and approved bootstrap timing. | `./bootstrap-local.sh` may run `helm upgrade --install` for ArgoCD before GitOps ownership is established. | `bash scripts/validate-infrastructure-contracts.sh`; live `infrastructure/verify/verify-gitops.sh` after bootstrap. | Agents do not directly install or upgrade ArgoCD outside approved bootstrap/break-glass evidence. |
| `root app application` | Owns `gitops/clusters/local/root-application.yaml`, `gitops/apps/root`, and App-of-Apps source path/branch contracts. | Operator owns the first root app apply and any approved recovery action before ArgoCD reconciliation is healthy. | `./bootstrap-local.sh` may run `kubectl apply` for the root GitOps Application as a bootstrap-only exception. | `bash scripts/validate-gitops-structure.sh`; live `infrastructure/verify/verify-gitops.sh` after bootstrap. | Steady-state app changes stay in Git PRs and ArgoCD reconciliation; direct apply is not normal operation. |
| `Vault connection contract` | Owns `coredns-custom.yaml`, `gitops/platform/eso/vault-secret-store.yaml`, the `openbao-ca` ConfigMap bootstrap, Vault policy sample, and no-secret static checks. | External Vault operator owns Vault runtime, unseal, token handling, auth mount configuration, the `vault` audience binding, policy application, and secret rotation. | Bootstrap requires HTTPS plus a readable CA, prompts silently on `/dev/tty`, and has no noninteractive or insecure fallback; secret values are not printed or committed, and ESO reaches OpenBao over TLS through the external Traefik (PROD-ADR-0016). | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/validate-vault-eso-contracts.py --root .`; `bash scripts/validate-infrastructure-contracts.sh`; `bash scripts/check-secret-handling.sh .`; live `infrastructure/verify/verify-secrets.sh`. | Repo-static checks do not read secret values, write Vault policy, refresh Vault auth, or repair live Vault state. |
| `PostgreSQL and Valkey connection contract` | Owns the required management Valkey K8s Service/EndpointSlice and ArgoCD ExternalSecret target; management/development PostgreSQL remain external host-loopback services without K8s route. | External service workspace owns PostgreSQL/Valkey runtime, container/network state, credentials, TLS/CA material if enabled, and rotation evidence. | Bootstrap requires management Valkey TCP reachability, may warn on selected host-loopback PostgreSQL TCP, and creates the initial ArgoCD Valkey Secret from approved Vault source. | `bash scripts/validate-infrastructure-contracts.sh`; live `infrastructure/verify/verify-external-services.sh` and `infrastructure/verify/verify-secrets.sh`. | Repo-static checks do not start external services, change Docker bind addresses, rotate credentials, or prove authenticated DB/K8s reachability. |

###### Security Boundary

secret과 credential을 저장소에 커밋하지 않는 경계는 아래 Usage > Prerequisites의 Scope 문단에 함께 적혀 있다.

#### Usage

##### Prerequisites

저장소 파일은 bootstrap 입력과 정적 인터페이스 계약을 소유한다. Linux 서버
호스트, Docker, kubeconfig, live 클러스터, 외부 서비스, credential, 인증서,
승인된 bootstrap 시점은 운영자가 소유한다. secret 값과 비공개 runtime 상태는
이 트리나 검증 증거에 복사하지 않는다.

###### Scope

<a id="in-scope"></a>
**In Scope**

- k3d 클러스터 설정과 bootstrap 스크립트
- ArgoCD Helm values와 초기 GitOps 연결 자산
- MetalLB 주소 풀과 CoreDNS zone manifest
- bootstrap 뒤 상태를 확인하는 라이브 검증 스크립트(`verify/`)

<a id="out-of-scope"></a>
**Out of Scope**

- 외부 Vault/PostgreSQL/Valkey 런타임 자체 생성
- AWS/Azure 실제 cloud 리소스 프로비저닝
- 애플리케이션 워크로드 매니페스트
- 정상 운영 변경을 위한 live cluster mutation

###### Host Runtime Prerequisite Matrix

이 표는 Linux server + native Docker Engine + k3d live validation을 시작하기 전
확인해야 하는 runtime 전제를 모은다. 정적 검증은 이 표의 SSoT와 failure
boundary를 확인하지만, kubeconfig repair나 live cluster mutation을 자동으로
수행하지 않는다.

| Prerequisite | Repository SSoT | Owner / responsibility | Validation / evidence | Failure boundary |
| --- | --- | --- | --- | --- |
| `Host shell and Docker context` | Linux server (Ubuntu 24.04 LTS) shell with the native Docker Engine; the Docker context is checked on the host. | Operator owns the host Docker daemon/context and external runtime startup. | Run `docker context show` and confirm Docker commands work on the host before bootstrap. | A wrong or remote Docker context blocks bootstrap; this repository records the blocker and does not switch contexts automatically. |
| `kubectl and k3d context` | Local cluster name and kubectl context are `k3d-hyhome`; cluster shape lives in `k3d/k3d-cluster.yaml`. | Operator owns cluster creation/reuse through `bootstrap-local.sh` and k3d. | Run `k3d cluster list` and `kubectl config current-context`; live proof uses `infrastructure/verify/verify-cluster.sh`. | Missing cluster or wrong context blocks live validation; static gates remain valid. |
| `kubeconfig and TLS trust` | Default kubeconfig is `~/.kube/config` unless `KUBECONFIG` is intentionally set for a temporary check. | Operator owns kubeconfig CA trust and context repair. | `kubectl version --request-timeout=5s` must reach the API server; `x509: certificate signed by unknown authority` is a TLS trust blocker. | TLS trust repair is an operator action, not an automatic doc/static-gate side effect. |
| `Port and network contracts` | Current local contracts are Traefik LoadBalancer `10.250.0.240:443`, required management Valkey `192.168.0.13:26379`, and OpenBao through external Traefik `192.168.0.13:443`. Management/development PostgreSQL publish only to host loopback `127.0.0.1:25432/25433`; development Valkey has only its Docker-network `6379`. No current K8s PostgreSQL or development Valkey endpoint is declared. Current PROD-AD-0003 (Current Local GitOps Platform) is reached through the architecture stage router (`docs/02.architecture/`). | External service workspace owns service containers and addresses; this repository owns the declared K8s interface. | Static proof comes from `scripts/validate-infrastructure-contracts.sh`; live proof uses selected, authorized runtime checks after bootstrap. | Port conflicts or stale addresses block runtime checks and require external-service or bootstrap follow-up; host-loopback TCP does not prove K8s DB reachability. |
| `Host networking constraints` | k8s hosts are `<name>.hy-k8s.home.arpa` served by the k8s router: the k3d serverlb bound to `192.168.0.14:80/443` (PROD-ADR-0014). External service hosts stay on `hy.home.arpa` behind the external Traefik. | Operator owns assigning `192.168.0.14` to the host, `hy-k8s.home.arpa` name resolution, the host firewall, and binding the external Traefik to its own address. | `validate-infrastructure-contracts.sh` checks the serverlb bind, NodePorts, and apex redirects statically; `CHECK_K8S_ROUTER=true` in `verify-ingress-tls.sh` is the explicit runtime check. | Host address, DNS, firewall, or external gateway state is outside repo-static ownership. |

##### Selected Start

###### Working Procedure

1. bootstrap 전 Runbook (`docs/05.operations/03.runbooks/README.md`)의 외부 의존성 점검을 확인한다.
2. `bootstrap-local.sh` 변경 시 bootstrap-only 예외 범위와 GitOps 소유권 전환 지점을 함께 점검한다.
3. Helm values, k3d config, static test 변경은 관련 Spec/Operations/Runbook 링크를 함께 갱신한다.
4. 변경 후 `bash scripts/validate-infrastructure-contracts.sh`와 shell syntax check를 실행한다.
5. `infrastructure/verify/*.sh`를 추가, 삭제, 리네임, 통합할 때는 [verify/](./verify/)의
   Infrastructure Test Inventory와 `run-all.sh` 호출 목록을 함께 갱신한다.

###### Link Basis

이 README의 링크 기준 위치는 `infrastructure/`다.

- 같은 폴더의 파일과 하위 경로는 현재 README 위치 기준 상대 링크로 연결한다.
- 상위 저장소 문서나 다른 stage 문서는 필요한 만큼 `../`로 올라가서 연결한다.
- 다른 README의 상대 링크를 그대로 복사하지 말고, 이 파일 위치 기준으로 다시 계산한다.

###### Reference Links

- PRD (`docs/01.requirements/README.md`)
- Spec (`docs/03.specs/README.md`)
- Runbook (`docs/05.operations/03.runbooks/README.md`)
- [GitOps README](../gitops/README.md)
- [Bootstrap version pins](./bootstrap-local.sh)

#### Checks

##### Readiness

저장소 범위의 증거는 `bash scripts/validate-infrastructure-contracts.sh`로
얻는다. `bash infrastructure/verify/run-all.sh`는 의도적으로 bootstrap한
환경에서만 실행하며 이때 아래 inventory에 기록된 전제 조건과 live·정적 결과
경계를 따른다.

###### Validation Note

`infrastructure/verify/`는 라이브 검증 스크립트만 소유한다.

- **라이브 검증 (k3d 클러스터 필요)**: `verify-cluster.sh`, `verify-gitops.sh`, `verify-external-services.sh`, `verify-ingress-tls.sh`, `verify-network-policies.sh`, `verify-secrets.sh`, `run-all.sh` — 실행 전 k3d 클러스터가 부트스트랩되어 있어야 한다.

기본 `run-all.sh`는 Traefik LoadBalancer fallback 경로를 검증한다.
k8s router(`192.168.0.14:443`)와 apex redirect 증명은 `CHECK_K8S_ROUTER=true`를
명시한 별도 live check이며, host에 `192.168.0.14`가 할당되지 않았거나 외부
Traefik이 모든 주소의 443을 점유하면 runtime blocker로 기록한다.

`run-all.sh`가 첫 단계에서 `kubectl cannot reach cluster`로 실패하면
클러스터가 없거나 kubeconfig/context/TLS trust가 맞지 않는 상태다. 특히
`x509: certificate signed by unknown authority`는 kubeconfig CA trust repair가
필요한 runtime blocker이며, 문서/정적 검증 pass에서 자동으로 고치지 않는다.

기본 kubeconfig가 TLS trust 문제로 막히는지, 클러스터 자체가 실패하는지
분리해야 할 때는 k3d가 출력한 임시 kubeconfig를 `/tmp`에 두고
`KUBECONFIG=/tmp/<file> bash infrastructure/verify/run-all.sh`로 read-only live
검증을 실행한다. 이 방식은 `~/.kube/config`를 수정하지 않으며, 통과하더라도
기본 kubeconfig repair가 완료됐다는 뜻은 아니다.

승인된 기본 kubeconfig repair에서는 먼저 `~/.kube/config`를 백업한 뒤
`k3d kubeconfig merge hyhome --kubeconfig-merge-default --kubeconfig-switch-context`를
실행한다. repair 후 `kubectl version --request-timeout=5s`와
`bash infrastructure/verify/run-all.sh`가 기본 kubeconfig로 통과해야 하며,
rollback은 백업 파일을 `~/.kube/config`로 되돌리는 방식이다.

###### Throwaway Test Clusters

운영 `hyhome` 클러스터와 별개로, 이 workspace가 소유한 일회성 k3d 클러스터에
선택한 GitOps 앱만 올려 시험할 수 있다(`scripts/test_cluster.py`).

- `doctor`는 호스트, 도구 판본, Docker socket의 root 동등 여부, 기본
  kubeconfig의 current-context 이름만 보고한다.
- `plan APP...`은 선택한 root Application의 manifest에서 필요한 namespace
  제공 앱을 더해 closure를 만든다. 빈 선택, `all`·와일드카드, App-of-Apps
  root, 원격 chart 또는 CRD가 필요한 앱, 4개를 넘는 closure는 거부한다.
- `up APP... --authority REF`는 이 run을 허가한 운영자 승인을 `REF`로
  이름 붙여야 실행되고, 없거나 빈 값이면 어떤 도구도 호출하기 전에 거부한다.
  `REF`는 run 상태 파일에 기록될 뿐 승인의 진위를 증명하지 않는다
  (`infrastructure/AGENTS.md` 규칙 1). `up`은 `hyk8s-test-<run>` 클러스터를
  server 1개, load balancer 없이,
  API를 `127.0.0.1`에만 열어 만들고 node에 run 라벨을 붙인다. kubeconfig는
  Git이 무시하는 `.workspace-test/<run>/`에만 두며 모든 도구가 그 파일만
  쓴다. 실패나 중단 시 자기 클러스터를 지운다.
- `down RUN`과 `sweep`은 이름, Docker 라벨, run 상태 파일이 모두 맞는
  클러스터만 지운다. `sweep`은 만든 프로세스가 사라진 run을 지우고 소유하지
  않은 클러스터는 보고만 한다.
- `probe RUN`은 열린 namespace와 거부 정책 namespace에서 대상 TCP 연결을
  시험한다. 닫힌 포트 대조가 unreachable이어야 결과가 유효하다.

이 호스트의 이전 이미지 k3s `v1.35.0-k3s1`(k3d 5.9)에서 거부 정책 namespace의 운영망
egress는 실제로 막혔다. 다만 제품 정책은 여러 namespace에서 `192.168.0.13`으로의
egress를 허용하고 NetworkPolicy는 허용만 더하므로, 그 namespace에서 pod를
돌리는 시험은 운영망에 닿을 수 있다. 클러스터 전체 차단은 호스트 방화벽이나
전용 VM이 필요하다.

###### Infrastructure Test Inventory

라이브 검증 스크립트의 유지 계약은 [verify/](./verify/)의 Infrastructure
Test Inventory가 소유한다.

##### Failure Handling

###### Bootstrap Note

- 실행 전 HTTPS Vault 주소와 읽기 가능한 `VAULT_CA_FILE`을 준비한다.
- `./bootstrap-local.sh`는 토큰을 환경 변수나 명령 인자로 받지 않고
  `/dev/tty`에서 표시 없이 직접 입력받으며, 비대화형 또는 insecure
  fallback을 제공하지 않는다.
- `./bootstrap-local.sh`는 Vault KV(`secret/platform/argocd`)의 `valkey_password`를 유일한 소스로 사용한다.
- 외부 Vault 운영자는 `eso-read-platform` role에
  `bound_audiences=vault`를 설정해야 한다.
- `vault-backend`는 `https://openbao.hy.home.arpa`에 TLS로 접근하고 `openbao-ca` ConfigMap의 mkcert root CA로 검증한다(PROD-ADR-0016).
- 외부 서비스(Vault/PostgreSQL/Valkey)는 별도 워크스페이스(repo)에서 관리한다.
- `./bootstrap-local.sh`의 `kubectl apply`는 ArgoCD 소유권이 생기기 전 초기 namespace, secret, MetalLB, root GitOps application 생성을 위한 bootstrap-only 예외다. 정상 운영 변경은 GitOps PR과 ArgoCD reconciliation으로 처리한다.

###### Runbook Links

- Platform bootstrap runbook (`docs/05.operations/03.runbooks/README.md`)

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
