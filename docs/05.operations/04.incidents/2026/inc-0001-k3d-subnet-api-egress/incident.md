---
title: "Argo CD Lost API Access After the K3d Rebuild"
version: "1.0.4"
type: "operation/incident"
status: "resolved"
owner: "platform"
updated: "2026-12-30"
artifact_id: "inc-2026-0001"
resolved_at: "2026-12-01T18:09:14+09:00"
---

# Incident: Argo CD Lost API Access After the K3d Rebuild

## 문서 개요

### 목적과 독자

이 기록은 2026-12-01 k3d cluster 재구축 뒤 Argo CD가 Kubernetes API에 닿지
못해 모든 Application 동기화가 실패한 사건의 사실, 대응과 남은 조치를
운영자와 검토자에게 제공한다.

### 책임과 적용 범위

이 기록은 관측된 사실, 타임라인, 대응 조치와 그 근거를 소유한다. 재구축
절차는 [RUN-0001](../../../03.runbooks/0001-argocd-platform-bootstrap-runbook.md)이,
고정 subnet의 현행 계약(`k3d-hyhome` 네트워크 `10.250.0.0/24`, MetalLB pool
`10.250.0.240`–`10.250.0.250`, Traefik LoadBalancer `10.250.0.240`)은
`infrastructure/k3d/k3d-cluster.yaml`과 PROD-ADR-0022 (K3d Network Current-State Amendment)이 소유한다.

## 내용 계약

### 입력과 전제

입력은 운영자의 재구축 실행 출력, 이 host의 Docker network 목록, Argo CD
Application 상태와 저장소 기록이다. token과 secret 값은 기록하지
않는다.

### 본문과 규칙

#### Impact

##### Affected Users

영향 범위는 로컬 플랫폼 하나다. 재구축한 cluster에서 Argo CD가 관리하는 모든
platform Application이 동기화되지 않았고, 20개 중 10개만 생성되었다. 외부
사용자 서비스는 없다.

##### Observed Scope

심각도는 SEV-3이다. 로컬 플랫폼 전체를 쓸 수 없었지만 외부 영향과 데이터
손실은 없었다. 플랫폼은 재구축 직후부터 쓸 수 없으며, 정확한 시작 시각은
기록되지 않았다.

###### Event

| Field | Value |
| --- | --- |
| Severity | SEV-3 |
| Started / detected | 2026-12-01 (bootstrap 11/11 완료 직후, 시각 미기록) / 2026-12-01 (Application 상태 점검 중) |
| Current state | `resolved` |
| Next checkpoint | N/A — closed |

###### Current Status

플랫폼은 복구되었다. 고정 subnet `10.250.0.0/24` cluster에서 bootstrap이
11/11을 마쳤고, OpenBao Kubernetes auth CA를 재등록한 뒤 ESO가 인증했으며,
2026-12-01T17:15+09:00 기준 22개 Application이 모두 Synced/Healthy다.
Istio 1.31.4와 ESO 0.17.0 live 점검도 통과했다. 채팅에 노출된 operator
token은 2026-12-01T18:00:06+09:00에 최대 수명으로 만료됐다.

#### Response

##### Timeline

| Timestamp | Event | Actor |
| --- | --- | --- |
| 2026-12-01 | bootstrap이 11/11 단계를 마쳤다. | operator |
| 2026-12-01 | Application이 `dial tcp 10.43.0.1:443: connect: connection refused`로 `Failed`였고 20개 중 10개만 생성되었다. | agent observation |
| 2026-12-01 | `k3d-hyhome` network가 `172.23.0.0/16`이었다. `172.18.0.0/16`은 hy-home.docker의 `search_net`이 쓰고 있었다. NetworkPolicy 다섯 개는 API(6443)를 `172.18.0.0/24`로만 허용했다. | agent observation |
| 2026-12-01 | 운영자가 전용 subnet 고정과 재구축을 선택하고, `10.250.0.0/24`를 hy-home.docker에 예약하기로 했다. | operator |
| 2026-12-01 | subnet 고정 변경이 병합되었다(PR #385). | agent, operator |
| 2026-12-01 | 운영자가 `k3d cluster delete hyhome`을 실행했다. `k3d-hyhome-agent-1` container가 멈추지 않아 container와 `k3d-hyhome-images` volume이 남았고, network는 삭제되었다. | operator |
| 2026-12-01T15:30+09:00 | 고정 subnet으로 bootstrap을 다시 실행했다. network는 gateway `10.250.0.1`로 생성되었으나 `k3d-hyhome-agent-2`가 대기 시한 안에 등록되지 않아 k3d가 모든 변경을 되돌렸다. 잔여물은 남지 않았다. | operator |
| 2026-12-01 | hy-home.docker가 `10.250.0.0/24` 예약을 병합했다(#1389, `efe4621e9`). 그쪽 설정에 `172.18.0.240`이나 k3d `172.18.x`를 가리키는 곳은 없다고 확인했다. | hy-home.docker owner |
| 2026-12-01 | bootstrap 재시도에서 cluster가 gateway `10.250.0.1`로 만들어졌다. `[2/11]`에서 Valkey와 두 PostgreSQL host 경로는 닿았고, OpenBao 읽기가 HTTP 403으로 거부되어 멈췄다. | operator |
| 2026-12-01T16:12+09:00 | 다음 실행에서 MetalLB Helm 설치가 speaker image pull을 기다리다 시간 초과됐다. pod가 Ready가 된 뒤 다시 실행해 revision 2로 올라갔다. | operator |
| 2026-12-01T16:22+09:00 | `k8s-bootstrap` token으로 bootstrap이 11/11을 마쳤고, 운영자가 그 token을 자기 자신으로 회수했다. | operator |
| 2026-12-01T16:32+09:00 | 22개 Application이 생기고 API에 닿았다. ESO의 `auth/kubernetes/login`은 403이었다. OpenBao가 이 cluster의 CA를 갖고 있지 않았다. | agent observation |
| 2026-12-01T16:52+09:00 | 운영자가 hy-home.docker RUN-0096 5.5로 `auth/kubernetes/config`에 새 CA를 다시 썼다. 직전 snapshot은 작업 디렉터리와 함께 지워졌다. | operator |
| 2026-12-01T17:02+09:00 | ClusterSecretStore `vault-backend`가 Valid였고 ExternalSecret 7개가 모두 동기화됐다. | agent observation |
| 2026-12-01T17:18+09:00 | 22개 Application이 Synced/Healthy였고 Istio 1.31.4와 ESO 0.17.0 live 점검이 통과했다. | agent observation |
| 2026-12-01 | 운영자가 새 OpenBao raft snapshot을 만들어 보관했다(직전 snapshot 손실 보완). | operator |
| 2026-12-01T18:00:06+09:00 | 채팅에 노출된 operator token이 최대 수명에 도달해 만료됐다. 14:00:06 KST에 OIDC role `home-admin`으로 발급됐고(lookup의 `creation_time 1796101206`, policies `default`, `hy-home-operator`), hy-home.docker 문서상 OIDC token의 최대 수명은 4시간이다. 운영자는 token 값을 알 수 없어 `revoke -self`를 하지 못했고, role 설정 읽기는 403이었다. | agent observation |

###### Decisions

- 172.18을 되찾거나 live NetworkPolicy를 직접 고치는 대신 subnet을 고정하고
  재구축한다. 결정자: operator.
- 고정 범위는 `10.250.0.0/24`이며 hy-home.docker가 예약한다. 결정자: operator.
- Incident commander, operations lead, communications owner와 escalation
  owner는 모두 operator다. 단일 운영자 환경이다.

##### Actions

| Action | Owner | Condition | Evidence |
| --- | --- | --- | --- |
| k3d subnet을 `10.250.0.0/24`로 고정하고 의존 주소를 옮긴다 | platform | `main` 병합 | PR #385 |
| hy-home.docker에 `10.250.0.0/24`를 예약한다 | hy-home.docker owner | hy-home.docker AD-0026, hy-home.docker GDE-0077 갱신 병합 | buenhyden/hy-home.docker#1389 병합(`efe4621e9`); hy-home.docker AD-0026이 hy-home.k8s#385를 참조하고, 겹치는 Compose subnet은 그쪽 가드 테스트가 막는다 |
| 이전 cluster 잔여 container와 volume을 지운다 | operator | 세 `docker ... --filter name=k3d-hyhome` 목록이 비어 있음 | 2026-12-01 15:33 KST 점검에서 비어 있음 |
| 고정 subnet으로 cluster를 만든다(시간 초과 시 RUN-0001 4단계 복구) | operator | network gateway `10.250.0.1` | 두 번째 시도의 k3d 출력; 2026-12-01T15:58+09:00 `docker network inspect k3d-hyhome`에서 subnet `10.250.0.0/24`, 노드 `.2`–`.5`, serverlb `.6` |
| `k8s-bootstrap` token으로 bootstrap을 끝낸다(hy-home.docker RUN-0096 5.6–5.7로 발급) | operator | 11/11 완료, 4개 노드 Ready | 2026-12-01T16:22+09:00 bootstrap 11/11; 노드 4개 Ready(`10.250.0.2`–`.5`) |
| OpenBao Kubernetes auth CA를 재등록한다 | operator | hy-home.docker RUN-0096 재구축 행 완료, ESO 인증 성공 | 5.5 write 성공과 `kubernetes_host` `https://192.168.0.13:6550`; store Valid, ExternalSecret 7/7(17:02 KST). 새 cluster CA SHA-256 `70:5C:…:F9:16`. 직전 snapshot은 보관되지 않았다 |
| Argo CD 수렴과 Istio 1.31.4, ESO 0.17.0 live 점검을 기록한다 | platform | 모든 Application Synced/Healthy, 점검 결과 기록 | 17:18 KST: 22/22 Synced/Healthy. Istio: istiod·CNI `1.31.4`(CNI 4/4), `apps` PeerAuthentication STRICT, adminer의 `istio-proxy` 1.31.4가 native sidecar(`restartPolicy: Always`), `apps`·`traefik` 주입과 `monitoring` 비주입, Kiali Ready, `otel-tracing` provider가 `alloy-external:4317`. ESO: controller `v0.17.0`, 세 CRD가 `v1`만 저장·제공하고 `v1beta1` 미제공, conversion `None`, ExternalSecret 7/7 Ready. trace 도착과 Kiali UI는 관측하지 않았다 |
| bootstrap token과 채팅에 노출된 operator token을 회수한다 | operator | 각 token의 `bao token lookup`이 실패하거나 최대 수명이 지남 | bootstrap token은 2026-12-01 운영자가 `revoke -self`(Success). 채팅에 노출된 operator token은 14:00:06 KST 발급, 문서상 최대 수명 4시간(hy-home.docker GDE-0085, hy-home.docker RUN-0085)이므로 18:00:06 KST에 만료. 18:09 KST 기준 만료 확인. live role 값은 읽기 권한이 없어 관측하지 못함 |
| `.env`와 `.env.example`에서 `VAULT_TOKEN`과 `VAULT_SKIP_VERIFY`를 지우고 `.env.example`은 `VAULT_ADDR` 예시만 남긴다. bootstrap은 이 두 값을 쓰지 않는다 | operator | `grep -cE -e '^VAULT_TOKEN=' -e '^VAULT_SKIP_VERIFY=' .env .env.example` 결과가 두 파일 모두 `0`(값을 출력하지 않도록 개수만 센다) | `.env.example`은 PR #389에서 정리됨. 2026-12-28 운영자가 실행한 결과 `.env:0`, `.env.example:0` |
| `.env.example`의 `172.18` 주소를 현행 계약으로 고친다 | operator | `grep -n '172\.18\.' .env.example` 결과 없음 | PR #389에서 정리됨 |
| PROD-ADR-0013, PROD-ADR-0014, PROD-ADR-0018의 현재 상태 `172.18.0.240` 문장을 고치는 보완 ADR을 쓴다 | platform | 보완 ADR 승인과 병합 | PROD-ADR-0022, 운영자가 2026-12-01 수용(PR #388) |

#### Resolution

##### Verified State

해결되었다. 2026-12-01T17:18+09:00 고정 subnet cluster에서 22개 Application이
모두 Synced/Healthy였고 ESO가 인증했다. 채팅에 노출된 operator token은
18:00:06 KST에 최대 수명으로 만료됐고, 새 OpenBao snapshot이 보관됐다. 종료
owner는 operator다. 남은 위험: token 만료는 hy-home.docker 문서의 OIDC 최대
수명(4시간)에 근거하며, live role 값은 `hy-home-operator`로 읽을 수 없어
관측하지 못했다.

##### Remaining Work

남은 일은 없다. 마지막 조치인 운영자 `.env` 확인은 2026-12-28에 끝났다. 재발
방지 분석이 필요하면 postmortem을 따로 쓴다.

###### Evidence Sources

- PROD-ADR-0022 (K3d Network Current-State Amendment)
- buenhyden/hy-home.k8s#385, buenhyden/hy-home.docker#1389
- 운영자가 공유한 `k3d cluster delete`와 bootstrap 출력(token 없음)

##### Lifecycle Traceability

| Timeline or action | Evidence | Follow-up Task |
| --- | --- | --- |
| subnet 고정과 의존 주소 이동 | PR #385 | N/A — closed; current contract: `k3d-hyhome` pinned to `10.250.0.0/24` (PROD-ADR-0022, K3d Network Current-State Amendment) |
| 재구축, CA 재등록, token 회수, `.env`/`.env.example` 정리, 보완 ADR | Actions 표 | N/A — closed; operator `.env` check completed on 2026-12-28 (Actions table) |

## 적용과 확인

### 적용 방법

모든 후속 조치(운영자 `.env` 확인 포함)가 완료되어 Actions 표에 기록되었다. 추후 재구축 시 RUN-0001 4단계를 따른다.

### 확인 기준

근거는 운영자 출력, host의 Docker 상태와 저장소 기록이다. 새 network에서의
Argo CD와 ESO 동작은 Verified State에 기록했다.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| operates | [RUN-0001](../../../03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |

### 외부 근거

외부 자료는 채택하지 않았다. hy-home.docker AD-0026, hy-home.docker GDE-0077, hy-home.docker RUN-0096은 상대 저장소의 참조다.
