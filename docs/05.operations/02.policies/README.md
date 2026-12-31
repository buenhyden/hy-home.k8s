---
title: "05.operations/policies"
version: "1.0.4"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-31"
---
# 05.operations/policies

## 내용 계약

### 본문과 규칙

#### Responsibility

##### Purpose

> GitOps 플랫폼 운영 정책과 통제 기준(허용/금지/예외/검증)을 관리한다.

이 경로는 플랫폼 운영 정책의 단일 기준점이다.
외부 서비스 런타임 분리, OpenBao 단일 소스, GitOps 경로/브랜치 게이트, 포트 계약 준수 같은 운영 규칙을 문서화한다.

정책 문서는 “무엇이 허용되고 금지되는가”와 “어떤 증적이 필요한가”를 정의한다.
명령 순서, 반복 실행 체크리스트, bootstrap/break-glass 절차, 복구 절차는 [runbooks](../03.runbooks/README.md), 배경과 온보딩 설명은 [guides](../01.guides/README.md), 정책 위반이나 장애 기록은 [incidents](../04.incidents/README.md)로 보낸다.

###### Collection Readers

이 README의 주요 독자:

- Developers
- Operators
- Documentation Writers

###### Inputs and Outputs

<a id="in-scope"></a>

**In Scope**

- 운영 정책 문서(Operations Policy)
- 통제 항목(Required/Allowed/Disallowed)
- 예외 승인 흐름
- 정책 검증 방법 및 검토 주기

<a id="out-of-scope"></a>

**Out of Scope**

- 실행 절차 중심의 명령 순서 문서
- 장애 타임라인/사후 분석
- 온보딩 중심 가이드

##### Excluded Responsibilities

이 collection은 실행 절차 중심의 명령 순서 문서, 장애 타임라인과 사후 분석, 온보딩 중심 가이드를 소유하지 않는다. 명령 순서, 반복 실행 체크리스트, bootstrap/break-glass 절차, 복구 절차는 runbooks로, 배경과 온보딩 설명은 guides로, 정책 위반이나 장애 기록은 incidents로 보낸다.

#### Current Contents

##### Paths

###### 문서 인덱스

| Path | Purpose |
| --- | --- |
| [`./0001-k8s-gitops-operations-policy.md`](./0001-k8s-gitops-operations-policy.md) | 로컬 multi-node/GitOps/OpenBao/ingress·k8s router/최소권한 통합 정책과 공통 live 변경 예외 |
| [`./0002-service-mesh-cert-manager-policy.md`](./0002-service-mesh-cert-manager-policy.md) | cert-manager/Istio/Kiali 운영 통제 정책 |
| [`./0003-rollouts-notifications-headlamp-policy.md`](./0003-rollouts-notifications-headlamp-policy.md) | Argo Rollouts/Notifications/Headlamp 운영 통제 정책 |
| [`./0004-observability-platform-operations-policy.md`](./0004-observability-platform-operations-policy.md) | 메트릭·로그·Grafana·AppProject 통합 정책(Alloy remote-write, 은퇴한 metrics NodePort 포함) |
| [`./0005-app-gitops-onboarding-policy.md`](./0005-app-gitops-onboarding-policy.md) | Rollout/AnalysisTemplate/network/TLS/OpenBao 기반 앱 온보딩 정책 |

매니페스트와 스크립트의 주석과 메시지는 규칙 ID만 적는다. 접두사로 소유 정책을 찾는다: `GITOPS-R`은 `POL-0001`, `MESH-R`은 `POL-0002`, `ROLLOUT-R`은 `POL-0003`, `OBSERV-R`은 `POL-0004`, `ONBOARD-R`은 `POL-0005`다. 대응하는 규칙이 없는 결정은 [WS-AD-0005의 유효한 결정](../../00.workspace/02.architecture/01.descriptions/0005-local-k3d-gitops-platform.md#decisions-in-force)에 있다.

##### Owners

| 필요 상황 | 문서 유형 |
| --- | --- |
| Required/Allowed/Disallowed 기준이 필요함 | Policy |
| 예외 승인 경로와 검토 주기를 확인해야 함 | Policy |
| 검증에 필요한 증적 종류를 정의해야 함 | Policy |
| 명령을 순서대로 실행하거나 복구해야 함 | Runbook으로 이동 |
| 실행 가능한 명령 블록이나 체크리스트를 작성해야 함 | Runbook으로 이동 |
| 작업 배경과 사용법을 익혀야 함 | Guide로 이동 |

#### Usage

##### Entry Points

1. 정책 수정 전에 관련 Requirement/Runbook을 확인한다.
2. [policy.template.md](../../99.templates/02.templates/05.operations/policy.template.md)를 기준으로 섹션을 유지한다.
3. 통제 변경 시 검증 명령과 예외 승인 흐름을 함께 갱신한다.
4. 문서 변경 후 이 README 인덱스를 동기화한다.
5. 정책 문서에는 실행 절차를 복제하지 않는다. 검증은 필요한 증적과 성공 기준만 남기고, 실행 가능한 명령 순서와 체크리스트는 소유 runbook 링크로 연결한다.
6. 고위험 명령 예시는 [Operations Mutation Boundary](../README.md#operations-mutation-boundary)를 따른다.

###### Usage Instructions

이 영역은 운영 통제 기준을 확인하고 변경 영향 범위를 판단할 때 사용한다.

1. 변경 대상 시스템의 Policy 문서를 먼저 확인한다.
2. 필요한 증적과 예외 승인 경로를 확인한다.
3. 실제 명령 순서나 복구 절차가 필요하면 연결된 Runbook으로 이동한다.

###### Verification and Monitoring

- 정책 문서 구조 검증은 [policy.template.md](../../99.templates/02.templates/05.operations/policy.template.md)와 `scripts/qa.py`를 기준으로 한다.
- 정책 준수 증적은 연결된 Runbook의 verification output, CI 결과, GitOps diff, review evidence로 남긴다.

###### Incident and Recovery Links

- Runbooks: [05.operations/runbooks](../03.runbooks/README.md)
- Incident Records: [05.operations/incidents](../04.incidents/README.md)
- Postmortems: `../04.incidents/<year>/inc-####-<slug>/postmortem.md`

###### Relative Link Rules

이 README의 링크 기준 위치는 `docs/05.operations/02.policies/`다.

- 같은 폴더의 Policy 문서는 `./`로 시작한다.
- sibling operations folder는 `../01.guides/`, `../03.runbooks/`, `../04.incidents/`로 연결한다.
- 운영 문서는 현재 지속 owner로 의미를 완결하며 `docs/02.architecture/`(임시 제품 설계)와 `docs/03.specs/`에 의미를 의존하지 않는다. upstream 요구는 `../../01.requirements/`로 연결한다.

###### Upstream and Downstream

- [05.operations/guides](../01.guides/README.md)
- [05.operations/runbooks](../03.runbooks/README.md)
- [05.operations/incidents](../04.incidents/README.md)
- [Runbook](../03.runbooks/0002-argocd-eso-vault-recovery-runbook.md)

###### Policy and Templates

- [Operation Template](../../99.templates/02.templates/05.operations/policy.template.md)
- [Collection Index README Form](../../99.templates/02.templates/93.common/readme-collection-index.template.md)

##### Checks

이 README는 상태 전환·승격·종료 규칙을 따로 정하지 않는다.
