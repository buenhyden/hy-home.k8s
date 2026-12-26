---
title: "platform"
version: "1.0.6"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-26"
---
# platform

## 내용 계약

### 본문과 규칙


> App-of-Apps가 배포하는 공통 플랫폼 리소스의 Kustomize 진입점을 관리한다.

#### Service

##### Purpose

이 경로의 각 하위 디렉터리는 `apps/root`의 `platform-*` Application 하나가
가리키는 공통 플랫폼 구성 단위다. 앱 워크로드는 `../workloads/`가 소유한다.

아래 표가 이 폴더의 직접 하위 디렉터리를 안내한다.

- [gitops](../README.md)
- [workloads](../workloads/README.md)

###### Platform Coverage Matrix

이 표는 공통 플랫폼 디렉터리와 운영 책임을 연결한다. `repository-quality`
게이트는 이 표가 이 폴더의 실제 하위 디렉터리와 순서까지 동기화되어 있는지
검증한다.

| Area                         | Purpose and owner                                                                               | Lifecycle and config                                                                                                   | Dependencies, routes, secrets                                                                                                  | Validation and operations                                                                                                                                                             |
| ---------------------------- | ----------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `argocd` | ArgoCD runtime config and external Valkey integration owned by platform maintainers.            | Kustomize config for notifications and external Valkey secret wiring.                                        | Depends on Vault-backed ExternalSecret and external Valkey endpoint; routes are handled by the ArgoCD ingress behind the k8s router.        | Validate static contracts and secret handling; live sync requires ArgoCD runtime checks.                                                                                              |
| `cert-manager` | Local certificate issuer config owned by platform maintainers.                                  | Kustomize config for mkcert ClusterIssuer.                                                                             | Depends on cert-manager controller and local CA material; do not commit private keys.                                          | Validate manifests statically; live readiness requires cert-manager checks.                                                                                                           |
| `eso` | External Secrets Operator platform config owned by platform maintainers.                        | Kustomize config for the Vault ClusterSecretStore, token-reviewer binding, and Prometheus auth and Rollouts notification ExternalSecrets.                                         | Depends on external Vault, exact `vault` audience, and approved Vault policy; secret values stay outside Git.                  | Validate with `"$HOME/.venvs/hyhome-validation/bin/python" scripts/validate-vault-eso-contracts.py --root .` plus static secret checks; live readiness requires ESO/Vault checks.                                         |
| `external-services` | In-cluster Service/EndpointSlice contracts for external services owned by platform maintainers. | Kustomize config for Valkey, Tempo, and the authenticated Alloy OTLP endpoint (4322). | Depends on external runtimes and stable local network addresses; OpenBao, Prometheus, and Grafana use external HTTPS names instead. | Validate static contracts; live reachability requires `infrastructure/verify/verify-external-services.sh`. |
| `headlamp` | Headlamp ingress config owned by platform maintainers.                                          | Kustomize config for Headlamp ingress.                                                                                 | Depends on Headlamp controller and local ingress/TLS route.                                                                    | Validate manifests statically; live route requires ingress/TLS checks.                                                                                                                |
| `ingress-routes` | k8s router apex redirects owned by platform maintainers (PROD-ADR-0014).                             | Kustomize config for `hy-k8s.home.arpa/<name>` 301 redirects to `<name>.hy-k8s.home.arpa`.                             | Depends on Traefik, the `mkcert-ca-issuer` ClusterIssuer, and the k8s router on `192.168.0.14`.                          | Validate with `validate-infrastructure-contracts.sh`; live redirect requires `CHECK_K8S_ROUTER=true`.                                                                                 |
| `kiali` | Kiali ingress config owned by platform maintainers.                                             | Kustomize config for Kiali ingress and Prometheus/Grafana auth ExternalSecrets.                                                                                    | Depends on Kiali, Istio, Vault-backed ExternalSecrets, and observability endpoints.                                                                          | Validate manifests and Kiali egress policy; live route requires ingress/TLS checks.                                                                                                   |
| `monitoring` | Monitoring integration config owned by platform maintainers. | Kustomize config for kube-state-metrics, Alloy collection, and Prometheus API auth. | Depends on monitoring namespace and external observability services; metrics NodePorts are retired. | Validate manifests statically; live behavior requires monitoring and external service checks. |
| `namespaces` | Namespace desired state, 7-namespace resource guardrails, and cluster `PriorityClass` tiers owned by platform maintainers. | Kustomize config for all 10 namespaces (`enforce: restricted` pinned to `v1.36` on 8 namespaces: `monitoring`, `platform`, `apps`, `traefik`, `argo-rollouts`, `cert-manager`, ESO, `headlamp`; `argocd` on `audit`/`warn` restricted with `Prune=false`; `istio-system` on `privileged`), `LimitRange`/`ResourceQuota` across 7 namespaces (`apps`, `monitoring`, `headlamp`, `argo-rollouts`, `traefik`, `cert-manager`, ESO), and `platform-critical`/`platform-standard`/`apps-default` PriorityClasses. | Cluster-scoped namespace and PriorityClass objects plus per-namespace resource guardrails; no secrets. | Validate Kustomize completeness, pinned JSON schemas, and static infrastructure contracts. |
| `network-policies` | Network egress and ingress policy owned by platform/security maintainers. | Kustomize config covering egress across all 10 namespaces plus explicit ingress policies across 8 namespaces (`apps`, `argo-rollouts`, `cert-manager`, ESO, `headlamp`, `monitoring`, `platform`, `traefik`; `argocd` uses 5 chart-managed ingress policies and `istio-system` retains its `kiali` policy). | Depends on namespace labels, post-DNAT API/node CIDR (`10.250.0.0/24`), pod CIDR (`10.42.0.0/16`), `kube-dns`, Traefik ingress pods, Alloy telemetry scraping/OTLP, external service addresses, Vault, Valkey, and observability endpoints. | Validate Kustomize completeness and manifests; live behavior requires `verify-network-policies.sh`. |

##### Interfaces

이 README는 별도의 외부 입출력 계약을 정의하지 않으며, 각 디렉터리의 의존성과 경로는 Platform Coverage Matrix의 열이 적는다.

###### Security Boundary

secret 값과 credential을 다루지 않는 경계는 아래 Usage > Prerequisites에 적혀 있다.

#### Usage

##### Prerequisites

각 디렉터리는 desired state만 선언한다. secret 값, 외부 서비스 런타임, live
cluster 변경은 이 폴더의 범위가 아니며 [gitops](../README.md)의 경계를 따른다.

##### Selected Start

변경은 reviewed pull request로 반영하고 ArgoCD가 동기화한다. 운영 절차는
`docs/05.operations/`가 소유한다.

#### Checks

##### Readiness

각 행의 Validation and operations 열이 해당 디렉터리의 정적 검증 명령을
명시한다. 저장소 전체 검증은 `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py staged`로 실행한다.

##### Failure Handling

이 README는 별도의 관측·복구 절차를 두지 않으며, 각 디렉터리의 live 확인은 Platform Coverage Matrix의 Validation and operations 열이 적는다.

###### Runbook Links

이 README는 별도의 runbook 링크를 두지 않으며, 운영 절차의 소유처는 Selected Start에 `docs/05.operations/`로 적혀 있다.
