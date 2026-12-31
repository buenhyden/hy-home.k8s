---
title: "Service Mesh & cert-manager Operations Policy"
version: "2.3.0"
type: "operation/policy"
status: "active"
owner: "platform"
updated: "2026-12-31"
artifact_id: "POL-0002"
---

# Service Mesh & cert-manager Operations Policy

## 내용 계약

### 본문과 규칙

#### Purpose and Scope

##### Objective

이 문서는 cert-manager(TLS 자동화), Istio(서비스메시), Kiali(메시 관측) 운영 통제 기준을 정의한다.
플랫폼 확장 컴포넌트의 보안 정책, 갱신 제약, 허용/금지 작업을 명시한다.
클러스터 UI(Headlamp) 통제는 [POL-0003](./0003-rollouts-notifications-headlamp-policy.md),
k8s router와 live 변경 예외의 공통 기준은 [POL-0001](./0001-k8s-gitops-operations-policy.md)이 소유한다.

##### Applies To

- cert-manager + mkcert ClusterIssuer(`mkcert-ca-issuer`)
- Istio(istiod) + sidecar 주입 정책
- Kiali + 외부 Observability 연동

cert-manager, Istio, Kiali의 정확한 chart 버전은 각 Application manifest의 `targetRevision`이 소유하며 이 정책은 버전을 복제하지 않는다. 인증서 발급은 mkcert CA ClusterIssuer 하나이며 ACME issuer는 채택하지 않는다.

- **Systems**: `gitops/platform/{cert-manager,kiali}/`, `gitops/apps/root/platform-istio-base-app.yaml`, `gitops/apps/root/platform-istio-cni-app.yaml`, `gitops/apps/root/platform-istiod-app.yaml`, `infrastructure/bootstrap-local.sh`
- **Agents**: 문서/운영 자동화 에이전트
- **Environments**: Linux server local cluster

###### Exclusions

이 정책은 범위에서 제외한다고 따로 표시한 항목을 Applies To에 두지 않으며, 금지 작업은 아래 Requirements의 Disallowed 항목에 적혀 있다. multi-cluster Istio와 Jaeger 연동은 범위 밖이며, trace는 Tempo를 쓴다.

<a id="decision-reasons"></a>

###### 선택 이유와 버린 대안

이 표는 현재 선택의 배경 설명이며 새 규칙을 만들지 않는다. 통제는 아래 규칙 표가 소유한다. Istio release 선택과 Kiali 설치 방식의 이유는 [WS-AD-0005](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md#decisions-in-force)에 있다.

| 현재 선택 | 고른 이유 | 버린 대안과 이유 |
| --- | --- | --- |
| cert-manager와 mkcert CA (`MESH-R001`, `MESH-R003`) | 로컬 신뢰 저장소에 이미 있는 mkcert rootCA를 재사용해, 서비스마다 손대지 않고 선언으로 발급한다. 기존 ArgoCD TLS만 동작 보존을 위해 수동 주입을 유지한다. 서비스 인증서는 `Certificate` manifest가 아니라 Ingress의 `cert-manager.io/cluster-issuer: mkcert-ca-issuer` annotation으로 발급한다. 대신 bootstrap이 rootCA Secret을 주입하고 AppProject가 cert-manager CRD를 허용해야 한다. | 수동 인증서 주입: 서비스가 늘수록 수작업이 는다. self-signed Issuer: 브라우저가 신뢰하지 않는다. Vault PKI: 로컬 환경에는 과하다. ACME: 로컬 도메인에 맞지 않는다. |
| Istio sidecar를 Helm chart와 GitOps로 설치 (`MESH-R010`~`MESH-R018`, `MESH-R030`) | 제품 요구가 Istio와 Kiali를 지정하며, 설치를 Git 선언으로 관리한다. 주입은 opt-in이라 시스템 namespace에 영향이 없고, istiod requests는 단일 host 예산에 맞춘다. 대신 주입된 pod는 container와 자원 사용이 늘고, AppProject가 Istio CRD를 허용해야 한다. | Linkerd: 요구와 다르다. `istioctl` 설치: GitOps로 선언 관리할 수 없다. Istio IngressGateway: ingress controller와 포트가 충돌한다. |
| Kiali를 외부 Prometheus·Grafana·Tempo에 연결 (`MESH-R019`~`MESH-R025`) | mesh topology, 메트릭, trace를 한 UI에서 보고, 이미 운영 중인 외부 stack을 재사용해 cluster 자원을 아낀다. 대신 외부 경로와 egress NetworkPolicy를 유지해야 하고 Istio가 먼저 설치돼야 한다. 익명 접근은 로컬 전용이라 받아들인다. | cluster 안에 Prometheus 설치: 이미 있는 외부 stack과 자원이 중복된다. Grafana만 사용: Istio mesh topology를 보여 주지 못한다. |

#### Rules

##### Requirements

| Rule ID | Condition | Requirement | Enforcement | Evidence |
| --- | --- | --- | --- | --- |
| MESH-R001 | Always | **Required**: ClusterIssuer 단일 운영: `mkcert-ca-issuer` (CA type, mkcert rootCA 참조) | RUN-0003 | none |
| MESH-R002 | Always | **Required**: rootCA Secret 이름 고정: `mkcert-root-ca` (namespace: `cert-manager`, key: `tls.crt` / `tls.key`) | RUN-0003 | none |
| MESH-R003 | Always | **Required**: ArgoCD TLS는 `argocd-local-tls` Secret 수동 주입 유지 — 별도 결정 전까지 cert-manager로 이관하지 않는다 | `infrastructure-contracts` | none |
| MESH-R004 | HTTPS 접근 전 | **Required**: `rootCA.pem`은 로컬 신뢰 저장소에 등록 후 HTTPS 접근 | RUN-0003 | none |
| MESH-R005 | Always | **Required**: `secrets/certs/rootCA-key.pem` 파일을 평문 커밋 금지 | `secret-handling` | none |
| MESH-R006 | 운영자 승인 후 | **Allowed**: cert-manager controller 재시작은 운영자 승인 후 [플랫폼 확장 런북](../03.runbooks/0003-platform-expansion-bootstrap-runbook.md)의 절차로 수행 | RUN-0003 | none |
| MESH-R007 | Always | **Allowed**: ClusterIssuer 상태 확인은 [플랫폼 확장 런북](../03.runbooks/0003-platform-expansion-bootstrap-runbook.md)의 검증 절차로 수행 | RUN-0003 | none |
| MESH-R008 | Always | **Disallowed**: `mkcert-root-ca` Secret 평문 커밋 | `policy-gates` | none |
| MESH-R009 | Always | **Disallowed**: ClusterIssuer 다중 운영 (이름 오염 위험) | Semantic review | none |
| MESH-R010 | Always | **Required**: IngressGateway를 선언하지 않는다 (istiod Application values에 gateway 없음) | Semantic review | none |
| MESH-R011 | Always | **Required**: sidecar 주입 opt-in: namespace `istio-injection=enabled` 레이블 명시적 부여 | Semantic review | none |
| MESH-R012 | Always | **Required**: istiod 자원 예산: `cpu: 100m, memory: 128Mi` (requests) | Semantic review | none |
| MESH-R013 | Always | **Required**: sync-wave 순서 강제: `istio-base`·`istio-cni`(wave:1) → `istiod`(wave:2, `pilot.cni.enabled: true`). CNI를 끄면 [GITOPS-R022](./0001-k8s-gitops-operations-policy.md)의 `restricted`가 주입된 pod를 거부한다 | Semantic review | none |
| MESH-R014 | Mesh 내 namespace일 때 | **Allowed**: Mesh 내 namespace에 `istio-injection=enabled` 레이블 추가 | Semantic review | none |
| MESH-R015 | Always | **Disallowed**: `argocd`, `cert-manager`, `headlamp`, `external-secrets`, `platform` namespace에 `istio-injection=enabled` 레이블 부여. `argo-rollouts`와 `istio-system`에도 주입 레이블을 두지 않고, `monitoring`은 `istio-injection=disabled`를 명시적으로 유지한다 | Semantic review | none |
| MESH-R016 | Always | **Disallowed**: mesh 대상인 [`apps`](../../../gitops/platform/namespaces/namespace-apps.yaml)와 [`traefik`](../../../gitops/platform/namespaces/namespace-traefik.yaml)의 `istio-injection=enabled` 레이블 제거 | Semantic review | none |
| MESH-R017 | Always | **Disallowed**: IngressGateway 활성화 | Semantic review | none |
| MESH-R018 | Always | **Disallowed**: Ambient mesh 전환(로컬 플랫폼 스코프 외) | Semantic review | none |
| MESH-R019 | Always | **Required**: auth: `anonymous` (로컬 전용) | Semantic review | none |
| MESH-R020 | Always | **Required**: Prometheus: `https://prometheus.hy.home.arpa`, Basic Auth `secret:kiali-prometheus-auth:*` | RUN-0003 | none |
| MESH-R021 | Always | **Required**: Grafana: `internal_url`과 브라우저 링크 `external_url` 모두 `https://grafana.hy.home.arpa`, bearer `secret:kiali-grafana-auth:token`(Viewer service account) | RUN-0003 | none |
| MESH-R022 | Always | **Required**: gateway CA: `istio-system/kiali-cabundle` (bootstrap 생성) | `infrastructure-contracts` | none |
| MESH-R023 | Always | **Required**: Tempo(Tracing): `internal_url` `http://tempo-external.platform.svc.cluster.local:3200` | RUN-0003 | none |
| MESH-R024 | Always | **Required**: egress NetworkPolicy: host 주소 `192.168.0.13/32`의 `443`, `3200` 허용. 그 밖에는 필요한 Kubernetes API, DNS, Istio control plane egress만 허용한다 | `infrastructure-contracts` | none |
| MESH-R025 | Always | **Required**: hostname: `kiali.hy-k8s.home.arpa`, TLS: cert-manager 발급 (`kiali-tls`) | RUN-0003 | none |
| MESH-R026 | Always | **Disallowed**: 프로덕션에 anonymous auth 유지 | Semantic review | none |
| MESH-R027 | Always | **Disallowed**: Kiali egress를 `0.0.0.0/0` 등 광역 cidr로 확장 | Semantic review | none |
| MESH-R028 | 모든 IP/endpoint 변경 시 | `scripts/validate-infrastructure-contracts.sh` PASS가 모든 IP/endpoint 변경의 선행 조건이다. 이 검사의 선택과 실행은 QA 실행 레지스트리가 소유한다. | `infrastructure-contracts` | none |
| MESH-R029 | bootstrap-local.sh 변경 시 | shell syntax 정적 검증 후 bootstrap-local.sh 변경을 반영한다. | `selected-style` | none |
| MESH-R030 | Always | cert-manager/Istio/Kiali GitOps 리소스는 AppProject `platform` 스코프 내에서만 배포된다. | `gitops-structure` | none |

| Rule ID | Level | Status |
| --- | --- | --- |
| MESH-R001 to MESH-R006 | required | active |
| MESH-R007 | optional | active |
| MESH-R008 to MESH-R013 | required | active |
| MESH-R014 | optional | active |
| MESH-R015 to MESH-R030 | required | active |

###### TLS / cert-manager

- `MESH-R001`
- `MESH-R002`
- `MESH-R003`
- `MESH-R004`
- `MESH-R005`
- `MESH-R006`
- `MESH-R007`
- `MESH-R008`
- `MESH-R009`

###### Istio / Service Mesh

- `MESH-R010`
- `MESH-R011`
- `MESH-R012`
- `MESH-R013`
- `MESH-R014`
- `MESH-R015`
- `MESH-R016`
- `MESH-R017`
- `MESH-R018`

###### Kiali / Observability

- `MESH-R019`
- `MESH-R020`
- `MESH-R021`
- `MESH-R022`
- `MESH-R023`
- `MESH-R024`
- `MESH-R025`
- `MESH-R026`
- `MESH-R027`

###### CI Governance

- `MESH-R028`
- `MESH-R029`
- `MESH-R030`

##### Exceptions

- rootCA 재발급 시 `mkcert-root-ca` Secret 재주입 후 cert-manager controller 재시작 허용.
- Istio istiod CrashLoop가 관측되어 requests 변경이 필요한 경우 Platform Owner가
  현재 `gitops/apps/root/platform-istiod-app.yaml`의 requests(`100m`, `128Mi`)와
  limits(`500m`, `512Mi`), 실패 증상, 변경안과 rollback을 검토한다. 변경안의
  memory request는 128Mi 아래로 낮추지 않는다. Platform Owner 승인과
  [POL-0001의 live 예외](./0001-k8s-gitops-operations-policy.md#exceptions)가
  필요한 실행은 운영자에게 넘기고 실제 조정 결과를 별도 증거로 기록한다.

###### Approval and Review

예외 승인은 위 Exceptions의 Platform Owner 검토와 POL-0001의 live 예외 승인을 따른다.

#### Enforcement

##### Mechanisms

- endpoint와 TLS 경계 계약 검증 증적을 남긴다.
- cert-manager/Istio/Kiali 변경 후 관련 GitOps manifest와 runbook의 계약 값이 일치하는지 확인한다.

- 플랫폼 컴포넌트 버전 변경 시마다 검토한다.
- cert-manager, Istio, Kiali의 선택 이유나 WS-AD-0005의 유효한 결정이 바뀌면 같은 변경에서 검토한다.
- CA·TLS와 외부 Kiali 연결의 제품 측정 기준은
  [REQ-0004의 Secret TLS 복구](../../01.requirements/0004-current-local-gitops-platform.md#quality-scenario-secret-tls-recovery)와
  [외부 인터페이스](../../01.requirements/0004-current-local-gitops-platform.md#quality-scenario-external-interface)에
  둔다. 이 정책의 현재 설정 확인은 복구 시간이나 실제 연결 성공을 증명하지 않는다.

- **Runbook**: [`../03.runbooks/0003-platform-expansion-bootstrap-runbook.md`](../03.runbooks/0003-platform-expansion-bootstrap-runbook.md)

##### Limits

이 정책의 현재 구성 검사는 CA, TLS, 외부 Kiali 경로의 복구 시간이나 실제 연결 성공을 증명하지 않는다. 그 경로들의 측정 기준은 REQ-0004의 Secret TLS 복구와 외부 인터페이스 시나리오가 소유한다.

#### Ownership

##### Owner

- **Guide**: [로컬 GitOps 플랫폼 가이드](../01.guides/0005-local-gitops-platform.md)
- **Platform Policy**: [`./0001-k8s-gitops-operations-policy.md`](./0001-k8s-gitops-operations-policy.md)

###### Responsibilities

책임 주체는 아래 Lifecycle Traceability 표의 Control owner 열에 적혀 있다.

##### Review Triggers

변경 검토 시점은 위 Enforcement의 컴포넌트 버전 변경 및 결정 변경 항목을 따른다.

##### Lifecycle Traceability

이 정책은 istiod source와 비교한 과거 review를 promotion 승인이나 live 도입 증적으로 쓰지 않는다.

| Promoted owner | Control owner | Enforcement surface |
| --- | --- | --- |
| N/A — cert-manager, Istio, and Kiali controls derive from accepted architecture and current operations evidence, but no eligible upstream document is available to link as the promoting owner | Platform Owner for component and namespace controls | ClusterIssuer and CA-secret contract, namespace injection rules, Istio sync waves, and Kiali egress limits |
