---
title: "K3s Control Plane Repeated Crash Loop Due to Kine SQLite Transaction Failure"
version: "0.3.13"
type: "operation/incident"
status: "mitigated"
owner: "platform"
updated: "2026-12-31"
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
(PR #612, 머지 커밋 `b2c455a4`)에서 추적한다.

## 내용 계약

### 입력과 전제

입력은 2026-12-26 09:25~11:31 KST 기준 `hy-home-server` 호스트와 `k3d-hyhome`
클러스터에 대한 읽기 전용 관측 출력(`docker ps`, `docker inspect`,
`docker logs`, `journalctl -u docker`, `kubectl`, Prometheus, Alertmanager)과
운영자 승인 하에 실행된 라이브 롤아웃 및 검증 스위트(`run-all.sh`) 결과다.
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
2026-12-26 10:39~11:31 KST 사이 PR #612(`b2c455a4`) 병합과 운영자 승인
라이브 롤아웃으로 control-plane 격리(`NoSchedule` taint), Argo CD `180s`
조정, MetalLB L2 전용화(`frr-k8s` 21개 컨테이너 제거), 전 플랫폼 파드
`Burstable` 전환이 완료되었고 `run-all.sh` 6/6 및 Argo CD 22/22 `Synced/Healthy`를 확인했다. 당시 호스트 HDD에
남아 있던 `k3d-hyhome-server-0`의 데이터스토어는 2026-12-27 재구축에서 SSD
바인드 마운트(`/srv/k3d-hyhome/server-db`)로 옮겼다.

###### Event

| Field | Value |
| --- | --- |
| Severity | SEV-3 |
| Started / detected | 2026-12-24 (dockerd 재시작 기록 기준, 최초 시각 미상) / 2026-12-26T09:25+09:00 |
| Current state | `mitigated` |
| Next checkpoint | 마지막 `k3d-hyhome-server-0` 재시작, `Slow SQL` 또는 Kine 오류 뒤 72시간 판정. 현재 기준 시각은 `2026-12-30T18:12:05+09:00`이므로 `2027-01-02T18:12:05+09:00` 이후이며, 그 전에 셋 중 하나가 다시 나오면 그 시각부터 다시 잰다. |

###### Current Status

완화됨(`mitigated`) 상태다. PR #612(`b2c455a4`)가 `main`에 병합되고
`k3d-hyhome`에 인플레이스 라이브 반영(`kubectl taint` operator-approved,
Argo CD rev 2 / MetalLB rev 4 `helm upgrade` operator-approved, Argo CD
자동 동기화)되어, `server-0`가 재시작되더라도 `agent-0..2`의 핵심 플랫폼
워크로드(`traefik`, `argocd`, `argo-rollouts-dashboard`, `cert-manager-webhook`,
`metallb-controller`)가 연쇄 종료되지 않음이 실증되었다. `t1` 실측(`2026-12-27
12:04 KST`)으로 SQLite + SSD 유지를 확정했으며, 근본 해소(`resolved`)는
Remaining Work 2번 완료와 3번의 72시간 조건 확인 후 진행한다(SSD 바인드
마운트는 2026-12-27 완료). 2026-12-28 host OS 업그레이드와 Docker
패키지 교체로 `server-0`가 두 번 멈췄고 재시작 뒤에도 `Slow SQL`이 나왔다.
2026-12-29와 2026-12-30(마지막 `18:12:05`)에도 다시 나와, 72시간은 `2026-12-30T18:12:05+09:00`부터 다시 잰다.

#### Response

##### Timeline

| Timestamp | Event | Actor |
| --- | --- | --- |
| 2026-12-24 | `k3d-hyhome-server-0` 컨테이너가 `exitCode=1`로 24회 비정상 종료·재시작됨. 같은 날 `argocd-application-controller-0` OOMKilled(`exitCode=137`, `2026-12-24T22:52:01Z`)와 호스트 `airflow-triggerer` OOM이 관측됨. | dockerd, kubelet |
| 2026-12-25 | `k3d-hyhome-server-0`가 `exitCode=1`로 45회 추가 종료·재시작됨. 호스트 Prometheus 24시간 `node_load1` 최대치 `182.55`, 야간 `25~29`대 스파이크 관측. | dockerd, Prometheus |
| 2026-12-26T00:00~08:59+09:00 | `k3d-hyhome-server-0`가 약 12~15분 간격으로 18회 추가 종료(`restartCount=70 → 87`, 최근 `08:44:33`, `08:58:53 KST`). 종료 직전 `Slow SQL` 10~30초 지연(`InsertLastInsertID` 30.0s, `Compact` 29.2s)과 `level=fatal msg="Transaction commit failed: sql: transaction has already been committed or rolled back"` 로그 확인. | k3s, dockerd |
| 2026-12-26T08:52~09:12+09:00 | Alertmanager에서 `K3sContainerRestartingHourly` 경고 22건이 동시 발화(`team-notifications-slack` 라우팅). | Prometheus, Alertmanager |
| 2026-12-26T09:04+09:00 | `origin/main`에 `8ab00bb3`(`fix(k3d): keep the k3s datastore on the SSD`) 반영: 차기 생성 시 `server:0` `/var/lib/rancher/k3s/server/db`를 SSD `/srv/k3d-hyhome/server-db`로 바인드 마운트 선언. | platform |
| 2026-12-26T09:25~10:35+09:00 | `SPEC-0001` 구현(`fix/k3s-stability-and-resource-hardening`) 완료, PR #612 생성 및 Hosted CI(`673762bd`) 전원 PASS. | platform, GitHub Actions |
| 2026-12-26T10:39~11:10+09:00 | 운영자 승인 하에 PR #612 `main` 병합(`b2c455a4`), `server-0` `NoSchedule` taint 적용(operator-approved), Argo CD rev 2 / MetalLB L2-only rev 4 적용(operator-approved), 일반 워크로드 `agent-0..2` 이전 및 Argo CD 플랫폼 리소스 동기화 완료. 롤아웃 중 `server-0`가 HDD I/O 경합으로 2회 재기동(`01:58:45Z`, `02:10:55Z`)되었으나 워커 이전 워크로드는 무중단(0 restarts) 유지 확인. | operator, platform |
| 2026-12-26T11:31+09:00 | 라이브 재확인: Argo CD 22/22 `Synced/Healthy`, 비정상 파드 0개, `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh` 6/6 PASS, `K3sContainerRestartingHourly` 22건 → 13건 감소. 호스트 Swap `14Gi/15Gi`(`celeryd` 3.29GiB + `airflow` 0.77GiB) 및 `/srv/k3d-hyhome/server-db` 미마운트 확인. | agent observation |
| 2026-12-26T12:00~13:12+09:00 | 후속 보안·리소스 하드닝 병합 및 라이브 검증 완료: PR #613(`d4b47155`, `SPEC-0002`), PR #614(`f6d8369e`, `SPEC-0003`), PR #615(`d498c3e0`, 순수 GitOps 사이드카 재주입 + 부트스트랩 `PriorityClass`). `apps-resource-quota` 실사용량 `2200m/1152Mi → 700m/384Mi` 축소, 호스트 Swap `14Gi → 7.6Gi/15Gi` 완화, `k3d-hyhome-server-0` 2시간+ 연속 가동(추가 재시작 0회), `run-all.sh` 6/6 PASS 및 Argo CD 22/22 `Synced/Healthy` 확인. PR #614 동시 롤아웃(`12:36~12:43 KST`) 직후 발생한 `headlamp`/`alloy-k8s-logs`/`kube-state-metrics` 일시 재시작의 1시간 이동창 잔여분 5건 외 `12:44 KST` 이후 재시작 0건. | operator, platform |
| 2026-12-26T13:30~13:47+09:00 | PR #616(`c6a4e4f8`, `adminer` `readOnlyRootFilesystem: true` + `RUN-0001` 정본화) 병합 및 라이브 카나리 승격 완료(`https=200`, `css=200`, `apps-resource-quota` `700m/384Mi`). `k3d-hyhome-server-0` 3시간+ 연속 가동(`Slow SQL` 및 `Transaction commit failed` 0건), `K3sContainerRestartingHourly` 발화 0건(완전 해소) 확인. | operator, platform |
| 2026-12-26T13:55~15:36+09:00 | 후속 하드닝·최신화 완료 및 라이브 검증: PR #617(`b5dd78e1`, `SPEC-0002` 완료 + 모니터링 `startupProbe`), PR #618(`a3d0a811`, `SPEC-0003` 완료), PR #619~#623(`dd21c091`~`ee98a2eb`, `SPEC-0004` 완료: 워크로드 `automountServiceAccountToken: false`, `revisionHistoryLimit: 3`, `grafana/alloy:v1.22.0`, `external-secrets-webhook` `256Mi`, `argocd` rev 3 / `metallb` rev 5 operator-approved `platform-critical` 승격으로 비-`kube-system` 파드 100% `PriorityClass` 적용, `apps`/`headlamp`/`monitoring` Ingress NP 및 `apps` `AuthorizationPolicy`/`Sidecar` 라이브 반영). | operator, platform |
| 2026-12-26T18:42~18:59+09:00 | 운영자 의도 호스트/Docker 작업으로 `k3d-hyhome-server-0` 정상 종료(`ExitCode=0`, `18:59:40 KST`) 및 재기동(`18:59:45 KST`, `RestartCount=0`) 관측. 재기동 직후 `19:19 KST` 기준 4/4 노드 `Ready`, Argo CD 22/22 `Synced/Healthy`, Prometheus 발화 알림 0건, Kine compaction 정상(`52~139ms`, Slow SQL 0건) 복구 확인. 운영자 확인에 따라 의도된 재기동 주석으로만 기록하고 기존 `t1`(`2026-12-27T10:03:58+09:00`) 판정 일정을 유지한다. | operator |
| 2026-12-27T12:04+09:00 | `t1`(`10:03:58 KST`) 경과 후 라이브 실측 완료: `k3d-hyhome-server-0` `RestartCount=0`(17시간+ 연속 가동, PR #612 이후 28시간 비정상 종료 0건), 최근 28시간 `Slow SQL`/`Transaction commit failed` 0건, `state.db` `48MB`(`wal` `22MB`), `/proc/1/io` `write_bytes=633 MiB`(약 `0.85 GiB/일`). 운영자 판정으로 **SQLite + SSD(`/srv/k3d-hyhome/server-db`) 유지**를 최종 확정하고 차기 재구축 번들(`--disable=local-storage`, kubelet GC `70%/60%`)을 `k3d-cluster.yaml`에 선언했다. `SPEC-0001`은 인수·완료 정리하며, 호스트 `/srv/k3d-hyhome/server-db` 생성·재구축 및 72시간 안정성 최종 종결(`mitigated → resolved`)은 이 인시던트가 단독 추적한다. | operator, platform |
| 2026-12-27T14:58~15:21+09:00 | 운영자가 `RUN-0001` + `RUN-0011` 절차로 SSD 바인드 마운트 클러스터 재구축을 실행했다(`k3d-hyhome-server-0` `StartedAt=2026-12-27T05:58:50Z`, `rancher/k3s:v1.36.8-k3s1`, `/srv/k3d-hyhome/server-db` 마운트, `state.db` `31MB`). 15:21 KST 읽기 전용 관측: 노드 4/4 `Ready`(`v1.36.8+k3s1`), `local-path-provisioner` 부재, `BestEffort` 파드 0개, Argo CD 22/22 `Synced/Healthy`, `vault-backend` `Valid`, ExternalSecret 8/8 `SecretSynced`, 인증서 5/5 `Ready`, `run-all.sh` 6/6 PASS, 5개 HTTPS 엔드포인트 응답(`200`/`302`), Kine `Slow SQL`/`Transaction commit failed` 0건. OpenBao bootstrap 토큰 폐기와 snapshot 이동은 운영자가 완료했다고 보고했다. 72시간 무재시작 판정은 `2026-12-30T14:58+09:00` 이후다. | operator, agent observation |
| 2026-12-28T11:50~21:59+09:00 | host를 Ubuntu 24.04에서 26.04로 올리며 `k3d-hyhome-server-0`가 `11:50`에 정상 종료(`ExitCode=0`)되고 `14:28`에 다시 시작됐다. 재구축 뒤 연속 가동은 약 20시간 51분이고 그 구간의 `Slow SQL`은 0건이다. 재시작 뒤 `20:56~21:59`에 `Slow SQL` 70건(최대 30.8초)이 나왔고 `Transaction commit failed`·`level=fatal`은 0건, 비정상 종료도 0회다. 이 구간의 일부(`21:58` 전후)에 이 저장소의 로컬 QA가 같은 SSD에서 실행 중이었으나 인과는 확인하지 않았다. | operator, agent observation |
| 2026-12-28T22:12~22:40+09:00 | Docker 패키지를 26.04용(`29.10.2`)으로 교체하는 동안 `server-0`가 강제 종료(`ExitCode=137`, dockerd 로그 `Container failed to exit within 10s of signal 15 - using the force`)됐다. daemon이 다시 시작될 때 `k3d-hyhome-serverlb`가 `server-0`의 고정 주소 `10.250.0.3`을 먼저 받아 `server-0`가 `failed to set up container networking: Address already in use`로 시작하지 못했고 API와 k8s 접속이 모두 끊겼다. `22:27:14`에 `server-0`, 이어서 `serverlb`가 다시 시작됐고(실행자는 관측하지 않음), `22:40`에 노드 4/4 `Ready`, Argo CD 22/22 `Synced/Healthy`, ExternalSecret 8/8 `SecretSynced`, 5개 HTTPS 엔드포인트 응답(`200`/`302`)을 확인했다. 재시작 뒤 `22:41`까지 host I/O 대기(PSI `some`)가 90%를 넘는 동안 `Slow SQL`과 Kine 오류는 0건이나, 약 14분 구간이라 안정성의 근거로는 약하다. | operator, agent observation |
| 2026-12-28T22:55+09:00 | `22:55:12~22:55:24`에 `Slow SQL` 24건(최대 23.5초)이 다시 나왔다. `Transaction commit failed`·`level=fatal`과 `server-0` 재시작은 `23:01`까지 0건이다. 이 저장소의 commit 시각(`22:48`, `22:57`)과는 겹치지 않는다. `/proc/*/io` 누적 쓰기량은 다른 workspace의 작업이 가장 컸으나 인과는 확인하지 않았다. 72시간은 이 시각부터 다시 잰다. | agent observation |
| 2026-12-29T00:20~14:46+09:00 | `Slow SQL` 20건(최대 29.1초, 마지막 `14:38:10`)이 나왔다. `Transaction commit failed`·`level=fatal`과 `server-0` 재시작은 0건이다. `10:30:11~10:31:23`에 `agent-0..2` 컨테이너가 차례로 정상 종료(`ExitCode=0`)되고 다시 시작돼 그 노드의 파드도 재시작했으나 실행자는 확인하지 않았다. `11:08~11:25`와 `14:38~14:41`에 platform 파드가 연쇄 재시작했다. 첫 구간의 host I/O 대기(PSI `some`) 최고치는 약 91%, 둘째 구간의 `node_load1`은 6에서 61로 뛰었다. 둘째 구간의 이벤트에서 `traefik`, `argocd-repo-server`, `cert-manager-controller`, `argo-rollouts` 등이 liveness 프로브 실패로 재시작됐고, 로그에서 `argo-rollouts`(`14:38:53`)와 첫 구간의 `cert-manager-cainjector`(`11:10:17`)가 lease 갱신 시간 초과로 종료됐다. 부하를 일으킨 작업은 특정하지 못했으며, 둘째 구간은 이 저장소 세션의 조회와 겹쳤을 수 있다. | agent observation |
| 2026-12-29T15:12~15:50+09:00 | PR #661(`91723e41`)이 병합돼 `15:24`에 Argo CD 22/22 `Synced/Healthy`를 확인했다. `15:47` 전후 host가 다시 멈춰 `Slow SQL` 2건(64.3초, 2.5초, 마지막 `15:47:40`)이 나왔고 `Transaction commit failed`·`level=fatal`과 `server-0` 재시작은 0건이다. `traefik`, `cert-manager`, `adminer`, `alloy`, `kube-state-metrics`는 재시작하지 않았다. `argo-rollouts`는 갱신 제한 40초 안에 lease를 갱신하지 못해 `15:47:22`에 스스로 종료했고, PR #661 대상이 아닌 `argocd-server`, `argocd-repo-server`, `metallb-speaker` 2개, `metrics-server`, `kiali`, `kiali-operator`도 재시작했다. `15:47:41`에 여러 노드의 파드에 `NodeNotReady`가 기록됐고 `15:47:49`까지 `agent-2`와 `server-0`가 `NodeReady`로 돌아왔다. 정체 직전 페이지 캐시(약 12GB)와 여유 메모리(3~4GB)는 줄지 않았으며 정체를 일으킨 원인은 확인하지 못했다. 72시간은 `15:47:40`부터 다시 잰다. | agent observation |
| 2026-12-29T15:50~17:25+09:00 | `Slow SQL` 18건(최대 25.8초, 마지막 `16:42:18`)이 `16:07~16:11`과 `16:41~16:42`에 나왔다. `Transaction commit failed`·`level=fatal`과 `server-0` 재시작은 0건이다. `16:07` 구간에는 `argocd-repo-server`, `metallb-controller`, `metallb-speaker` 3개와 `alloy`가, `16:41` 구간에는 `argocd-repo-server`와 `metallb-speaker` 2개가 재시작했다. PR #663(`ccf265fc`, `argo-rollouts` lease 120초), PR #662(`05ce8179`, Argo Rollouts 1.11.0), PR #665(`46f52ff4`, self-heal의 카나리 비율 초기화 방지)와 PR #664(`2b3988df`, 카나리 확인)가 병합됐다. lease를 120초로 늘린 `argo-rollouts`는 `16:41` 구간에서 재시작하지 않았다. `16:07` 구간은 PR #663의 배포와 겹쳐 효과의 근거로 쓰지 않는다. 72시간은 `16:42:18`부터 다시 잰다. | operator, agent observation |
| 2026-12-29T17:10+09:00 | `00:00~17:10`의 host 지표를 분석했다. I/O 대기(PSI `some`, 1분 평균)가 55%를 넘은 구간이 21회, node-exporter 수집이 60초 넘게 끊긴 구간이 14회다. 끊긴 시작점 14회를 무작위 정상 구간 400개와 비교하면, HDD(`sdb`) flush가 초당 17회를 넘은 비율은 79%(14회 중 11회) 대 32%, `hy-home-llm-wiki*` 컨테이너의 HDD 쓰기가 초당 15회를 넘은 비율은 57%(8회) 대 26%, `mng-pg`의 쓰기가 초당 8회를 넘은 비율은 7%(1회) 대 14%다. HDD의 ext4 저널은 부팅 후 커밋 283,065회 중 283,022회가 요청에 의한 것이고 한 번에 평균 70ms(SSD 3ms)가 걸렸다. 여러 컨테이너의 동기 쓰기가 HDD 한 대에서 경합한다는 설명이 비교한 지표 중에서는 가장 유력하다. 임계값을 자료를 본 뒤 정했고 표본이 작아 원인으로 확정하지 않는다. SSD에 있는 k3s 데이터스토어가 함께 느려지는 경로는 확인하지 못했다. | agent observation |
| 2026-12-29T17:31~2026-12-30T08:09+09:00 | `Slow SQL` 17건이 `17:31:41~17:31:42`(5건, 최대 3.3초), `23:14:29~23:14:38`(7건, 최대 3.5초), `00:33:50~00:33:53`(2건, 최대 18.2초), `08:02:28~08:02:33`(3건, 최대 6.7초)에 나왔다. 마지막 3건은 이 저장소 세션의 조회 직후, 로컬 QA 시작(`08:02:36`) 전이며 인과는 확인하지 않았다. `Transaction commit failed`·`level=fatal`과 `server-0` 재시작은 0건이다. `17:31` 구간에는 프로브를 늘리기 전의 `argocd-repo-server`와 `metallb-speaker` 2개가 재시작했다. PR #667(`8d5630b4`)이 병합되고 operator가 `22:04`에 MetalLB, `22:08`에 Argo CD(3.6.7)를 Helm으로 올려 둘 다 revision 2, Argo CD 22/22 `Synced/Healthy`를 확인했다. `hy-home.docker`는 12-29 오후에 zswap과 쓰기 대기 상한을 적용하고 Alloy 위치 파일과 Firecrawl DB의 작업 로그를 줄였으며, `hy-home-llm-wiki-dev-postgres-1`은 `17:58`부터 `synchronous_commit=off`로 실행 중이다. `12-29 00:00~18:05`와 `12-29 18:05~12-30 07:59`를 같은 방법으로 비교하면 HDD(`sdb`) flush 중앙값은 초당 10.6회에서 8.1회, I/O 대기(PSI `some`, 1분 평균)가 55%를 넘은 시간은 3.9%에서 0.8%, node-exporter 수집이 60초 넘게 끊긴 횟수는 12회에서 0회다(앞 행의 14회와는 집계 방법이 달라 직접 비교하지 않는다). 앞 구간에 일부 조치(`15:28~17:58`)가 이미 들어 있고, 뒤 구간에는 `mng-pg` 재생성 직후와 Airflow 커밋 설정 시험(`21:27` 종료)이 있으며 저녁과 밤이라 시간대 차이도 섞여 있어 효과로 확정하지 않는다. 뒤 구간에서 55%를 넘은 다섯 번(`22:10`, `23:15`, `23:36`, `23:48`, `00:35`) 동안 재시작한 컨테이너는 관측되지 않았다. 72시간은 `08:02:33`부터 다시 잰다. | operator, agent observation |
| 2026-12-30T08:09~13:26+09:00 | 중간 읽기 전용 라이브 관측을 수행했다. `08:02:33` 이후 `Slow SQL` 10건(`09:03:00` 7건 최대 3.63초, `10:56:23` 3건 최대 1.31초)과 `kine.sock` keepalive/canceled 경고 18건(`09:02:56~09:03:14`)이 추가 관측되었고, `Transaction commit failed`·`level=fatal`·`server-0` 재시작은 모두 0건(`StartedAt=2026-12-28T13:27:14Z`, `RestartCount=0`)이다. `09:05` 전후 `traefik`(1회)·`kiali`(누적 15회)가 재시작되었으나 `alloy-k8s-logs`는 `08:02` 이후 재시작 0건이다. `13:26` 기준 노드 4/4 `Ready`(`v1.36.8+k3s1`), `fs.inotify.max_user_instances=1024`, Argo CD 22/22 `Synced/Healthy`, `vault-backend` `Valid`, ExternalSecret 8/8 `SecretSynced`, Certificate 5/5 `Ready`, `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh` 6/6 PASS를 확인했다. 마지막 `Slow SQL` 시각에 따라 72시간 기준은 `2026-12-30T10:56:23+09:00`부터 다시 잰다(`2027-01-02T10:56:23+09:00` 이후). | agent observation |
| 2026-12-30T08:53+09:00 | `system.slice`와 `server-0` 컨테이너에 메모리 보호(`memory.low` 3GiB)를 시험 적용했다. 재부팅하면 사라지는 설정이다. | operator |
| 2026-12-30T13:26~22:33+09:00 | `Slow SQL` 175건이 `14:36`(1건, 21.9초), `15:46~15:48`(6건, 최대 15.2초), `16:02`(2건, 최대 2.3초), `18:05~18:12`(166건, 최대 76.2초)에 나왔고 마지막은 `18:12:05`다. `kine.sock` 재시도 경고도 같은 구간들과 `15:15`에 나왔고 마지막은 `18:12:13`이다. `Transaction commit failed`·`level=fatal`과 `server-0` 재시작은 0건이다. I/O 대기(PSI `some`, 1분 평균)가 60%를 넘은 구간은 8회(`13:54`, `14:37`, `15:13`, `15:47`, `16:03`, `18:05`, `18:12`, `19:05`)다. 앞 행들의 55% 기준과 달라 횟수를 직접 비교하지 않는다. host Swap(16GB)의 여유는 `16:03`, `18:12`, `19:05` 구간에서 각각 34MB, 2MB, 349MB까지 떨어졌다. `18:16`에 `headlamp`와 `alloy-k8s-logs`가 재시작했다. Swap을 채운 것 중 하나는 tmpfs인 `/tmp`의 임시 파일 11.3GB였고, operator가 `22:33`까지 지워 3.8GB로 줄이자 Swap 여유가 0.6GB에서 7.2GB로 늘었다. 72시간은 `2026-12-30T18:12:05+09:00`부터 다시 잰다(`2027-01-02T18:12:05+09:00` 이후). | operator, agent observation |
| 2026-12-30T22:33~2026-12-31T07:38+09:00 | `/tmp`를 정리한 뒤 약 9시간 동안 I/O 대기 60% 초과 구간, `Slow SQL`, `Transaction commit failed`·`level=fatal`, 컨테이너 재시작이 모두 0건이다. 전날 같은 시간대(`22:33~07:30`)에는 I/O 대기 60% 초과가 3회였다. `07:30`까지의 8시간 55분을 전날과 비교하면 HDD 읽기는 10.0GB에서 7.1GB, 쓰기는 20.4GB에서 15.7GB, 노드 4개의 읽기 합은 4.3GB에서 3.0GB, major page fault는 40만에서 26만 회로 줄었고, Swap에서 읽어 들인 페이지는 2.5만 개에서 3.9만 개로 늘었다. 밤 하나씩의 비교이고 다른 작업량도 다르며, `08:53`에 적용한 `memory.low`가 뒤의 밤에만 들어 있어 정리의 효과로 확정하지 않는다. 정체가 잦았던 낮 시간대는 아직 다시 재지 않았다. | agent observation |
| 2026-12-30T22:50+09:00 | 2026-12-29 `00:06`부터 12-30 `19:05`까지의 정체에서 메모리 부족이 겹친 4회(12-30 `15:47`, `16:03`, `18:05`, `18:12`)를 빼고 21회(12-29 `17:10` 행의 21회와는 다른 집계)의 HDD 읽기를 컨테이너별로 합산했다. 21회 중 Swap 여유가 1GB 아래였던 것은 `19:05`(349MB)뿐이다. k3d agent 노드 3개가 15.7GB, `server-0`가 1.8GB, `istio-cni`와 Grafana가 각 1.2GB, 나머지는 각 0.7GB 이하다. major page fault는 노드마다 1.5만~1.8만 회이고 다른 서비스는 대부분 2천 회 이하였다. 노드의 실행 파일과 컨테이너 저장소는 HDD의 Docker 폴더에 있고, Swap 파일과 k3s 데이터스토어는 SSD에 있어 이 읽기는 Swap 입력이 아니다. 따라서 정체에는 두 가지 경로가 있는 것으로 추정한다. 하나는 메모리·Swap 고갈이고, 다른 하나는 메모리에서 밀려난 노드 파일을 HDD에서 다시 읽는 것이다. 둘 다 원인으로 확정하지 않았으며, 무엇이 파일을 밀어내는지와 SSD의 데이터스토어가 함께 느려지는 경로는 확인하지 못했다. 12-29 `17:10` 행의 동기 쓰기 경합은 단독 원인으로 보지 않는다. | agent observation |

###### Decisions

- PR #612(`SPEC-0001`)의 control-plane 격리, Argo CD `180s` 조정, MetalLB
  L2 전용화 및 플랫폼 파드 리소스 하드닝은 인플레이스로 선반영해 워크로드
  영향 반경을 즉시 차단한다. 결정자: operator.
- `t1`(`2026-12-27T10:03:58+09:00`) 실측 완료(`2026-12-27 12:04 KST`, 28시간
  오류 0건, 약 `0.85 GiB/일`)에 따라 k3s 데이터스토어는 **SQLite + SSD
  (`/srv/k3d-hyhome/server-db`) 유지**로 최종 확정한다. 외부 PostgreSQL Kine
  백엔드는 `POL-0001` 및 부트스트랩 순환 의존성 사유로 배제한다. 결정자: operator.
- 2026-12-29: host에 NVMe를 추가하지 않는다. HDD의 동기 쓰기를 줄이고 정체 중
  재시작을 막는 방향으로 진행한다. 결정자: operator.
- 2026-12-29: 72시간 동안 `Slow SQL` 0건이라는 종결 기준은 유지한다. HDD 동기
  쓰기를 줄인 뒤 다시 측정하고, 그 결과로 기준의 유지 여부를 검토한다. 결정자: operator.
- 2026-12-30: 프로브 미조정 4종 정책을 확정한다. `coredns`·`metrics-server`는 k3s 내장 관리 컴포넌트이므로 임의 패치 대신 업스트림 기본 프로브를 유지하고 호스트 HDD 동기 쓰기 완화로 대응한다. `kiali`·`kiali-operator`는 비핵심 관측 UI 계층이며 오퍼레이터가 하위 배포 스펙을 관리하므로 기본 프로브를 유지하고 재기동 시 자동 복구에 맡긴다. 결정자: platform.
- 2026-12-30: `server-0`의 메모리 보호(`system.slice`와 컨테이너의 `memory.low` 3GiB, 재부팅하면
  사라지는 설정)를 `08:53`부터 시험했으나 같은 날 정체와 `Slow SQL`이 계속돼 효과를 확인하지
  못했다. 12-31 `07:41`에도 적용 중이며, 영구 설정으로 만들지 않고 재부팅 때 사라지게 둔다.
  결정자: platform.
- 단일 운영자 환경이므로 incident commander, operations lead, communications
  owner, escalation owner는 모두 operator다.

##### Actions

| Action | Owner | Condition | Evidence |
| --- | --- | --- | --- |
| control-plane taint, Argo CD 180s, MetalLB L2-only, BestEffort 파드 리소스 하드닝을 `main`에 병합하고 인플레이스 라이브 반영·검증 | platform / operator | PR #612 병합(`b2c455a4`), Hosted CI PASS, `run-all.sh` 6/6 PASS | `SPEC-0001-TSK-0001` (`EVD-008`, `EVD-009`), 2026-12-26 11:31 KST `run-all.sh` PASS |
| 25시간 `k3s-db` 쓰기량 기준선(`t0 → t1`) 실측 및 데이터스토어 최종 판정(SQLite + SSD 확정) + 차기 재구축 번들(`--disable=local-storage`, kubelet GC `70%/60%`) 선언 | operator / platform | `t1` 이후 28시간 `Slow SQL`/`Transaction commit failed` 0건 및 쓰기량 실측 완료 | 2026-12-27 12:04 KST 읽기 전용 실측(`RestartCount=0`, `0.85 GiB/일`) 및 `RUN-0001` v2.4.2 |
| `k3d-hyhome-server-0`의 SQLite DB를 SSD(`/srv/k3d-hyhome/server-db`)로 바인드 마운트하는 클러스터 재구축(`RUN-0001` + `RUN-0011`) 실행 및 재구축 후 72시간 `server-0` 무재시작 확인 | operator | 재구축은 `2026-12-27` 완료. 마지막 `k3d-hyhome-server-0` 재시작, `Slow SQL` 또는 Kine 오류 뒤 72시간(현재 `2027-01-02T18:12:05+09:00` 이후)과 Remaining Work 2번의 완료를 확인한 후 `resolved` 전이 | 2026-12-27 15:21 KST 읽기 전용 관측(재구축 직후 `run-all.sh` 6/6 PASS, `RestartCount=0`, Kine 오류 0건); 2026-12-30 13:26 KST 중간 관측(`run-all.sh` 6/6 PASS, `RestartCount=0`, `Slow SQL` 추가 10건으로 기준 시각 갱신); 2026-12-31 07:38 KST 관측(`RestartCount=0`, `18:12:05` 이후 `Slow SQL`·`Transaction commit failed`·`level=fatal` 0건, `18:12:13` 이후 `kine.sock` 경고 0건) |
| `hy-home.docker` 호스트 Swap(`14Gi/15Gi`, Airflow/Celeryd 4.06GiB) 완화 및 Prometheus `K3dControlPlaneRestarting` 알림·inhibit 보강 | operator | `hy-home.docker` 측 호스트 부하 완화 및 알림 규칙 반영 | Swap: 2026-12-30 `22:33` `/tmp` 정리로 일부 완화(아래 Swap 고갈 방지 행). 알림·inhibit 보강: none |
| HDD(`sdb`) 동기 쓰기 감소: 개발·시험용 DB의 fsync 제거와 운영 DB의 커밋 방식을 데이터별로 검토 | operator | `hy-home.docker`와 `hy-home.llm-wiki`에서 결정·반영하고 flush 횟수와 수집 끊김 횟수를 전후 비교 | 2026-12-29 `hy-home.docker`에서 Alloy와 Firecrawl DB의 쓰기 감소와 host 쓰기 설정 반영, `hy-home-llm-wiki-dev-postgres-1`의 `synchronous_commit=off` 관측. 전후 비교는 Timeline의 `2026-12-29T17:31` 행. `mng-pg`는 `airflow` DB에만 `synchronous_commit=off`를 시험했으나 WAL fsync가 줄지 않아 12-29 `21:27`에 되돌림. 나머지 DB는 미결정 |
| host I/O 지연이 파드 연쇄 재시작으로 번지지 않도록 GitOps 워크로드의 liveness 프로브와 leader election 시간을 늘림(`traefik`, `cert-manager`, `argo-rollouts`, `adminer`, `alloy`, `kube-state-metrics`) | platform | PR 병합, Argo CD 동기화와 다음 I/O 지연 구간의 재시작 관측 | PR #661(`91723e41`). `15:47` 구간에서 `argo-rollouts`가 다시 종료돼 PR #663(`ccf265fc`)으로 lease를 120초로 늘림. `alloy`는 늘린 프로브로도 `16:09:33`에 재시작(`exitCode=137`)했고, 그 뒤 12-30 `18:16:28`에 다시 재시작(`exitCode=143`) |
| 부트스트랩 Helm 릴리스 `argocd`·`metallb`의 liveness 프로브를 같은 기준으로 늘림 | operator | operator-approved `helm upgrade` 2건 반영 | PR #667(`8d5630b4`). 2026-12-29 `22:04` MetalLB, `22:08` Argo CD 반영 뒤 `argocd-server`·`argocd-repo-server`·`metallb` 모두 liveness 제한 5초·12회 실패 확인, 2026-12-30 08:07까지 재시작 0건 |
| 위 두 조치에 들지 않은 `coredns`·`metrics-server`(k3s 관리)와 `kiali`·`kiali-operator`의 프로브 처리 방법 결정 | platform | 처리 방법과 결정자 기록 | 2026-12-30 결정 완료(Decisions): `coredns`·`metrics-server`는 k3s 업스트림 기본값 유지(호스트 I/O 완화로 대응), `kiali`·`kiali-operator`는 비핵심 관측 UI로서 기본 프로브 및 자동 복구 유지 |
| host Swap 고갈 방지: tmpfs인 `/tmp`의 임시 파일 정리와 `/tmp`의 SSD 이전 | operator | 72시간 판정 때까지 Swap 여유 1GB 이상 유지, 다음 계획 재부팅 때 `/tmp`를 SSD로 이전 | 2026-12-30 `22:33` 정리 완료(Swap 여유 0.6GB → 7.2GB, 12-31 `07:38` 7.6GB). SSD 이전은 미실행 |
| 노드 파일의 HDD 재읽기 감소: 노드 저장소를 SSD로 옮기고 agent를 3개에서 1개로 줄이는 방안 검토 | operator | k3s 1.37 업그레이드로 클러스터를 다시 만들 때 함께 반영하고 정체와 HDD 읽기를 전후 비교. SSD에 들어갈 크기인지는 계획할 때 확인 | none |

#### Resolution

##### Verified State

완화됨(`mitigated`) 상태다. 2026-12-27 12:04 KST 기준 `k3d-hyhome`는 노드
4/4 `Ready`, Argo CD 22/22 `Synced/Healthy`, Non-Ready 파드 0개,
`k3d-hyhome-server-0` 28시간 비정상 종료 0건·`Slow SQL`/`Transaction commit failed`
0건이며, Phase 2 업스트림 차트 4개 티어 전체와 `SPEC-0001`~`SPEC-0006` 구현이
모두 완료되었다. `t1` 데이터스토어 판정은 **SQLite + SSD(`/srv/k3d-hyhome/server-db`)
유지**로 확정되었고 SSD 재구축은 2026-12-27에 끝났다. 72시간 안정성 확인 후
`resolved` 전이 owner는 operator다. 2026-12-28 22:40 KST 관측에서
노드, Argo CD, ExternalSecret은 모두 정상이나 72시간 조건은 아직 충족되지 않았다.
2026-12-31 07:38 KST 기준 `server-0` 재시작은 0건이고 `18:12:05` 이후 `Slow SQL`도 0건이나,
72시간 조건은 아직 충족되지 않았다.

##### Remaining Work

1. (완료 2026-12-27) 호스트 `/srv/k3d-hyhome/server-db` 생성 및 `RUN-0001`·`RUN-0011`
   절차에 따른 SSD 바인드 마운트 클러스터 재구축. `--disable=local-storage`,
   kubelet GC `70%/60%`, `rancher/k3s:v1.36.8-k3s1`이 함께 적용됐다.
2. `hy-home.docker` 호스트 부하·HDD 동기 쓰기 감소·Prometheus control-plane 알림 보강
   (owner: operator, 별도 워크스페이스).
3. `2026-12-30T18:12:05+09:00`부터 `2027-01-02T18:12:05+09:00`까지 72시간 동안
   `k3d-hyhome-server-0` 재시작, `Slow SQL`, Kine 오류가 모두 0건이고 위 2번이 완료됐음을
   확인한 뒤 이 인시던트를 `mitigated → resolved`로 전이(owner: operator). 그 전에 재시작,
   `Slow SQL`이나 Kine 오류가 나오면 그 시각부터 다시 잰다.
4. Docker daemon 재시작 뒤 `serverlb`가 `server-0` 주소를 먼저 받는 문제는 다시
   날 수 있다. 복구는 [RUN-0001](../../../03.runbooks/0001-argocd-platform-bootstrap-runbook.md)의
   Troubleshooting Matrix를 따른다(owner: operator).
5. `/tmp`를 정리한 뒤의 밤(2026-12-30 `22:33`~12-31 `07:38`)에는 정체와 `Slow SQL`이 없었다.
   낮 시간대를 다시 측정하고 3번의 72시간 결과와 함께 종결 기준의 유지 여부를 검토한다
   (owner: operator).
6. (프로브 정책 2026-12-30 결정 완료: `coredns`·`metrics-server`·`kiali`·`kiali-operator` 기본 프로브 유지)
   늘린 프로브로도 `alloy`가 12-29 `16:09`와 12-30 `18:16`에 재시작했다. 종료 원인을 확인하고
   추가 조정 여부를 정한다(owner: platform).
7. 다음 계획 재부팅 때 `/tmp`를 SSD로 옮긴다. k3s 1.37 업그레이드 때 노드 저장소의 SSD 이전과
   agent 축소를 함께 검토한다. 두 작업은 `server-0`를 재시작시키므로 3번의 판정 뒤에
   한다(owner: operator).

###### Evidence Sources

- 2026-12-26 09:25~11:31 KST 읽기 전용 라이브 관측 (`docker ps/inspect/logs`,
  `kubectl`, `vmstat`, `/proc/*/status` swap 집계, Prometheus/Alertmanager API)
- PR #612(`b2c455a4`, Hosted CI `673762bd` 4/4 PASS) 및 라이브
  `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh` 6/6 PASS
- 2026-12-28 21:40~23:01 KST 읽기 전용 관측 (`docker inspect/logs/network inspect`,
  `journalctl -u docker`, `kubectl`, HTTPS 응답, `/proc/pressure/io`, `/proc/*/io`)
- 2026-12-29 14:25~15:55 KST 읽기 전용 관측 (`docker inspect/logs`, `kubectl` 이벤트와
  이전 컨테이너 로그, Prometheus의 `node_pressure_io_waiting_seconds_total`·`node_load1`)
- 2026-12-29 15:55~17:25 KST 읽기 전용 관측 (`docker logs`, `kubectl`, Prometheus의
  `node_disk_flush_requests_total`·`node_disk_writes_completed_total`·`container_fs_writes_total`·
  `node_pressure_io_waiting_seconds_total`, `/proc/fs/jbd2`)
- 2026-12-29 22:03~2026-12-30 08:09 KST 읽기 전용 관측 (`docker logs/inspect`, `kubectl`,
  `helm list`, Prometheus의 같은 지표, `hy-home.docker`의 커밋 기록)
- 2026-12-30 13:26 KST 중간 읽기 전용 관측 (`docker inspect/logs`, `kubectl`, `sysctl`,
  `CHECK_CONTROL_PLANE_ISOLATION=true CHECK_K8S_ROUTER=true bash infrastructure/verify/run-all.sh` 6/6 PASS)
- 2026-12-29 00:00~2026-12-31 07:45 KST 구간의 읽기 전용 관측 (`docker inspect/logs/info`, `kubectl`,
  `df`, `/proc/swaps`, `lsblk`, cgroup `memory.low`,
  Prometheus의 `node_pressure_io_waiting_seconds_total`·`node_memory_SwapFree_bytes`·
  `container_fs_reads_bytes_total`·`container_memory_failures_total`·`node_disk_read_bytes_total`·
  `node_disk_written_bytes_total`·`node_vmstat_pgmajfault`·`node_vmstat_pswpin`)
- 변경 추적: `SPEC-0001` / `SPEC-0001-TSK-0001`

##### Lifecycle Traceability

| Timeline or action | Evidence | Follow-up Task |
| --- | --- | --- |
| 2026-12-24~26 `k3d-hyhome-server-0` 87회 종료·Kine SQLite fatal 및 22건 알림 관측 | 2026-12-26 읽기 전용 호스트/클러스터/Alertmanager 관측 | N/A — tracked in ephemeral `SPEC-0001-TSK-0001` |
| Control-plane taint, Argo CD 180s, MetalLB L2-only, 플랫폼 파드 리소스 하드닝 병합 및 라이브 반영 | PR #612(`b2c455a4`), Hosted CI PASS, `run-all.sh` 6/6 PASS (`EVD-008`, `EVD-009`) | N/A — tracked in ephemeral `SPEC-0001-TSK-0001` |

## 적용과 확인

### 적용 방법

72시간 동안 `k3d-hyhome-server-0` 재시작, `Slow SQL`, Kine 오류가 모두 없고
Remaining Work 2번의 완료가 확인되면 이 문서의 Actions 표와 Verified State를 갱신하고 `mitigated →
resolved`로 전이한다.

### 확인 기준

근거는 호스트 `dockerd` 저널, `k3d-hyhome-server-0` 로그, 라이브
`run-all.sh` 출력과 `SPEC-0001-TSK-0001` 증적이다. 저장소 정적 PASS는 라이브
복구를 증명하지 않는다.

## 관계와 출처

### 관련 문서

| Relation | Target |
| --- | --- |
| operates | [RUN-0001](../../../03.runbooks/0001-argocd-platform-bootstrap-runbook.md) |
| cites | [POL-0001](../../../02.policies/0001-k8s-gitops-operations-policy.md) |

### 외부 근거

외부 자료는 채택하지 않았다. `hy-home.docker`의 Prometheus/Alertmanager 규칙과
`storage-write-rate.py`는 상대 저장소의 운영 도구다.
