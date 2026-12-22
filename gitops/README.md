---
title: "gitops"
version: "1.1.4"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-22"
---
# gitops

## 문서 개요

### 목적과 독자

이 README는 gitops의 사용·연결·검사 위치를 찾는 운영자와 기여자를 안내한다. 현재 역할은 [Service](#service)와 [Usage](#usage)에 기록한다.

### 책임과 적용 범위

platform은 gitops의 진입 경로를 유지한다. 이 경로의 파일과 경계는 [Purpose](#purpose), 사용 조건은 [Usage](#usage), 검사는 [Checks](#checks)가 설명한다.

## 내용 계약

### 입력과 전제

입력과 전제는 아래 역할별 본문의 해당 절에 기록한다.

### 본문과 규칙


> ArgoCD App-of-Apps 기반으로 로컬 클러스터 desired state를 선언형 관리한다.

#### Service

##### Purpose

이 디렉터리는 ArgoCD가 동기화할 GitOps 리소스를 포함한다. 프로젝트 경계(AppProject), ApplicationSet, 루트 애플리케이션, 플랫폼 리소스, 워크로드 리소스를 분리해 로컬 k3d 클러스터의 declarative desired state를 Git에 versioned 상태로 추적한다.

정상 운영 변경은 feature branch에서 매니페스트를 수정하고 PR review 이후 ArgoCD reconciliation으로 반영한다. live cluster를 직접 변경하는 명령은 bootstrap-only 또는 break-glass 맥락이 명시된 경우에만 문서화한다.

현재 구현 범위는 `clusters/local`의 bootstrap/AppProject/ApplicationSet, `apps/root`의 플랫폼 Application 선언, `platform/*`의 공통 컴포넌트, `workloads/adminer`의 앱 패턴 참조 구현이다.

```text
gitops/
├── clusters/    # root Application, AppProjects, apps ApplicationSet
├── apps/        # platform-* Application 선언과 App-of-Apps entry
├── platform/    # 공통 플랫폼 리소스
├── workloads/   # ApplicationSet이 스캔하는 앱 워크로드
├── AGENTS.md    # 폴더 에이전트 지시
└── README.md
```

- PROD-ADR-0001 (`docs/02.architecture/02.decisions/README.md`)
- PROD-ADR-0007 (`docs/02.architecture/02.decisions/README.md`)
- Architecture (`docs/02.architecture/01.descriptions/README.md`)
- [Workloads README](./workloads/README.md)
- [Examples README](../examples/README.md)

###### Audience

이 README의 주요 독자:

- Developers
- Operators
- Documentation Writers

###### Service Coverage Matrix

이 표는 `gitops/`의 bootstrap 진입점과 운영 책임을 연결한다.
`repository-quality` 게이트는 이 표가 실제 `clusters/local`, `apps/root`
디렉터리와 동기화되어 있는지 검증한다. 공통 플랫폼 리소스는
[platform/](./platform/)의 Platform Coverage Matrix가, 앱 워크로드는
[workloads/](./workloads/)의 Workload Coverage Matrix가 소유한다.

| Area                         | Purpose and owner                                                                               | Lifecycle and config                                                                                                   | Dependencies, routes, secrets                                                                                                  | Validation and operations                                                                                                                                                             |
| ---------------------------- | ----------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `clusters/local`             | Local ArgoCD bootstrap entrypoint owned by platform maintainers.                                | Contains root Application, AppProjects, and workload ApplicationSet.                                                   | Depends on ArgoCD and the repository URL/target revision contract; no application secrets live here.                           | Validate root Application/ApplicationSet hierarchy with `bash scripts/validate-gitops-structure.sh` and static contracts with `bash scripts/validate-infrastructure-contracts.sh`. |
| `apps/root`                  | App-of-Apps root for platform components owned by platform maintainers.                         | Declares platform Application resources and Kustomize entrypoint.                                                      | Depends on `gitops/platform/*` paths, the self-managed `gitops/clusters/local` config app, and ArgoCD project permissions.     | Validate platform-project and local-source boundaries with GitOps structure and manifest checks before PR merge.                                                                      |

##### Interfaces

`platform/external-services`의 `Service`와 `EndpointSlice` 파일은 외부
management Valkey·Tempo·Alloy 연결의 Git desired state SSoT다.
management/development PostgreSQL은 현재 K8s EndpointSlice 소비자가 없는
호스트 loopback 서비스다.
OpenBao·Prometheus·Grafana는 외부 HTTPS 이름으로 접근하며 이 디렉터리에서
Service/EndpointSlice를 선언하지 않는다.
ArgoCD는 `infrastructure/argocd/values-local.yaml`의 `resource.exclusions`
override로 EndpointSlice를 관리한다. 이 값은 운영자의 Argo CD `helm upgrade`
뒤에만 live에 반영되며, 그 전이나 runtime drift 때문에 직접 EndpointSlice
patch/apply가 필요한 경우에도 이는 human-approved break-glass 예외이고,
실행 후 실제 endpoint 값을 Git과 운영 증적에 되돌려 맞춰야 한다.

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| 외부 서비스 Service와 EndpointSlice 파일 | 외부 management Valkey·Tempo·Alloy | ArgoCD의 Valkey 연결, Kiali의 Tempo 조회, in-cluster Alloy의 인증 OTLP 전송(trace와 log, `alloy-external` 4322) | [External Service Contract Matrix](#external-service-contract-matrix) | 주소·포트·네트워크 실패는 해당 cache 또는 telemetry 경로를 끊는다. Git의 tuple과 실제 연결 상태를 구분해 확인하고 외부 런타임 복구는 서비스 소유자에게 넘긴다. 직접 EndpointSlice 변경은 위 break-glass 경계를 따른다. |
| OpenBao·Prometheus·Grafana 외부 HTTPS 이름 | 외부 OpenBao·Prometheus·Grafana 서비스 | OpenBao는 ESO, Prometheus는 Alloy remote-write·Rollouts analysis·Kiali, Grafana는 Kiali와 브라우저 사용자 | [External Service Contract Matrix](#external-service-contract-matrix) | DNS·TLS·인증 실패 시 secret refresh, metric 전송·조회 또는 UI 연결을 성공으로 판정하지 않는다. CA·선언·권한을 해당 운영 절차에서 확인하며 TLS 우회나 평문 secret 대체는 허용하지 않는다. |

###### External Service Contract Matrix

이 표는 외부 런타임 자체가 아니라 Kubernetes interface contract만 정리한다.
`Valkey auth`는 management `mng-valkey`를 소비한다. 이전
`postgres-ha`/`pg-router` write/read와 Valkey cluster는 현행 K8s 계약에서
제외되었으며, Adminer Rollout도 기본 DB 서버를 지정하지 않는다. Adminer UI
HTTP 응답과 Rollout readiness만으로 DB 로그인·쿼리 성공을 주장할 수 없다.
Management/development PostgreSQL의 host-loopback publish와 Docker 내부
development Valkey는 이 표의 K8s EndpointSlice 대상이 아니다. 현재
서비스별 경계는
PROD-AD-0003이 소유하며 Stage 02 architecture router(`docs/02.architecture/`)에서 찾는다.
host, port, secret key, TLS/CA, rotation, namespace naming을 바꾸는 작업은
별도 승인된 외부 서비스 또는 secret-management pass에서 다룬다.

| Contract           | Host / service                                                                     | Port    | Database or Vault path                                                                                                 | Secret keys                                                                                                                                        | TLS / CA                                                                                                                                                                                                   | Rotation responsibility                                                                                                                  | Namespace convention                                                                                                          | Validation                                                                                                                                                            |
| ------------------ | ---------------------------------------------------------------------------------- | ------- | ---------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `Vault API`        | `openbao.hy.home.arpa` (OpenBao behind the external Traefik); CoreDNS custom zone resolves it to host `192.168.0.13` (PROD-ADR-0016). | `443`   | ClusterSecretStore path `secret`; active OpenBao KV paths platform/argocd, platform/notifications, platform/prometheus-api, platform/grafana-api and platform/k8s-otlp. `platform/postgres-app` has no current OpenBao KV entry. | Kubernetes auth role `eso-read-platform`, service account `external-secrets/external-secrets`, audiences `vault` and the API server audience (OpenBao sends the token to TokenReview as its own credential); no secret value is stored in Git. | ESO uses TLS to `https://openbao.hy.home.arpa` and verifies the certificate with the mkcert root CA ConfigMap `external-secrets/openbao-ca`; external Vault management also requires HTTPS and a verified CA. | External Vault operator owns `bound_audiences=vault`, Vault token, policy application, auth mount refresh, and secret rotation evidence. | Service contract lives in `platform`; ESO service account lives in `external-secrets`.                                        | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/validate-vault-eso-contracts.py --root .`; `bash scripts/validate-infrastructure-contracts.sh`; live ESO/Vault checks require trusted kubeconfig. |
| `Valkey auth`      | `valkey-external.platform.svc.cluster.local`; EndpointSlice host `192.168.0.13` (`mng-valkey`).   | `6379` → host `26379` | Vault path platform/argocd property `valkey_password`.                                                               | ExternalSecret `argocd-external-valkey` writes Kubernetes key `redis-password`.                                                                    | Current repository contract is TCP only; TLS/CA material is owned by the external Valkey service workspace if enabled.                                                                                     | External Valkey owner rotates `valkey_password` in Vault; ESO refreshes the ArgoCD target secret on its configured interval.             | Service contract lives in `platform`; ArgoCD target secret lives in `argocd`.                                                 | `bash scripts/validate-infrastructure-contracts.sh`; live secret readiness uses `infrastructure/verify/verify-secrets.sh`. <!-- pragma: allowlist secret -->        |

관측 서비스 interface는 위 표와 따로 둔다. 두 EndpointSlice의 host는 `192.168.0.13`이다.

- `alloy-external` `4322`: in-cluster Alloy가 trace와 log를 OTLP/HTTP로 보낸다(PROD-ADR-0023). 인증값은 OpenBao platform/k8s-otlp에서 ESO가 동기화한다.
- `tempo-external` `3200`: Kiali가 trace를 조회한다. 인증은 없다.

###### Workload Image and Kind Policy Matrix

이 표는 현재 GitOps desired state에서 안전하게 자동 검증할 수 있는 image tag와
workload kind 정책을 정리한다. `repository-quality` 게이트는 active
`gitops/workloads/*` container image가 명시적 non-latest tag 또는 digest를
사용하는지 확인하고, workload manifest kind가 `apps` AppProject의
`namespaceResourceWhitelist` 안에 있는지 검증한다.

| Surface                 | Current image policy                                                      | Resource-kind policy                                                                                    | Current evidence                                                                                                                                                                                              | Deferred boundary                                                                                                       | Validation                                                                                                                                    |
| ----------------------- | ------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `gitops/workloads/*`    | Container specs must use an explicit non-latest tag or digest.            | Manifest kinds must remain within the tightened `apps` AppProject `namespaceResourceWhitelist`.         | Current active image: `adminer:6.3.1`; current kinds: `AnalysisTemplate`, `DestinationRule`, `Ingress`, `PeerAuthentication`, `Rollout`, `Service`, `VirtualService`; policy-optional kind: `ExternalSecret`. | New workload kinds require an app onboarding policy decision before being added to the AppProject.                      | `bash scripts/validate-gitops-structure.sh` and `bash scripts/validate-k8s-manifests.sh .`. |
| `gitops/platform/*`     | Raw platform pod templates must use an explicit non-latest tag or digest. | Platform resources stay governed by the platform AppProject and component-specific manifests or charts. | Current raw platform images: `grafana/alloy:v1.18.1`, `registry.k8s.io/kube-state-metrics/kube-state-metrics:v2.20.0`.                                                                                        | AppProject permissions and chart-managed resource-kind tightening remain separate semantic follow-ups.                  | `bash scripts/validate-gitops-structure.sh` and `bash scripts/validate-k8s-manifests.sh .`. |
| `examples/sample-app/*` | placeholder image values are allowed only in the onboarding template.     | Example manifests are not active desired state until copied into `gitops/workloads/<appname>`.          | Template image placeholder: `ghcr.io/<owner>/<appname>:<tag>`.                                                                                                                                                | Replace placeholders and re-run active workload validation before committing a copied `gitops/workloads/<appname>` app. | `bash scripts/validate-k8s-manifests.sh .`.                                               |

###### AppProject Allow-list Rationale Matrix

이 표는 AppProject allow-list tightening 후 현재 허용 항목의 근거를
고정한다. `apps` AppProject는 cluster-scoped 리소스를 허용하지 않고,
active workload kind와 정책상 optional인 `ExternalSecret`만 허용한다.
`platform` AppProject는 Helm chart-managed 리소스 때문에 raw manifest
scan만으로 축소하지 않는다.

| Project    | Allow-list surface                  | Current allowed kinds                                                                                           | Evidence class                                                                                                                                                 | Tightening boundary                                                                                                          | Validation                                                                                                                                                                                                                                             |
| ---------- | ----------------------------------- | --------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `apps`     | `clusterResourceWhitelist`          | None.                                                                                                           | Workloads own no cluster-scoped resources; `apps` namespace is owned by the platform namespace manifests.                                      | Re-add only with an approved app-owned cluster resource design and live reconciliation impact review.                        | `bash scripts/validate-gitops-structure.sh`.                                                                                                                                                       |
| `apps`     | `active namespaceResourceWhitelist` | `AnalysisTemplate`, `DestinationRule`, `Ingress`, `PeerAuthentication`, `Rollout`, `Service`, `VirtualService`. | Active `gitops/workloads/adminer` manifests use these kinds.                                                                                                   | These kinds are required for the current implemented workload pattern.                                                       | `bash scripts/validate-gitops-structure.sh` and `bash scripts/validate-k8s-manifests.sh .`.                                                                                                          |
| `apps`     | `policy namespaceResourceWhitelist` | `ExternalSecret`.                                                                                               | `docs/05.operations/02.policies/README.md` allows optional secret-backed workloads through ESO only.                                   | Remove only if app onboarding policy no longer supports ESO-backed app secrets.                                              | App onboarding policy review.                                                                                                                                                                             |
| `platform` | `platform AppProject allow-lists`   | Raw platform manifests plus rendered chart-managed platform components.                                         | `bash scripts/render-platform-chart-kinds.sh .` renders Helm charts and confirms kind coverage against the platform AppProject after raw manifest scan review. | New platform chart kinds require chart render review and ArgoCD sync impact review before the AppProject allow-list changes. | `bash scripts/render-platform-chart-kinds.sh .`, `bash scripts/validate-infrastructure-contracts.sh`, `bash scripts/validate-gitops-structure.sh` and `bash scripts/validate-k8s-manifests.sh .`. |

###### Platform Chart Render Review Matrix

이 표는 `gitops/apps/root`의 Helm chart Application을 `helm template
--include-crds`로 렌더링한 결과다. platform AppProject allow-list는 아래
kind와 raw platform manifest kind를 기준으로 유지한다.

| Application                          | Chart              | Target revision | Namespace          | Rendered apiVersion/kinds                                                                                                                                                                                                                                                                                                                                                                                                         |
| ------------------------------------ | ------------------ | --------------- | ------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `platform-cert-manager`              | `cert-manager`     | `v1.21.3`       | `cert-manager`     | `Service`, `ServiceAccount`, `admissionregistration.k8s.io/MutatingWebhookConfiguration`, `admissionregistration.k8s.io/ValidatingWebhookConfiguration`, `apiextensions.k8s.io/CustomResourceDefinition`, `apps/Deployment`, `batch/Job`, `rbac.authorization.k8s.io/ClusterRole`, `rbac.authorization.k8s.io/ClusterRoleBinding`, `rbac.authorization.k8s.io/Role`, `rbac.authorization.k8s.io/RoleBinding`.                     |
| `platform-external-secrets-operator` | `external-secrets` | `2.15.0`        | `external-secrets` | `Secret`, `Service`, `ServiceAccount`, `admissionregistration.k8s.io/ValidatingWebhookConfiguration`, `apiextensions.k8s.io/CustomResourceDefinition`, `apps/Deployment`, `rbac.authorization.k8s.io/ClusterRole`, `rbac.authorization.k8s.io/ClusterRoleBinding`, `rbac.authorization.k8s.io/Role`, `rbac.authorization.k8s.io/RoleBinding`.                                                                                     |
| `platform-headlamp`                  | `headlamp`         | `0.41.0`        | `headlamp`         | `Secret`, `Service`, `ServiceAccount`, `apps/Deployment`, `rbac.authorization.k8s.io/ClusterRoleBinding`.                                                                                                                                                                                                                                                                                                                         |
| `platform-istio-base`                | `base`             | `1.31.4`        | `istio-system`     | `ServiceAccount`, `admissionregistration.k8s.io/ValidatingWebhookConfiguration`, `apiextensions.k8s.io/CustomResourceDefinition`.                                                                                                                                                                                                                                                                                                 |
| `platform-istio-cni`                 | `cni`              | `1.31.4`        | `istio-system`     | `ConfigMap`, `ServiceAccount`, `apps/DaemonSet`, `rbac.authorization.k8s.io/ClusterRole`, `rbac.authorization.k8s.io/ClusterRoleBinding`.                                                                                                                                                                                                                                                                                         |
| `platform-istiod`                    | `istiod`           | `1.31.4`        | `istio-system`     | `ConfigMap`, `Service`, `ServiceAccount`, `admissionregistration.k8s.io/MutatingWebhookConfiguration`, `admissionregistration.k8s.io/ValidatingWebhookConfiguration`, `apps/Deployment`, `rbac.authorization.k8s.io/ClusterRole`, `rbac.authorization.k8s.io/ClusterRoleBinding`, `rbac.authorization.k8s.io/Role`, `rbac.authorization.k8s.io/RoleBinding`. |
| `platform-kiali`                     | `kiali-operator`   | `2.35.0`        | `istio-system`     | `ServiceAccount`, `apiextensions.k8s.io/CustomResourceDefinition`, `apps/Deployment`, `kiali.io/Kiali`, `rbac.authorization.k8s.io/ClusterRole`, `rbac.authorization.k8s.io/ClusterRoleBinding`.                                                                                                                                                                                                                                  |
| `platform-rollouts`                  | `argo-rollouts`    | `2.40.9`        | `argo-rollouts`    | `ConfigMap`, `Service`, `ServiceAccount`, `apiextensions.k8s.io/CustomResourceDefinition`, `apps/Deployment`, `networking.k8s.io/Ingress`, `rbac.authorization.k8s.io/ClusterRole`, `rbac.authorization.k8s.io/ClusterRoleBinding`.                                                                                                                                                                                               |
| `platform-traefik`                   | `traefik`          | `42.1.3`        | `traefik`          | `ConfigMap`, `Service`, `ServiceAccount`, `apps/Deployment`, `rbac.authorization.k8s.io/ClusterRole`, `rbac.authorization.k8s.io/ClusterRoleBinding`.                                                                                                                                                                                                                                                                             |

###### Security Boundary

secret과 credential을 저장소에 커밋하지 않는 경계는 아래 Usage > Prerequisites의 Scope 문단에 함께 적혀 있다.

###### Secret Management Responsibility Matrix

이 표는 External Secrets, Vault, Kubernetes target Secret의 책임 경계를
정리한다. secret value, Vault KV 값, token, private key는 Git과 문서에
기록하지 않는다.

| Responsibility                       | Source / auth contract                                                                                                                                                         | Destination / naming rule                                                                                                                                           | Owner boundary                                                                                                                                                     | Value handling                                                                                                                                    | Validation                                                                                                                                                                                                                   |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ClusterSecretStore vault-backend`   | External Secrets Operator uses Vault Kubernetes auth through `vault-backend`, role `eso-read-platform`, exact audiences `vault` and `https://kubernetes.default.svc.cluster.local`, mount path `kubernetes`, and KV path `secret`. | Cluster-scoped store name stays `vault-backend`; service account is `external-secrets` in namespace `external-secrets`. | Platform/security owns the ClusterSecretStore manifest; external Vault operator owns matching `bound_audiences=vault`, auth configuration, and policy application. | No Vault token, reviewer JWT, CA content, or secret value is committed; these values stay outside Git and live auth refresh is operator-approved. | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/validate-vault-eso-contracts.py --root .`; `bash scripts/validate-infrastructure-contracts.sh`; `bash scripts/check-secret-handling.sh .`; live readiness uses `infrastructure/verify/verify-secrets.sh`. |
| `ArgoCD argocd-external-valkey`      | ExternalSecret reads Vault path platform/argocd property `valkey_password` through `vault-backend`.                                                                          | Kubernetes target Secret name stays `argocd-external-valkey` in namespace `argocd`; target key stays `redis-password`.                                              | Platform maintainers own ArgoCD secret wiring; external Valkey owner rotates `valkey_password` in Vault.                                                           | Secret values remain outside Git; ESO refresh interval controls ArgoCD target Secret updates.                                                     | `bash scripts/validate-infrastructure-contracts.sh`; `bash scripts/check-secret-handling.sh .`; live readiness uses `infrastructure/verify/verify-secrets.sh`.                                                             |
| `ArgoCD argocd-notifications-secret` | ExternalSecret reads Vault path `platform/notifications` property `slack_token` through `vault-backend`.                                                                       | Kubernetes target Secret name stays `argocd-notifications-secret` in namespace `argocd`; target key stays `slack-token`.                                            | Platform maintainers own notification wiring; notification token owner rotates `slack_token` in Vault.                                                             | Secret values remain outside Git; notification tokens must not appear in manifests, docs, or logs.                                                | `bash scripts/validate-infrastructure-contracts.sh`; `bash scripts/check-secret-handling.sh .`; live readiness uses `infrastructure/verify/verify-secrets.sh`.                                                             |
| `Sample app ExternalSecret`          | Optional onboarding example uses ESO remoteRef key `apps/<appname>/config` through `vault-backend`; the Vault CLI path remains `secret/apps/<appname>/config`.                 | Kubernetes target Secret name follows `<appname>-secret` in namespace `apps`; sample keys are `db_password` and `api_key`.                                          | App operator owns app-specific Vault path requests; platform/security approves Vault policy changes before enabling the sample.                                    | Sample stays value-free and remains commented out in `examples/sample-app/kustomization.yaml` until an app needs it.                              | `bash scripts/validate-k8s-manifests.sh .`; `bash scripts/check-secret-handling.sh .`; repo-quality validates the sample boundary.                                                                                           |

#### Usage

##### Prerequisites

이 트리의 desired state는 Git이 소유한다. secret 값은 승인된 외부 저장소에
두고 manifest에는 위 매트릭스에 나온 ExternalSecret, store, route 참조만 둔다.
클러스터를 직접 바꾸는 일은 명시적으로 승인된 bootstrap이나 break-glass 경로로
제한하며 그 결과는 다시 Git과 운영 증거에 반영해야 한다.

###### Scope

<a id="in-scope"></a>
**In Scope**

- ArgoCD AppProject, ApplicationSet, Application 리소스
- 플랫폼 공통 리소스와 워크로드 매니페스트
- 로컬 k3d 클러스터의 GitOps desired state
- 앱 온보딩을 위한 `gitops/workloads/` 구조

<a id="out-of-scope"></a>
**Out of Scope**

- k3d 클러스터 생성과 ArgoCD 설치 스크립트
- 외부 Vault/PostgreSQL/Valkey 런타임 자체 운영
- AWS/Azure 실제 cloud 리소스 프로비저닝
- live cluster mutation을 기본 운영 경로로 안내하는 문서

###### Namespace Ownership Matrix

이 표는 `CreateNamespace=true` 제거 후 namespace desired-state 소유권을
고정한다. steady-state GitOps Application/ApplicationSet은 namespace를
자동 생성하지 않고, bootstrap 또는 `gitops/platform/namespaces`가 owner로
남는다.

| Surface                      | Namespace surface                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | Declared namespace owner                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | Current behavior                                                                                                     | Remaining boundary                                                                                                    | Validation                                                                                                                                                                      |
| ---------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `root Application`           | `root-platform -> argocd`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 | ArgoCD namespace is created by the bootstrap/ArgoCD installation boundary, not by `gitops/platform/namespaces`.                                                                                                                                                                                                                                                                                                                                                                                                     | Root app no longer uses `CreateNamespace=true`; bootstrap must create `argocd` before applying the root Application. | Changing ArgoCD install ownership still requires an explicit bootstrap/ArgoCD install ownership pass.                 | `bash scripts/validate-gitops-structure.sh` and `bash scripts/validate-infrastructure-contracts.sh`.                       |
| `apps ApplicationSet`        | `apps-generator -> apps`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  | `gitops/platform/namespaces/namespace-apps.yaml` owns the desired namespace manifest.                                                                                                                                                                                                                                                                                                                                                                                                                               | ApplicationSet no longer uses `CreateNamespace=true`; `platform/namespaces` is the Git SSoT for `apps`.              | New app namespaces require namespace owner manifests before onboarding.                                               | `bash scripts/validate-gitops-structure.sh` and `bash scripts/validate-k8s-manifests.sh .`.                                   |
| `platform root Applications` | `platform-argocd-config -> argocd`; `platform-cluster-config -> argocd`; `platform-namespaces -> argocd`; `platform-cert-manager -> cert-manager`; `platform-cert-manager-config -> cert-manager`; `platform-eso-config -> external-secrets`; `platform-external-secrets-operator -> external-secrets`; `platform-external-services -> platform`; `platform-headlamp -> headlamp`; `platform-headlamp-config -> headlamp`; `platform-ingress-routes -> traefik`; `platform-istio-base -> istio-system`; `platform-istio-cni -> istio-system`; `platform-istiod -> istio-system`; `platform-kiali -> istio-system`; `platform-kiali-config -> istio-system`; `platform-monitoring -> monitoring`; `platform-network-policies -> platform`; `platform-rollouts -> argo-rollouts`; `platform-traefik -> traefik`. | `gitops/platform/namespaces/namespace-argocd.yaml` (adopted with `Prune=false` so it can never be deleted by reconciliation), `gitops/platform/namespaces/namespace-cert-manager.yaml`, `gitops/platform/namespaces/namespace-external-secrets.yaml`, `gitops/platform/namespaces/namespace-headlamp.yaml`, `gitops/platform/namespaces/namespace-istio-system.yaml`, `gitops/platform/namespaces/namespace-platform.yaml`, `gitops/platform/namespaces/namespace-monitoring.yaml`, `gitops/platform/namespaces/namespace-argo-rollouts.yaml`, and `gitops/platform/namespaces/namespace-traefik.yaml` own the desired namespace manifests. | Platform root Applications no longer use `CreateNamespace=true`; namespace manifests remain the Git SSoT.            | New platform namespaces must be added to `gitops/platform/namespaces` and the platform AppProject destinations first. | `bash scripts/validate-gitops-structure.sh` and `bash scripts/validate-k8s-manifests.sh .`. <!-- pragma: allowlist secret --> |

각 표의 `Validation`은 해당 책임을 따로 진단할 때의 leaf 예시다.
변경 경로에 맞는 로컬 검사 선택은 `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick`,
커밋 직전 최종 index 검사는 `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py staged`가 맡는다.
같은 입력과 설정의 leaf를 수동 명령으로 반복하지 않는다.

##### Selected Start

###### Working Procedure

1. 현재 플랫폼 구조는 Architecture (`docs/02.architecture/01.descriptions/README.md`), 운영 통제는 Operations Policy (`docs/05.operations/02.policies/README.md`)에서 확인한다.
2. 새 앱은 [examples/sample-app](../examples/sample-app/README.md)을 복사해 `gitops/workloads/<appname>/`에서 시작한다.
3. 변경은 feature branch와 PR review를 거쳐 `main`에 병합하고, ArgoCD가 Git 상태를 reconcile하도록 둔다.
4. 변경 작업 중에는 `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick`로 영향 경로를 검사하고,
   커밋 직전 최종 index는 `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py staged`로 검사한다. 표에
   적힌 직접 leaf 명령은 선택된 gate의 실패를 분리하거나 해당 책임을 따로
   확인할 때만 골라 실행하며 같은 입력의 gate를 반복하지 않는다.
5. secret 값은 매니페스트에 직접 쓰지 않고 External Secrets/Vault 계약으로 연결한다.

###### Link Basis

이 README의 링크 기준 위치는 `gitops/`다.

- 같은 폴더의 파일과 하위 경로는 현재 README 위치 기준 상대 링크로 연결한다.
- 상위 저장소 문서나 다른 stage 문서는 필요한 만큼 `../`로 올라가서 연결한다.
- 다른 README의 상대 링크를 그대로 복사하지 말고, 이 파일 위치 기준으로 다시 계산한다.

#### Checks

##### Readiness

변경 작업 중에는 `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick`로 영향받은 경로를
검사하고, 커밋 직전에는 최종 index에서 `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py staged`를
실행한다. 표의 직접 명령은 선택된 gate의 실패를 분리하거나 해당
책임을 따로 확인할 때 사용한다. live ArgoCD, Vault, ESO, route 및
외부 서비스의 준비 상태는 운영자가 소유하는 증거로 남는다.

GitOps 변경 리뷰는 바뀌지 않는 `apiVersion`, `kind`, `namespace`,
`name` identity를 비교한다. 소스 경로는 증거일 뿐이어서 내용이 같은 객체를
옮기면 `RETAIN` 하나가 나온다. 출력은 정렬된 `ADD`, `DELETE`, `RETAIN` identity
행뿐이며 manifest의 `data`, `spec`, `stringData`나 값은 절대 담지 않는다. 이
출력은 삭제 리뷰용 증거이고 Argo CD가 객체를 prune하거나 reconcile했다는
증명이 아니다. 정적 renderer는 현재의 `kustomize.config.k8s.io/v1beta1`
Kustomization 문법과 안전한 단일 토큰 identity·경로 필드만 받는다. CI에서는
`style-pr`만 PR base SHA를 기준으로 이 검사를 실행하고 push에서는 실행하지
않는다. base가 0 마흔 개로만 이루어져 있으면 사용 가능한 HEAD 부모를 쓰고 진짜 root일 때만
빈 기준으로 다룬다. 얕은 clone처럼 부모를 쓸 수 없으면 닫힌 쪽으로 실패한다.

##### Failure Handling

###### Current Hardening Deferrals

현재 GitOps 구조는 정적 검증을 통과하지만, 아래 항목은 별도 검증 증거가
필요하다.

- `apps` AppProject allow-list 최소화와 `CreateNamespace=true` 제거는
  desired-state에 반영되었고 위 matrix와 `repository-quality` 게이트가
  드리프트를 검증한다. live 반영은 ArgoCD reconciliation 증적으로 확인한다.
- image tag와 workload-kind 정책 스캔: active `gitops/workloads/*`와 raw
  `gitops/platform/*` pod template의 repo-static guardrail은 현재
  `repository-quality` 게이트에 포함한다. OPA/Conftest-style policy
  bundle은 `scripts/validate-policy-gates.sh`와 `policy/conftest/`가 담당한다.
  kube-linter는 non-style hook으로 staged QA와 PR `style-pr`에서 강제한다.
- k8s router runtime proof: Traefik LoadBalancer fallback과
  `CHECK_K8S_ROUTER=true` router 검증은 이 저장소 live test가 담당하지만,
  host 주소 `192.168.0.14` 할당과 이름 해석은 operator 경계에서 다룬다.

###### Runbook Links

이 디렉터리 README는 별도의 runbook 링크를 두지 않으며, 운영 정책과 아키텍처를 확인하는 경로는 Selected Start의 Working Procedure에 적혀 있다.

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
