---
title: "로컬 k3d GitOps 플랫폼 아키텍처"
version: "1.2.0"
type: "workspace/architecture-description"
status: "active"
owner: "platform"
updated: "2026-12-31"
artifact_id: "WS-AD-0005"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-30"
---

# 로컬 k3d GitOps 플랫폼 아키텍처

## 내용 계약

### 본문과 규칙

#### 이해관계자와 관심사

이 문서는 `hy-home.k8s` 저장소에 현재 구현된 로컬 k3d GitOps 플랫폼(`gitops/`, `infrastructure/`, `policy/`)의 통합 기준선 아키텍처 정본이다. 이전 Stage 02 임시 제품 아키텍처(`PROD-AD-0001` Argo Rollouts, `PROD-AD-0002` Argo Notifications Slack, `PROD-AD-0003` 로컬 GitOps 플랫폼)의 지속 사실과 요구사항 추적성을 통합 승격했으며, 정확한 버전·값은 실행 소스가, 통제 정책과 실행 절차는 [Stage 05 운영 문서](../../../05.operations/README.md)가 소유한다.

- **플랫폼 엔지니어**: 클러스터 부트스트랩, GitOps 조정 경계, 외부 서비스 인터페이스, 정적 전달 보증을 관리한다.
- **운영자(Operator)**: 지원되는 클러스터 UI(Argo CD, Headlamp, Kiali, Rollouts Dashboard), Slack 알림, 런북 기반 관측으로 플랫폼을 운영한다.
- **애플리케이션 팀**: `gitops/workloads/*` 온보딩 규약(`Rollout`, `AnalysisTemplate`, `Service`, `Ingress`, `VirtualService`, 선택적 `ExternalSecret`)에 따라 워크로드를 배포한다.
- **작업 시스템 통합 개요**: [WS-AD-0001](./0001-workspace-agent-governance-platform.md).

**상위 요구사항 및 제품 결정 연계**

- **요구사항 정본**: [REQ-0001](../../../01.requirements/0001-argo-rollouts-progressive-delivery.md) (Argo Rollouts), [REQ-0002](../../../01.requirements/0002-argo-notifications-slack.md) (Argo Notifications Slack), [REQ-0004](../../../01.requirements/0004-current-local-gitops-platform.md) (로컬 GitOps 플랫폼·전달 보증).
- **개별 제품 ADR**: `docs/02.architecture/02.decisions/`의 `PROD-ADR-0001`~`PROD-ADR-0025`는 의미를 옮길 때까지만 남는다. 옮긴 이유와 거절한 선택은 [유효한 결정](#decisions-in-force)과 운영 정책에 있다(`REF-001`에 따라 본 지속 문서는 평문 ID로 인용한다).
- **운영자 진입 가이드**: [GDE-0005](../../../05.operations/01.guides/0005-local-gitops-platform.md)가 소유 지도와 정책·런북 진입점을 제공한다.

##### Lifecycle Traceability

| Upstream requirement | Quality attribute or boundary | ADR / Spec |
| --- | --- | --- |
| [REQ-0001-FR-0001](../../../01.requirements/0001-argo-rollouts-progressive-delivery.md) | 공유 Rollouts 컨트롤러·대시보드의 GitOps 설치 경계 | N/A — PROD-ADR-0005 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0001-FR-0002](../../../01.requirements/0001-argo-rollouts-progressive-delivery.md) | Traefik(PROD-ADR-0018)·cert-manager 기반 Dashboard TLS 경계 | N/A — PROD-ADR-0005 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0001-FR-0003](../../../01.requirements/0001-argo-rollouts-progressive-delivery.md) | 컨트롤러 메트릭(`argo-rollouts:8090`)의 외부 Prometheus 관측 경계 | N/A — PROD-ADR-0005 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0001-IF-0001](../../../01.requirements/0001-argo-rollouts-progressive-delivery.md) | AppProject 허용 목록 및 Argo CD `Rollout` 헬스 추적 경계 | N/A — PROD-ADR-0005 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0001-IF-0002](../../../01.requirements/0001-argo-rollouts-progressive-delivery.md) | 자동 승격 비강제 기본값 및 승인된 `AnalysisTemplate` 기반 실패 중단·롤백 경계 | N/A — PROD-ADR-0005, PROD-ADR-0020 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0001-IF-0003](../../../01.requirements/0001-argo-rollouts-progressive-delivery.md) | 전용 k8s 라우터와 클러스터 인그레스 간 Dashboard 경로 경계 | N/A — PROD-ADR-0005, PROD-ADR-0014 (Stage 02 제품 결정; REF-001 준수) |
| N/A — [REQ-0001 Acceptance criterion 01](../../../01.requirements/0001-argo-rollouts-progressive-delivery.md) remains package-owned | 컨트롤러 Deployment 가용성 운영 관측 경계 | N/A — PROD-ADR-0005 (Stage 02 제품 결정; REF-001 준수) |
| N/A — [REQ-0001 Acceptance criterion 02](../../../01.requirements/0001-argo-rollouts-progressive-delivery.md) remains package-owned | Dashboard HTTPS 응답 및 진행 상태 표시 라이브 관측 경계 | N/A — PROD-ADR-0005 (Stage 02 제품 결정; REF-001 준수) |
| N/A — [REQ-0001 Acceptance criterion 03](../../../01.requirements/0001-argo-rollouts-progressive-delivery.md) remains package-owned | Argo CD `Rollout` 헬스 조정 관측 경계 | N/A — PROD-ADR-0005 (Stage 02 제품 결정; REF-001 준수) |
| N/A — [REQ-0001 Acceptance criterion 04](../../../01.requirements/0001-argo-rollouts-progressive-delivery.md) remains package-owned | 정적 계약 게이트와 호스티드 PR 회귀 차단 경계 | N/A — PROD-ADR-0005 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0002-FR-0001](../../../01.requirements/0002-argo-notifications-slack.md) | Argo CD 릴리스 내 Notifications 컨트롤러 소유 경계 | N/A — PROD-ADR-0006 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0002-FR-0002](../../../01.requirements/0002-argo-notifications-slack.md) | OpenBao → ESO → Kubernetes Secret 단방향 Slack 자격 증명 경계 | N/A — PROD-ADR-0006, PROD-ADR-0012 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0002-FR-0003](../../../01.requirements/0002-argo-notifications-slack.md) | Argo CD 앱 트리거(`argocd-notifications-cm`)와 Rollouts 완료·중단 엔진 분리 | N/A — PROD-ADR-0006, PROD-ADR-0020 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0002-NFR-0001](../../../01.requirements/0002-argo-notifications-slack.md) | 공통 공유 채널(`slack:hy-home-alerts`) 기본 구독 정책 경계 | N/A — PROD-ADR-0006 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0002-IF-0001](../../../01.requirements/0002-argo-notifications-slack.md) | 앱별 선택적 추가 Slack 채널 애노테이션 opt-in 경계 | N/A — PROD-ADR-0006 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0002-IF-0002](../../../01.requirements/0002-argo-notifications-slack.md) | Slack·OpenBao 자격 증명 부트스트랩의 인간 승인 외부 작업 분리 | N/A — PROD-ADR-0006 (Stage 02 제품 결정; REF-001 준수) |
| N/A — [REQ-0002 Acceptance criterion 01](../../../01.requirements/0002-argo-notifications-slack.md) remains package-owned | Notifications 컨트롤러 Pod 준비 상태 관측 경계 | N/A — PROD-ADR-0006 (Stage 02 제품 결정; REF-001 준수) |
| N/A — [REQ-0002 Acceptance criterion 02](../../../01.requirements/0002-argo-notifications-slack.md) remains package-owned | `argocd-notifications-secret` ExternalSecret Ready 동기화 관측 경계 | N/A — PROD-ADR-0006 (Stage 02 제품 결정; REF-001 준수) |
| N/A — [REQ-0002 Acceptance criterion 03](../../../01.requirements/0002-argo-notifications-slack.md) remains package-owned | 동기화 실패 Slack 알림 수신 관측 경계 | N/A — PROD-ADR-0006 (Stage 02 제품 결정; REF-001 준수) |
| N/A — [REQ-0002 Acceptance criterion 04](../../../01.requirements/0002-argo-notifications-slack.md) remains package-owned | 헬스 저하 Slack 알림 수신 관측 경계 | N/A — PROD-ADR-0006 (Stage 02 제품 결정; REF-001 준수) |
| N/A — [REQ-0002 Acceptance criterion 05](../../../01.requirements/0002-argo-notifications-slack.md) remains package-owned | Rollouts 중단 Slack 알림 수신 관측 경계 | N/A — PROD-ADR-0006 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0004-FR-0001](../../../01.requirements/0004-current-local-gitops-platform.md) | 클러스터·루트 앱·플랫폼·워크로드 선언 상태 루트 소유권 | N/A — PROD-ADR-0007 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0004-FR-0002](../../../01.requirements/0004-current-local-gitops-platform.md) | App-of-Apps(`platform`)와 ApplicationSet(`apps`) 조정·권한 분리 | N/A — PROD-ADR-0001, PROD-ADR-0007 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0004-FR-0003](../../../01.requirements/0004-current-local-gitops-platform.md) | 외부 런타임과 Kubernetes Service/EndpointSlice·게이트웨이 인터페이스 분리 | N/A — PROD-ADR-0007, PROD-ADR-0015, PROD-ADR-0016 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0004-FR-0004](../../../01.requirements/0004-current-local-gitops-platform.md) | 현행 지원 UI(Headlamp 등)와 제거된 UI 이력 분리 | N/A — PROD-ADR-0007 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0004-FR-0005](../../../01.requirements/0004-current-local-gitops-platform.md) | 변경 범위 내 표면 분류(changed/unchanged/DEFER) 소유권 | N/A — 과거 Spec 0047 철회; 일반 변경 기록은 Stage 03 Task가 소유 |
| [REQ-0004-FR-0006](../../../01.requirements/0004-current-local-gitops-platform.md) | 재개·복구 변경의 의미 소유자 기준 채택 및 임시 식별자 배제 | N/A — 과거 Spec 0047 철회; 일반 변경 기록은 Stage 03 Task가 소유 |
| [REQ-0004-FR-0007](../../../01.requirements/0004-current-local-gitops-platform.md) | 단일 영향 경로 소유자와 GitHub 라벨·CODEOWNERS 프로젝션 정합성 | N/A — `scripts/validation/repository/quality.py`의 라벨·CODEOWNERS 정합성 검사 소유 |
| [REQ-0004-FR-0008](../../../01.requirements/0004-current-local-gitops-platform.md) | 대상별 검증 깊이·도구·폴백·레인 구분 및 선택형 테스트 클러스터 경계 | N/A — `scripts/validation/platform/assurance.py` 및 `WS-ENV-0003` 소유 |
| [REQ-0004-FR-0010](../../../01.requirements/0004-current-local-gitops-platform.md) | 인그레스·리소스 종류·GitOps·정책·시크릿 동기화 fail-closed 검증 | N/A — PROD-ADR-0014, PROD-ADR-0018 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0004-FR-0011](../../../01.requirements/0004-current-local-gitops-platform.md) | 패키지 단위 검토·검증·롤백 순서 및 통합 증명 경계 | N/A — 과거 Spec 0051 철회; 일반 전달은 Stage 03 Plan/Task가 소유 |
| [REQ-0004-FR-0012](../../../01.requirements/0004-current-local-gitops-platform.md) | 실행 소스·검토된 잠금 파일 직접 버전 확인 | N/A — PROD-ADR-0010, PROD-ADR-0025 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0004-FR-0013](../../../01.requirements/0004-current-local-gitops-platform.md) | 저장소 자체 `targetRevision: main`과 외부 릴리스 버전 고정 분리 | N/A — PROD-ADR-0010 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0004-FR-0014](../../../01.requirements/0004-current-local-gitops-platform.md) | 정적 검증 워크로드에 비례한 네임스페이스 Pod Security 적용 | N/A — PROD-ADR-0009 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0004-NFR-0001](../../../01.requirements/0004-current-local-gitops-platform.md) | 인증서·인그레스·메시·관측 UI·점진적 배포·알림·모니터링·외부 시크릿 통합 범위 | N/A — PROD-ADR-0007 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0004-NFR-0002](../../../01.requirements/0004-current-local-gitops-platform.md) | Git·문서·로그 시크릿 비노출 신뢰 경계 | N/A — PROD-ADR-0007, PROD-ADR-0012 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0004-NFR-0003](../../../01.requirements/0004-current-local-gitops-platform.md) | 무검증 일괄 다이제스트 전환 금지 및 후속 provenance 트리거 경계 | N/A — PROD-ADR-0008 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0004-NFR-0004](../../../01.requirements/0004-current-local-gitops-platform.md) | 고정된 플랫폼 컴포넌트의 업스트림 지원 버전 유지 | N/A — PROD-ADR-0019, PROD-ADR-0025 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0004-IF-0001](../../../01.requirements/0004-current-local-gitops-platform.md) | 현행 계약과 삭제·아카이브 문서 간 권위 경계 | N/A — PROD-ADR-0007 (Stage 02 제품 결정; REF-001 준수) |
| [REQ-0004-IF-0002](../../../01.requirements/0004-current-local-gitops-platform.md) | 서버 A Docker LLM Wiki 수집기용 읽기 전용 지식 소스 계약(K8s 미배포) | N/A — PROD-ADR-0007 (Stage 02 제품 결정; REF-001 준수) |
| N/A — [REQ-0004 Acceptance criterion 01](../../../01.requirements/0004-current-local-gitops-platform.md) remains package-owned | 플랫폼 정적 계약 검증 근거 | N/A — PROD-ADR-0007 (Stage 02 제품 결정; REF-001 준수) |
| N/A — [REQ-0004 Acceptance criterion 02](../../../01.requirements/0004-current-local-gitops-platform.md) remains package-owned | 루트·플랫폼·워크로드 GitOps 구조 검증 근거 | N/A — PROD-ADR-0007 (Stage 02 제품 결정; REF-001 준수) |
| N/A — [REQ-0004 Acceptance criterion 03](../../../01.requirements/0004-current-local-gitops-platform.md) remains package-owned | 추적된 Kubernetes 매니페스트 문법 검증 근거 | N/A — PROD-ADR-0007 (Stage 02 제품 결정; REF-001 준수) |
| N/A — [REQ-0004 Acceptance criterion 04](../../../01.requirements/0004-current-local-gitops-platform.md) remains package-owned | 현행 소유자 링크 정합성 검증 근거 | N/A — PROD-ADR-0007 (Stage 02 제품 결정; REF-001 준수) |
| N/A — [REQ-0004 Acceptance criterion 05](../../../01.requirements/0004-current-local-gitops-platform.md) remains package-owned | 6개 로컬 제품 품질 시나리오의 정적·라이브 경계 검토 | N/A — PROD-ADR-0007 (Stage 02 제품 결정; REF-001 준수) |
| N/A — [REQ-0004 Acceptance criterion 06](../../../01.requirements/0004-current-local-gitops-platform.md) remains package-owned | Wiki 읽기 전용 계약의 커밋·블롭 바인딩 및 K8s 미배포 확인 | N/A — PROD-ADR-0007 (Stage 02 제품 결정; REF-001 준수) |

#### 제어 평면 및 시스템 경계

로컬 플랫폼은 단일 Linux 서버의 네이티브 Docker Engine 위 k3d 클러스터(`hyhome`: `servers: 1`, `agents: 3`, PROD-ADR-0013)에서 동작한다. 상태 저장소(OpenBao, 관리용 Valkey, Prometheus, Grafana, Loki, Tempo, Alloy OTLP 게이트웨이)는 동일 호스트의 외부 `hy-home.docker` 워크스페이스가 소유하며, 본 저장소는 클러스터 내부 매니페스트와 명시적 인터페이스 계약만 선언한다(PROD-ADR-0015, PROD-ADR-0016).

```mermaid
flowchart LR
  P1["P1 Operator<br/>[운영자]"]
  P2["P2 Browser user<br/>[브라우저 사용자]"]
  S1["S1 Local GitOps platform<br/>[k3d 클러스터 hyhome]"]
  E1["E1 GitHub repository<br/>buenhyden/hy-home.k8s"]
  E2["E2 Upstream chart &<br/>image registries"]
  E3["E3 hy-home.docker services<br/>OpenBao, Valkey, Prometheus,<br/>Grafana, Loki, Tempo, Alloy gateway"]
  E4["E4 Slack<br/>(hy-home-alerts)"]
  P1 -->|"검토된 PR로 선언 상태 변경"| E1
  P1 -->|"infrastructure/bootstrap-local.sh"| S1
  P2 -->|"*.hy-k8s.home.arpa (HTTPS)"| S1
  S1 -->|"main pull 및 GitOps 조정"| E1
  S1 -->|"고정 버전 차트·이미지 pull"| E2
  S1 -->|"시크릿·캐시·메트릭/트레이스/로그 연동"| E3
  S1 -->|"배포·동기화·헬스·Rollouts 알림"| E4
```

| Architecture ID | Constraint | Affected Components |
| --- | --- | --- |
| K8S-ARCH-001 | 플랫폼 조정(`platform` AppProject, `gitops/apps/root/`)과 사용자 워크로드(`apps` AppProject, `gitops/workloads/*` ApplicationSet)의 권한·목적지를 엄격히 분리한다 (PROD-ADR-0001). | `gitops/clusters/local/`, `gitops/apps/root/`, `gitops/workloads/` |
| K8S-ARCH-002 | 상태 저장 데이터 계층과 시크릿 원본은 외부 `hy-home.docker`에 유지하며, Git에는 시크릿 값·토큰·개인키를 절대 기록하지 않는다 (PROD-ADR-0012, PROD-ADR-0015, PROD-ADR-0017). | `gitops/platform/eso/`, `gitops/platform/external-services/`, `scripts/check-secret-handling.sh` |
| K8S-ARCH-003 | 브라우저 진입은 전용 k8s 라우터(`192.168.0.14:80/443` → Traefik NodePort `30080/30443`, MetalLB `10.250.0.240`, `<name>.hy-k8s.home.arpa`)로 격리하며 외부 Traefik에 k8s 경로를 두지 않는다 (PROD-ADR-0014, PROD-ADR-0018). | `infrastructure/k3d/k3d-cluster.yaml`, `infrastructure/ipaddresspool.yaml`, `gitops/apps/root/platform-traefik-app.yaml`, `gitops/platform/ingress-routes/` |
| K8S-ARCH-004 | Pod Security Admission은 `apps`·`traefik`은 라이브 확인, Helm 네임스페이스 4개는 server-side dry-run, `monitoring`·`platform`은 매니페스트 근거로 검증해 이 8개 네임스페이스에 `restricted`를 강제하고, `argocd`(부트스트랩 자가 잠금 방지)는 `audit`/`warn`, `istio-system`은 `privileged`를 유지한다 (PROD-ADR-0009). | `gitops/platform/namespaces/`, `gitops/platform/network-policies/` |
| K8S-ARCH-005 | 정적 선언·렌더·스키마·참조 검증 결과(`scripts/validation/platform/assurance.py`)는 라이브 클러스터 조정이나 외부 서비스 가용성을 증명하지 않으며, 로컬 검사의 Helm 생성 출력과 라이브 관측은 명시적 `DEFER`로 구분한다. | `scripts/validation/platform/`, `docs/05.operations/` |

#### 구성 요소와 인터페이스

클러스터 내부는 10개의 C4 컨테이너(`C1`~`C10`)로 구성된다. Argo CD(`C1`)가 나머지 모든 컨테이너의 매니페스트를 조정하고 Slack(`E4`)으로 앱 이벤트를 전송하며, Rollouts(`C7`)는 자체 알림 엔진으로 완료·중단 이벤트를 `E4`에 전송한다.

```mermaid
flowchart LR
  P2["P2 Browser user"]
  E1["E1 GitHub"]
  E3["E3 hy-home.docker"]
  E4["E4 Slack"]
  subgraph S1["S1 Local GitOps platform (k3d hyhome)"]
    C1["C1 Argo CD<br/>(argocd)"]
    C2["C2 Traefik<br/>(traefik)"]
    C3["C3 cert-manager<br/>(cert-manager)"]
    C4["C4 External Secrets Operator<br/>(external-secrets)"]
    C5["C5 Istio istiod & CNI<br/>(istio-system)"]
    C6["C6 Kiali<br/>(istio-system)"]
    C7["C7 Argo Rollouts<br/>(argo-rollouts)"]
    C8["C8 Headlamp<br/>(headlamp)"]
    C9["C9 Alloy & kube-state-metrics<br/>(monitoring)"]
    C10["C10 Workloads<br/>(apps: adminer)"]
  end
  C1 -->|"desired state pull"| E1
  C1 -->|"Valkey 캐시"| E3
  C1 -->|"앱 알림"| E4
  P2 -->|"HTTPS"| C2
  C2 -->|"호스트 라우팅"| C1
  C2 -->|"호스트 라우팅"| C6
  C2 -->|"호스트 라우팅"| C7
  C2 -->|"호스트 라우팅"| C8
  C2 -->|"호스트 라우팅"| C10
  C3 -->|"mkcert-ca-issuer TLS"| C2
  C4 -->|"OpenBao 시크릿 동기화"| E3
  C5 -->|"사이드카 주입 (traefik, apps)"| C10
  C6 -->|"Prometheus/Grafana/Tempo 질의"| E3
  C7 -->|"분석 메트릭 질의"| E3
  C7 -->|"카나리 가중치 제어"| C10
  C7 -->|"완료·중단 알림"| E4
  C9 -->|"메트릭 remote-write · OTLP(4322)"| E3
  C10 -->|"사이드카 OTLP 트레이스"| C9
```

**컨테이너 및 선언 소스 지도**

| ID | 요소 | 핵심 책임 | 네임스페이스 | 실행 소스 |
| --- | --- | --- | --- | --- |
| `C1` | Argo CD (+ Notifications) | 루트 앱(`gitops/apps/root`), 플랫폼 앱, 워크로드 ApplicationSet(`gitops/workloads/*`) 조정 및 앱 Slack 알림(`argocd-notifications-cm`). 자체 Ingress TLS(`argocd-local-tls`)는 부트스트랩 주입 | `argocd` | [Helm values](../../../../infrastructure/argocd/values-local.yaml), [클러스터 선언](../../../../gitops/clusters/local/), [Argo CD 설정](../../../../gitops/platform/argocd/) |
| `C2` | Traefik | `<name>.hy-k8s.home.arpa` TLS 1.2+ 종단(HSTS·보안 헤더), 호스트 라우팅 및 apex 301 리다이렉트; Istio 사이드카 포함 | `traefik` | [Traefik Application](../../../../gitops/apps/root/platform-traefik-app.yaml), [Ingress 경로](../../../../gitops/platform/ingress-routes/) |
| `C3` | cert-manager | 부트스트랩된 mkcert 루트 CA 기반 `mkcert-ca-issuer`로 Headlamp·Kiali·Rollouts·Adminer·apex Ingress TLS 발급 (PROD-ADR-0002) | `cert-manager` | [cert-manager](../../../../gitops/platform/cert-manager/) |
| `C4` | External Secrets Operator | `vault-backend` ClusterSecretStore(Vault API 프로바이더)로 외부 OpenBao 시크릿 단방향 동기화 (PROD-ADR-0012) | `external-secrets` | [ESO 설정](../../../../gitops/platform/eso/) |
| `C5` | Istio `istiod` & CNI | `traefik`·`apps` 메시 제어 평면, GA `v1` 워크로드 보안(`AuthorizationPolicy`, `PeerAuthentication`, `Sidecar/default`), 트레이스 프로바이더 `alloy-k8s-otlp.monitoring:4317` (PROD-ADR-0003, PROD-ADR-0019, PROD-ADR-0023) | `istio-system` | [istiod Application](../../../../gitops/apps/root/platform-istiod-app.yaml) |
| `C6` | Kiali | 외부 Prometheus·Grafana·Tempo를 연동하는 메시 관측 UI (PROD-ADR-0004, PROD-ADR-0011) | `istio-system` | [Kiali Application](../../../../gitops/apps/root/platform-kiali-app.yaml), [Kiali 설정](../../../../gitops/platform/kiali/) |
| `C7` | Argo Rollouts | Istio 가중치·외부 Prometheus `AnalysisTemplate` 기반 카나리 점진적 배포(자동 승격 비강제), 자체 알림 엔진(`on-rollout-completed`/`on-rollout-aborted`, `argo-rollouts-notification-secret`) 및 Dashboard(`rollouts.hy-k8s.home.arpa`) (PROD-ADR-0005, PROD-ADR-0020) | `argo-rollouts` | [Rollouts Application](../../../../gitops/apps/root/platform-rollouts-app.yaml), [Rollouts 알림 ExternalSecret](../../../../gitops/platform/eso/rollouts-notification-secret.yaml) |
| `C8` | Headlamp | 현행 지원 클러스터 관리 UI | `headlamp` | [Headlamp 설정](../../../../gitops/platform/headlamp/) |
| `C9` | Alloy & `kube-state-metrics` | 클러스터 메트릭(Argo CD 5개 컴포넌트·Rollouts 포함)·로그·사이드카 트레이스 수집, 외부 Prometheus remote-write 및 인증 OTLP/HTTP(`alloy-external:4322`) 전송 (PROD-ADR-0023) | `monitoring` | [모니터링 설정](../../../../gitops/platform/monitoring/) |
| `C10` | Workloads (`adminer`) | `apps` ApplicationSet이 자동 온보딩하는 워크로드(고정 이미지 `Rollout`, `AnalysisTemplate`, `VirtualService`, `DestinationRule`, `Ingress`) | `apps` | [워크로드 선언](../../../../gitops/workloads/) |

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| Git 선언 상태 조정 | GitHub `main` (`gitops/`) | Argo CD (`C1`) | [루트 Application](../../../../gitops/clusters/local/root-application.yaml), [POL-0001](../../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md) | Fetch·렌더·AppProject 허용 목록 거부 시 조정이 중단되며, Git에서 원인을 수리한다. |
| `vault-backend` → 외부 OpenBao (`https://openbao.hy.home.arpa`) | 외부 OpenBao KV v2 | ESO (`C4`) → 각 네임스페이스 Secret (`argocd-notifications-secret`, `argo-rollouts-notification-secret`, `prometheus-api-auth`, OTLP 토큰) | [ESO 설정](../../../../gitops/platform/eso/), [RUN-0002](../../../05.operations/03.runbooks/0002-argocd-eso-vault-recovery-runbook.md) | DNS·CA·인증·경로 오류 시 동기화가 중단되며, 평문 폴백 없이 승인된 경로를 복구한다. |
| `Service`/`EndpointSlice` `valkey-external:6379` | 호스트 관리용 Valkey (`192.168.0.13:26379`) | Argo CD (`C1`) | [외부 서비스 선언](../../../../gitops/platform/external-services/) (PROD-ADR-0017) | 엔드포인트·인증 장애 시 Argo CD 캐시가 저하되며, 외부 런타임 복구는 외부 소유자에 에스컬레이션한다. PostgreSQL·개발 Valkey K8s 경로는 미개설 상태를 유지한다. |
| Rollouts 분석 질의 (`https://prometheus.hy.home.arpa`) & Dashboard (`rollouts.hy-k8s.home.arpa`) | 외부 Prometheus / Rollouts Dashboard (`C7`) | `AnalysisTemplate` / 브라우저 사용자 | [참조 AnalysisTemplate](../../../../gitops/workloads/adminer/analysis-template.yaml), [RUN-0004](../../../05.operations/03.runbooks/0004-rollouts-notifications-headlamp-runbook.md) | 전송·TLS·자격 증명·질의 오류는 통과로 간주하지 않으며, 실패한 안정성 측정은 선언된 중단·롤백 경로를 따른다. |
| 알림 경로 (`argocd-notifications-cm` + Rollouts 차트 알림) | Argo CD (`C1`) & Rollouts (`C7`) | Slack 공유 채널(`slack:hy-home-alerts`) 및 선택적 앱별 애노테이션 채널 | [Notifications ConfigMap](../../../../gitops/platform/argocd/argocd-notifications-cm.yaml), [Rollouts Application](../../../../gitops/apps/root/platform-rollouts-app.yaml), [POL-0003](../../../05.operations/02.policies/0003-rollouts-notifications-headlamp-policy.md) | 템플릿·트리거·토큰·채널 권한 오류 시 미수신 상태가 되며, OpenBao → ExternalSecret → 해당 컨트롤러 로그 순서로 점검한다. |
| 텔레메트리 수집·전송 (`alloy-k8s-otlp:4317`, `alloy-external:4322`, 외부 Prometheus) | `C1`·`C7`·`C9`·`C10` | 외부 Prometheus·Tempo·Loki (`hy-home.docker`) | [모니터링 설정](../../../../gitops/platform/monitoring/), [POL-0004](../../../05.operations/02.policies/0004-observability-platform-operations-policy.md), [RUN-0007](../../../05.operations/03.runbooks/0007-k8s-observability-runbook.md) | 스크랩·remote-write·OTLP 토큰 오류 시 텔레메트리가 누락되며, 미수신 메트릭을 정상 상태로 간주하지 않는다(Loki 직접 푸시 없음). |
| LLM Wiki 읽기 전용 지식 소스 | 고정 `main` 커밋의 추적 파일(허용 목록) | 서버 A(`192.168.0.13`) Docker LLM Wiki 수집기 (K8s 미배포) | [REQ-0004-IF-0002](../../../01.requirements/0004-current-local-gitops-platform.md) | 읽기는 Kubernetes 객체를 생성하지 않으며, 미관측 런타임 상태를 실행 중으로 보고하지 않는다. |

#### 실행·수명주기 관점

**배포 토폴로지 매핑**

| 배포 노드 | 호스팅 구성요소 및 네트워크 경계 | 선언 소스 |
| --- | --- | --- |
| Linux 호스트 (네이티브 Docker Engine) | k3d 노드 컨테이너(`servers: 1`, `agents: 3`)와 serverlb; API `192.168.0.13:6550`, 브라우저 진입 `192.168.0.14:80/443` | [k3d 설정](../../../../infrastructure/k3d/k3d-cluster.yaml) (PROD-ADR-0013) |
| k3d 클러스터 `hyhome` | `C1`~`C10` (10개 네임스페이스 egress + 8개 명시적 ingress NetworkPolicy, 7개 네임스페이스 `LimitRange`/`ResourceQuota`, 클러스터 `PriorityClass`) | [네임스페이스](../../../../gitops/platform/namespaces/), [네트워크 정책](../../../../gitops/platform/network-policies/) |
| k3d serverlb → Traefik | NodePort `30080/30443` 포워딩; MetalLB가 `traefik/traefik` Service에 `10.250.0.240` 할당 | [MetalLB 풀](../../../../infrastructure/ipaddresspool.yaml), [Traefik Application](../../../../gitops/apps/root/platform-traefik-app.yaml) |
| CoreDNS 커스텀 호스트 매핑 | `openbao`, `prometheus`, `grafana` (`*.hy.home.arpa`)를 `192.168.0.13`으로 해석 | [CoreDNS 커스텀](../../../../infrastructure/coredns-custom.yaml) (PROD-ADR-0016) |
| 동일 호스트 `hy-home.docker` 워크스페이스 | `E3`: OpenBao, 관리용 Valkey, Prometheus, Grafana, Loki, Tempo, 인증 Alloy OTLP 게이트웨이 | [외부 서비스 선언](../../../../gitops/platform/external-services/) |

**클러스터 리소스 연결망**

아래 도식은 현재 유일한 워크로드인 `adminer`의 요청 경로와 스토리지·시크릿 연결을 보여 준다. 저장소에는 PVC가 없다. 워크로드는 크기를 제한한 `emptyDir`만 쓰고, 지속 데이터는 외부 `hy-home.docker`가 소유한다. `adminer` 전용 ConfigMap도 없다. `Ingress`와 `VirtualService`는 Traefik과 사이드카가 읽는 라우팅 설정이며, 화살표는 그 설정을 거친 요청 순서다. 시크릿은 Pod가 아니라 Argo Rollouts의 카나리 분석이 읽는다. 공용 `adminer` Service, `adminer-tls`, mTLS와 `AuthorizationPolicy`는 생략했다.

<!-- DIAGRAM:START id="platform-resource-topology" type="architecture"
mermaid:
flowchart LR
  USER["브라우저"]
  LB["k3d serverlb<br/>호스트 진입점"]
  TRAEFIK["Traefik<br/>Ingress · TLS 종단"]
  VS["VirtualService<br/>Istio 라우팅"]
  SVC["Service<br/>stable · canary"]
  POD["adminer Rollout<br/>Pod"]
  VOL["emptyDir<br/>webroot · tmp"]
  SECRET["ExternalSecret<br/>외부 OpenBao 원본"]
  CTRL["Argo Rollouts<br/>카나리 분석"]
  USER ==>|"HTTPS"| LB
  LB ==>|"NodePort"| TRAEFIK
  TRAEFIK ==>|"mesh host"| VS
  VS ==>|"가중치"| SVC
  SVC ==>|"8080"| POD
  POD ==>|"마운트"| VOL
  SECRET -.->|"인증"| CTRL
  CTRL -.->|"승격 · 중단 제어"| POD
-->
![adminer 요청이 브라우저에서 k3d serverlb, Traefik, VirtualService, Service를 거쳐 Rollout의 Pod와 emptyDir에 닿고, 외부 OpenBao에서 온 인증 시크릿은 Argo Rollouts가 읽어 카나리의 승격과 중단을 제어하는 연결망](./assets/platform-resource-topology.svg)
<!-- DIAGRAM:END -->

**매니페스트 변경과 배포 루프**

이 저장소는 이미지를 빌드하지 않는다. 워크로드는 공개 이미지의 태그를 매니페스트에 고정하므로, 이미지 변경도 매니페스트 변경으로 시작한다. 카나리는 `Rollout`의 Pod 템플릿이 바뀔 때만 돌고 플랫폼 구성 요소는 Argo CD 동기화에서 끝난다. Argo CD와 MetalLB 자체는 이 루프 밖의 부트스트랩 Helm 릴리스다.

<!-- DIAGRAM:START id="platform-gitops-delivery-loop" type="cycle"
mermaid:
flowchart LR
  CHANGE["매니페스트 변경<br/>이미지 태그 고정"]
  PR["PR 리뷰<br/>필수 검사 2개"]
  MAIN["main 병합"]
  ARGO["Argo CD<br/>자동 동기화"]
  CANARY["Argo Rollouts<br/>20%에서 분석"]
  ANALYSIS["Prometheus 분석<br/>컨테이너 재시작"]
  RESULT["통과 시 60 · 100%<br/>실패 시 중단"]
  NOTIFY["Slack 알림<br/>운영자 확인"]
  CHANGE ==> PR
  PR ==>|"승인"| MAIN
  MAIN ==>|"감지"| ARGO
  ARGO -.->|"selfHeal"| ARGO
  ARGO ==>|"템플릿 변경"| CANARY
  CANARY ==> ANALYSIS
  ANALYSIS ==>|"판정"| RESULT
  RESULT ==> NOTIFY
  NOTIFY ==>|"다음 변경"| CHANGE
-->
![매니페스트 변경이 PR 리뷰와 필수 검사 2개, 승인된 main 병합, Argo CD 동기화를 거쳐 20% 카나리에서 분석되고, 통과하면 60%와 100%로 진행하고 실패하면 중단된 뒤 Slack 알림을 거쳐 다음 변경으로 돌아오는 배포 루프](./assets/platform-gitops-delivery-loop.svg)
<!-- DIAGRAM:END -->

<a id="diagram-maintenance"></a>

**도식 관리**

- 요청 경로, Service, 볼륨, 시크릿 연결, 병합 조건, 카나리 단계, 동기화 방식이 바뀌면 같은 PR에서 위 두 도식을 함께 고친다. 도식에 나타나지 않는 값만 바뀌면 고치지 않는다.
- 원본, SVG, 대체 텍스트를 관리하는 공통 규칙은 [문서 작성 정책의 `AUTHOR-R024`](../../03.process/0002-document-authoring.md#diagrams)가 소유한다.

**전달 보증 및 검증 계층**

- **정적 검증**: `scripts/validate-gitops-structure.sh`, `scripts/validate-infrastructure-contracts.sh`, `scripts/validate-policy-gates.sh`, `scripts/validate-vault-eso-contracts.py`, `scripts/check-secret-handling.sh`, 그리고 오프라인 Kustomize 렌더·내장 JSON 스키마·Ingress/AppProject 참조 무결성을 검사하는 [platform assurance](../../../../scripts/validation/platform/assurance.py)([스키마 매니페스트](../../../../scripts/validation/platform/schemas/manifest.json))가 로컬과 PR `style-pr`에서 fail-closed로 동작한다.
- **구현된 정적 경계**: 커스텀 리소스 16종(`KNOWN_CR`)의 오프라인 스키마, `.github/labeler.yml`·`CODEOWNERS`의 필수 항목과 중복 지정, 영역 라벨이 없거나 둘 이상인 추적 파일(의도된 `infrastructure/verify/` 제외), 추적 파일과 맞지 않는 영역 라벨 경로, 추적 파일과 맞지 않거나 뒤 규칙에 완전히 가려진 `CODEOWNERS` 규칙 검사(`REQ-0004-FR-0007`; 영역 라벨은 파일이나 `디렉터리/**`의 목록 하나, `CODEOWNERS`는 `*`나 루트부터의 경로만 허용).
- **호스티드 전용 경계**: 외부 Helm 차트의 렌더 결과는 차트나 `platform` AppProject를 바꾸는 PR의 `style-pr`이 `scripts/render-platform-chart-kinds.sh`로 확인한다. 차트 저장소가 응답하지 않으면 실패하며, 로컬 오프라인 검사에서는 `DEFER`로 남는다.
- **`DEFER` 경계**: 선택형 테스트 클러스터(`WS-ENV-0003`)의 원격 차트·CRD 의존 Application 14개, 시크릿·TLS 복구 시간과 단일 호스트 복구 시간의 실측, GitOps 재현성의 라이브 조정 관측. 외부 인터페이스, 워크로드 온보딩, 관측성의 측정 표본은 `RUN-0001`, `RUN-0004`, `RUN-0006`의 관측 기록이 소유한다.
- **운영 절차·복구**: 부트스트랩([RUN-0001](../../../05.operations/03.runbooks/0001-argocd-platform-bootstrap-runbook.md)), ESO/OpenBao 복구([RUN-0002](../../../05.operations/03.runbooks/0002-argocd-eso-vault-recovery-runbook.md)), 확장 부트스트랩([RUN-0003](../../../05.operations/03.runbooks/0003-platform-expansion-bootstrap-runbook.md)), Rollouts·알림·Headlamp([RUN-0004](../../../05.operations/03.runbooks/0004-rollouts-notifications-headlamp-runbook.md)), Kiali([RUN-0005](../../../05.operations/03.runbooks/0005-kiali-observability-connectivity-runbook.md)), 관측성([RUN-0006](../../../05.operations/03.runbooks/0006-argocd-metrics-prometheus-runbook.md), [RUN-0007](../../../05.operations/03.runbooks/0007-k8s-observability-runbook.md)), 앱 온보딩([RUN-0008](../../../05.operations/03.runbooks/0008-github-app-gitops-onboarding-runbook.md)), OpenBao 연동([RUN-0011](../../../05.operations/03.runbooks/0011-openbao-cluster-integration-runbook.md))이 승인된 라이브 검증과 복구를 소유한다.

#### 품질 속성 및 제약

[REQ-0004](../../../01.requirements/0004-current-local-gitops-platform.md)가 6개 제품 품질 시나리오의 지표·임계값을 소유하며, 아래 표는 아키텍처 경로와 정적/라이브 증거 경계를 매핑한다.

| Quality attribute | Stimulus | Environment | Response | Measure |
| --- | --- | --- | --- | --- |
| GitOps 재현성 (`REQ-0004-FR-0001`, `FR-0008`) | 검토된 리비전에서 루트·플랫폼·워크로드 변경 | 로컬/PR 오프라인 렌더 및 스키마 검증 | 선택 대상 100% 렌더 및 필수 참조 해소; 라이브 조정은 별도 관측 | `assurance.py` PASS (라이브 동기화는 `POL-0001`/`RUN-0001` 관측) |
| 시크릿·TLS 복구 (`REQ-0004-FR-0003`, `NFR-0002`) | CA·인증서·ExternalSecret 장애 발생 | OpenBao + ESO + cert-manager | 시크릿 값 노출 없이 선언된 경로로 복구 | 정적 참조 100% 해소; 런타임 복구 목표 ≤ 30분(`RUN-0002` 별도 실측) |
| 외부 인터페이스 정합성 (`REQ-0004-FR-0003`, `FR-0010`) | 외부 엔드포인트 또는 게이트웨이 주소 변경 | `gitops/platform/external-services/` + CoreDNS | 필수 튜플·호스트·포트·CA 100% 일치; 외부 런타임 존재는 별도 관측 | 정적 튜플 100% 일치; 라이브 목표 ≥ 99% / 15분(`RUN-0001` 별도 실측) |
| 텔레메트리 가시성 (`REQ-0004-NFR-0001`, `REQ-0001-FR-0003`) | Argo CD·Rollouts·Alloy 변경 후 관측 | 클러스터 Alloy → 외부 Prometheus·OTLP | 선언된 5개 Argo CD 타깃·Rollouts 메트릭과 `argocd_app_info` 수집 | 정적 스크랩/remote-write 검증; 라이브 목표 5/5 타깃 `up==1`(`POL-0004`/`RUN-0006`/`RUN-0007`) |
| 워크로드 온보딩·점진적 배포 (`REQ-0004-FR-0010`, `FR-0014`, `REQ-0001-IF-0002`) | 신규 `apps` 워크로드 제출 또는 카나리 실패 | `apps` ApplicationSet + Rollouts + Istio + PSA | 고정 이미지·Rollout·AnalysisTemplate·Ingress 검증 및 실패 시 자동 중단·롤백 | 정적 체크 100%; 라이브 목표 실패 분석 0건·승격 후 10분 내 Healthy(`POL-0005`/`RUN-0004`/`RUN-0008`) |
| 단일 호스트 복구 (`REQ-0004-FR-0001`, `NFR-0001`) | 호스트 재구축 또는 노드 장애 | 단일 Linux 서버 `servers: 1`, `agents: 3` | 선언 토폴로지·`inotify ≥ 512` 사전 점검 후 GitOps 재조정 (HA 미보장) | 정적 토폴로지 일치; 복구 목표 ≤ 60분(`RUN-0001` 별도 실측) |

**트레이드오프**: 단일 호스트 k3d와 외부 `hy-home.docker` 상태 저장소 분리는 로컬 자원 예산과 재현성을 확보하지만, 단일 컨트롤 플레인 노드는 고가용성(HA)을 제공하지 않으며 외부 서비스 장애에 종속된다. 또한 공유 Rollouts 컨트롤러와 공유 Slack 구독 블록은 앱별 온보딩 부담을 줄이는 대신 공유 컨트롤러와 OpenBao/ESO 경로에 대한 의존성을 집중시킨다.

<a id="decisions-in-force"></a>

**유효한 결정**

통제를 가진 정책이 없는 결정만 적는다. 정책이 통제를 가진 결정의 이유와 거절한 선택은 [운영 정책](../../../05.operations/02.policies/README.md)의 "선택 이유와 버린 대안"에 있다.

| 결정 | 이유 | 거절한 선택 | 다시 볼 조건 |
| --- | --- | --- | --- |
| Istio 1.25에서 1.31로의 이동은 cluster를 다시 만들어 한다(지원 버전 유지는 [REQ-0004-NFR-0004](../../../01.requirements/0004-current-local-gitops-platform.md)) | 지원이 끝난 release에는 알려진 취약점이 남고, 당시 release는 cluster의 Kubernetes 버전도 지원하지 않았다. cluster는 저장소에서 다시 만들 수 있어 한 번에 목표 version에 도달한다. 대신 저장소에 선언하지 않은 cluster 상태는 사라지고, 여러 minor를 건너면 values나 CRD 변경에 맞춰 저장소를 고쳐야 할 수 있다. chart는 `https://blob.istio.io/istio-release/charts`에서 받는다. 이전 host에는 1.30.8 이후 release가 없다. | 실행 중인 cluster에서 두 minor를 넘겨 한 번에 올림: Istio가 시험하거나 권하지 않는다. canary revision으로 두 minor씩 올림: 상태는 지키지만 업그레이드와 검증을 여러 번 해야 한다. 1.30에서 멈춤: 결정 당시(2026-10-16) 지원 종료가 2026년 12월경으로 예정돼 있었다. | 쓰는 minor의 지원 기간을 추적해 종료 전에 다시 본다. Istio나 Kubernetes 버전을 바꿀 때는 Istio가 지원하는 Kubernetes 범위를 함께 확인한다. |
| Traefik과 `kubernetesIngressNGINX` provider로 ingress-nginx를 교체(노출 경로의 통제는 `GITOPS-R008`) | upstream 수정이 끝난 controller를 route를 다시 쓰지 않고 없애며, mesh 경로와 canary 방식을 유지한다. Traefik은 Gateway API도 지원해 나중에 전환할 때 controller를 다시 바꾸지 않아도 된다. route를 찾는 provider는 이것 하나이며, `file` provider에는 route를 두지 않고 최소 TLS 버전(1.2)과 응답 middleware(`hsts`, `security-headers`)만 두며, `kubernetesIngress`와 `kubernetesCRD`는 끈다. 기존 `Ingress`를 바꾸지 않도록 `IngressClass` `nginx`를 유지한다. 대신 Kubernetes가 더 개발하지 않는 Ingress API 위의 임시 다리이고, provider의 보안 권고를 계속 추적해야 한다. 지금 route에는 forward auth, retry, buffering, 엄격한 path type을 설정한 annotation이 없어 controller의 기본 동작에 기댄다. 요청 buffering은 provider 전체 설정(`proxyRequestBuffering`)으로 켜며, 본문 크기 제한이 여기에 의존한다. WebSocket, `X-Forwarded-*`, 본문 크기와 timeout, Kiali `app-root`의 끝 슬래시 처리는 nginx와 다를 수 있어, 바꿀 때 redirect 상태 코드, `IngressClass` 처리, `adminer` mesh 경로의 `503`/`200`과 함께 라이브로 확인한다. `adminer` Ingress의 `service-upstream`과 `upstream-vhost`는 STRICT mTLS와 canary 경로를 받치므로, 지금 구조에서 지우면 그 경로가 깨진다. Traefik은 보안 권고 수정이 들어간 3.7.15 이상을, chart는 v42 이상을 쓴다. | ingress-nginx 유지: 이후 취약점이 수정되지 않는다. Istio Gateway API로 바로 전환: 당시 Istio 업그레이드가 먼저 필요했고, 모든 route를 다시 쓰며 canary가 깨진다. 이후 단계의 선호안으로 남겼다. 다른 Gateway API 구현: Istio 옆에 control plane이 하나 더 생긴다. | 조건이던 Istio 업그레이드는 끝났다. Gateway API 도입을 제안할 때 canary 방식, 검증기, schema, AppProject 범위와 함께 다시 본다. |
| `kiali-operator` chart로 Kiali 설치 | 이미 operator 방식으로 운영 중이었고 operator가 수명주기를 맡는다. 대신 controller와 CRD가 늘어난다. | `kiali-server` chart로 복귀: 구성은 단순하지만 운영 중인 이전을 되돌릴 요구가 없다. | operator chart를 올릴 때마다 Kiali 리소스 schema가 바뀌는지 chart 변경으로 검토한다. |

## 관계와 출처

### 관련 문서

- [WS-AD-0001 워크스페이스 작업 시스템 통합 아키텍처](./0001-workspace-agent-governance-platform.md)
- [REQ-0001 Argo Rollouts 요구사항](../../../01.requirements/0001-argo-rollouts-progressive-delivery.md)
- [REQ-0002 Argo Notifications Slack 요구사항](../../../01.requirements/0002-argo-notifications-slack.md)
- [REQ-0004 로컬 GitOps 플랫폼 요구사항](../../../01.requirements/0004-current-local-gitops-platform.md)
- [GDE-0005 로컬 GitOps 플랫폼 구조 가이드](../../../05.operations/01.guides/0005-local-gitops-platform.md)
- [POL-0001 K8s GitOps 운영 정책](../../../05.operations/02.policies/0001-k8s-gitops-operations-policy.md)
- [POL-0002 서비스 메시·cert-manager 정책](../../../05.operations/02.policies/0002-service-mesh-cert-manager-policy.md)
- [POL-0003 Rollouts·알림·Headlamp 정책](../../../05.operations/02.policies/0003-rollouts-notifications-headlamp-policy.md)
- [POL-0004 관측성 운영 정책](../../../05.operations/02.policies/0004-observability-platform-operations-policy.md)
- [POL-0005 앱 GitOps 온보딩 정책](../../../05.operations/02.policies/0005-app-gitops-onboarding-policy.md)
- [WS-ENV-0003 선택형 제품 검증 환경](../../05.environment/0003-selective-execution-environment.md)

### 외부 근거

- [C4 model](https://c4model.com/) — System context, Container, Deployment 도식 구분 참고.
- [arc42 Architecture Template Overview](https://arc42.org/overview/) — 아키텍처 범위 완전성 점검 기준.
