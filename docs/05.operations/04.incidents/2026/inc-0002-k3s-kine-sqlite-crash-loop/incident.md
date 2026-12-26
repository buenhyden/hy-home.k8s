---
title: "K3s Control Plane Repeated Crash Loop Due to Kine SQLite Transaction Failure"
version: "0.2.0"
type: "operation/incident"
status: "investigating"
owner: "platform"
updated: "2026-12-26"
artifact_id: "inc-2026-0002"
---

# Incident: K3s Control Plane Repeated Crash Loop Due to Kine SQLite Transaction Failure

## 문서 개요

### 목적과 독자

이 기록은 2026-12-24부터 2026-12-26 사이 `k3d-hyhome-server-0` 컨트롤 플레인
컨테이너가 내장 SQLite Kine 트랜잭션 커밋 실패로 87회 반복 종료·재시작되고,
그 여파로 `K3sContainerRestartingHourly` 알림 22건이 동시 발화한 사건의
관측 사실, 타임라인, 대응과 남은 조치를 운영자와 검토자에게 제공한다.

### 책임과 적용 범위

이 기록은 관측된 사실, 타임라인, 완화 조치와 증거를 소유한다. 근본 원인
분석과 장기 재발 방지 대책은 필요 시 별도 postmortem이 소유하며, `hy-home.k8s`
안정화 및 리소스 하드닝 변경은 `SPEC-0001` 및 `SPEC-0001-TSK-0001`
(브랜치 `fix/k3s-stability-and-resource-hardening`)에서 추적한다.

## 내용 계약

### 입력과 전제

입력은 2026-12-26 09:25 KST 기준 `hy-home-server` 호스트와 `k3d-hyhome`
클러스터에 대한 읽기 전용 관측 출력(`docker ps`, `docker inspect`,
`docker logs`, `journalctl -u docker`, `kubectl`, Prometheus, Alertmanager)이다.
토큰, 자격 증명, 시크릿 값은 열람하거나 기록하지 않았다.

### 본문과 규칙

#### Impact

##### Affected Users

영향 범위는 단일 Linux 호스트(`hy-home-server`) 위 로컬 k3d 플랫폼
(`k3d-hyhome`)이다. `k3d-hyhome-server-0`가 반복 종료될 때마다 해당 노드에
함께 배치된 인그레스(`traefik`), Argo CD 서버(`argocd-server`), Argo Rollouts,
`cert-manager-webhook`, `metallb-controller` 등 핵심 파드 10종 이상이 일괄
종료(`Unknown / exitCode=255`)되었고, 에이전트 노드의 API 의존 파드들도
일시적 API 연결 거부(`10.43.0.1:443`)로 연쇄 재시작되었다. 외부 사용자
서비스와 영구 데이터 손실은 관측되지 않았다.

##### Observed Scope

심각도는 SEV-3이다. 2026-12-24부터 2026-12-26 08:59 KST까지 약 3일간
`k3d-hyhome-server-0` 컨테이너가 총 87회 비정상 종료(`exitCode=1`,
`OOMKilled=false`) 후 Docker `unless-stopped` 정책으로 자동 재시작되었다.
2026-12-26 09:25 KST 시점에는 노드 4/4 `Ready`, Argo CD Application 22/22
`Synced/Healthy`, `ExternalSecret` 8/8 `SecretSynced`로 일시 복구되어 있으나,
호스트 부하와 Kine 쓰기 경합 조건이 유지되고 있어 재발 위험이 남아 있다.

###### Event

| Field | Value |
| --- | --- |
| Severity | SEV-3 |
| Started / detected | 2026-12-24 (dockerd 재시작 기록 기준, 최초 시각 미상) / 2026-12-26T09:25+09:00 |
| Current state | `investigating` |
| Next checkpoint | 25시간 `k3s-db` 쓰기량 실측(`t1`) 완료 시점 (2026-12-27 예정) |

###### Current Status

조사 중(`investigating`)이다. 운영자가 `storage-write-rate.py collect ~/storage-rate/k3s-db t0`로
25시간 `k3s-db` 쓰기량 기준선을 측정하고 있어, 측정 오염 방지를 위해 `t1`
완료 전까지 라이브 클러스터 변경은 보류한다. 저장소 측 선행 변경(`7890a484`,
`c79d92e2`, `bb10b73e`, `ae6b95f3`)은 feature 브랜치에서 구현·정적 검증
완료되었다.

#### Response

##### Timeline

| Timestamp | Event | Actor |
| --- | --- | --- |
| 2026-12-24 | `k3d-hyhome-server-0` 컨테이너가 `exitCode=1`로 24회 비정상 종료·재시작됨. 같은 날 `argocd-application-controller-0` OOMKilled(`exitCode=137`, `2026-12-24T22:52:01Z`)와 호스트 `airflow-triggerer` OOM이 관측됨. | dockerd, kubelet |
| 2026-12-25 | `k3d-hyhome-server-0`가 `exitCode=1`로 45회 추가 종료·재시작됨. 호스트 Prometheus 24시간 `node_load1` 최대치 `182.55`, 야간 `25~29`대 스파이크 관측. | dockerd, Prometheus |
| 2026-12-26T00:00~08:59+09:00 | `k3d-hyhome-server-0`가 약 12~15분 간격으로 18회 추가 종료(`restartCount=70 → 87`, 최근 `08:44:33`, `08:58:53 KST`). 종료 직전 `Slow SQL` 10~30초 지연(`InsertLastInsertID` 30.0s, `Compact` 29.2s)과 `level=fatal msg="Transaction commit failed: sql: transaction has already been committed or rolled back"` 로그 확인. | k3s, dockerd |
| 2026-12-26T08:52~09:12+09:00 | Alertmanager에서 `K3sContainerRestartingHourly` 경고 22건이 동시 발화(`team-notifications-slack` 라우팅). | Prometheus, Alertmanager |
| 2026-12-26T09:25+09:00 | 읽기 전용 점검 수행: 호스트 64개 컨테이너 가동, `Swap 8.1Gi/15Gi` 사용, `state.db` 45MB + `state.db-wal` 42MB, `server-0` 무-taint 배치 및 Argo CD 30s reconciliation, 미사용 MetalLB `frr-k8s`(21개 컨테이너)와 BestEffort 플랫폼 파드 14종 확인. | agent observation |
| 2026-12-26T09:37+09:00 | 운영자가 25시간 `k3s-db` 쓰기량 실측(`t0`) 진행 중임을 공유. 측정 종료(`t1`) 전 라이브 변경 보류 및 저장소 선구현 방향 확정. | operator |

###### Decisions

- 25시간 `k3s-db` 쓰기량 실측(`t0 → t1`)이 끝날 때까지 라이브 클러스터 변경
  (taint 적용, Helm 업그레이드, 재구축)은 보류해 기준선 오염을 막는다.
  결정자: operator.
- 저장소 측 선행 변경으로 control-plane taint, Argo CD reconciliation 주기
  완화(`30s → 180s`), MetalLB L2 전용화(`frr-k8s` 비활성화), BestEffort
  플랫폼 파드 리소스 `requests/limits` 하드닝을 feature 브랜치에 구현·검증한다.
  결정자: operator.
- k3s 데이터스토어(SQLite 유지 vs `--cluster-init` embedded etcd)는 `t1`
  실측 결과를 확인한 뒤 최종 판정한다. 외부 PostgreSQL Kine 백엔드는
  `POL-0001`(외부 stateful 저장소 경계) 및 부트스트랩 순환 의존성 사유로
  배제한다. 결정자: operator.
- 단일 운영자 환경이므로 incident commander, operations lead, communications
  owner, escalation owner는 모두 operator다.

##### Actions

| Action | Owner | Condition | Evidence |
| --- | --- | --- | --- |
| 25시간 `k3s-db` 쓰기량 기준선(`t0 → t1`) 수집 완료 | operator | `storage-write-rate.py` 25시간 측정 완료 및 결과 공유 | none |
| control-plane taint, Argo CD 180s, MetalLB L2-only, BestEffort 파드 리소스 하드닝을 feature 브랜치에 구현·정적 검증 | platform | `SPEC-0001` 정적 검증 PASS 및 논리 커밋 완료 (`main` 미병합) | `SPEC-0001-TSK-0001` (`fix/k3s-stability-and-resource-hardening`) |
| `t1` 실측 결과를 바탕으로 SQLite 유지 vs embedded etcd(`--cluster-init`) 최종 판정 및 라이브 적용 | operator | `t1` 결과 검토, 승인된 반영 및 72시간 `k3d-hyhome-server-0` 무재시작 확인 | none |
| 호스트 CPU/Swap 부하 원인 점검 및 `hy-home.docker` Prometheus control-plane 재시작 알림·inhibit 보강 | operator | `hy-home.docker` 측 호스트 부하 완화 및 알림 규칙 반영 | none |

#### Resolution

##### Verified State

미해결(`investigating`) 상태다. 2026-12-26 09:25 KST 기준 클러스터는 일시적으로
Synced/Healthy 상태이나, `k3d-hyhome-server-0`의 Kine SQLite fatal 종료
조건과 호스트 스왑/부하 경합은 해소되지 않았다. 종료 owner는 operator이며,
남은 위험은 `t1` 측정 기간 중 `server-0` 재시작이 반복될 수 있다는 점이다.

##### Remaining Work

1. 25시간 `k3s-db` 쓰기량(`t1`) 수집 및 판정 (owner: operator, 2026-12-27 예정).
2. `SPEC-0001-TSK-0001`의 저장소 변경 검토, `t1` 이후 `main` 병합 및 라이브
   반영·72시간 안정성 확인 (owner: platform / operator).
3. `hy-home.docker` 호스트 부하(Airflow/Swap) 완화 및 control-plane 재시작
   알림 규칙 보강 (owner: operator).

###### Evidence Sources

- 2026-12-26 09:25 KST 읽기 전용 라이브 관측 (`journalctl -u docker`,
  `docker logs k3d-hyhome-server-0`, `kubectl get pods/events`, `kubectl top`,
  Prometheus `/api/v1/alerts`, Alertmanager `/api/v2/alerts`)
- 변경 추적: `SPEC-0001` / `SPEC-0001-TSK-0001` (`fix/k3s-stability-and-resource-hardening`)

##### Lifecycle Traceability

| Timeline or action | Evidence | Follow-up Task |
| --- | --- | --- |
| 2026-12-24~26 `k3d-hyhome-server-0` 87회 종료·Kine SQLite fatal 및 22건 알림 관측 | 2026-12-26 읽기 전용 호스트/클러스터/Alertmanager 관측 | N/A — tracked in ephemeral `SPEC-0001-TSK-0001` (`fix/k3s-stability-and-resource-hardening`) |
| Control-plane taint, Argo CD 180s, MetalLB L2-only, 플랫폼 파드 리소스 하드닝 선구현 | `SPEC-0001` 정적 검증 및 로컬 논리 커밋 | N/A — tracked in ephemeral `SPEC-0001-TSK-0001` (`fix/k3s-stability-and-resource-hardening`) |

## 적용과 확인

### 적용 방법

`t1` 실측 완료와 `SPEC-0001-TSK-0001`의 라이브 검증이 끝나면 이 문서의
Actions 표와 Verified State를 갱신하고 `mitigated → resolved`로 전이한다.

### 확인 기준

근거는 호스트 `dockerd` 저널, `k3d-hyhome-server-0` 로그, 클러스터 읽기 전용
관측과 `SPEC-0001` 정적 검증 결과다. 저장소 정적 PASS는 라이브 복구를
증명하지 않는다.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| operates | [RUN-0001](../../../03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |
| cites | [POL-0001](../../../02.policies/0001-k8s-gitops-operations-policy.md) |

### 외부 근거

외부 자료는 채택하지 않았다. `hy-home.docker`의 Prometheus/Alertmanager 규칙과
`storage-write-rate.py`는 상대 저장소의 운영 도구다.
