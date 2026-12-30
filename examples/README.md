---
title: "examples"
version: "1.0.5"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-30"
---
# examples

## 내용 계약

### 본문과 규칙


#### Service

##### Purpose

> `hy-home.k8s` 플랫폼의 앱 온보딩 예시를 관리한다.

이 경로는 실제 운영 manifest의 복제본이 아니라, 새 앱을 설계할 때 참고하는 예시를 담는다. `sample-app/`은 로컬 k3d GitOps 최소 온보딩 템플릿이다.

쓰지 않던 AWS·Azure 참조 예시는 2026-12-30에 삭제했으며 Git history에서 복구할 수 있다.

활성 desired state의 정본은 `gitops/`이며, `examples/`는 복사하거나 비교하기 위한 reference-only 영역이다.

```text
examples/
├── sample-app/      # GitOps 앱 온보딩 예시
├── AGENTS.md        # 폴더 에이전트 지시
└── README.md        # This file
```

- [Docs README](../docs/README.md)

###### Audience

이 README의 주요 독자:

- Developers
- Operators
- Documentation Writers

###### 예시 목록

| 디렉토리 | 설명 | 관련 문서 |
| --- | --- | --- |
| [`sample-app`](sample-app) | Rollout + AnalysisTemplate + Ingress + ESO 패턴 최소 앱 온보딩 템플릿 | Policy (`docs/05.operations/02.policies/README.md`) · Runbook (`docs/05.operations/03.runbooks/README.md`) |

###### Example Role Matrix

| Example path | Role | Active source of truth | Validation |
| --- | --- | --- | --- |
| `sample-app/` | Minimal local k3d GitOps onboarding template with placeholders. | Compare with `../gitops/workloads/adminer/` before copying patterns beyond Rollout, Service, Ingress, AnalysisTemplate, and ExternalSecret; it becomes active desired state only after copy to `../gitops/workloads/<appname>/`, placeholder replacement, and validation. | `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick`; `bash scripts/validate-k8s-manifests.sh .`; `bash scripts/check-secret-handling.sh .` |

##### Interfaces

이 문서는 참조 자산의 경계만 다루며 별도의 외부 입출력 계약을 정의하지 않는다.

###### Security Boundary

보안 경계는 Usage > Prerequisites에 적혀 있다.

#### Usage

##### Prerequisites

`examples/`는 자산을 정본 소유 경로로 복사해 검증하기 전까지 참조 전용이다.
provider credential, secret material, live 계정이나 클러스터 변경은 여기에 두지
않는다. 활성 로컬 desired state는 계속 [`gitops/`](../gitops/)가 소유한다.

###### Scope

<a id="in-scope"></a>
**In Scope**

- GitOps 앱 온보딩 예시와 placeholder 치환 흐름

<a id="out-of-scope"></a>
**Out of Scope**

- live Kubernetes 클러스터 변경
- production-grade 비용 산정과 SLA 보장
- secret material 또는 provider credential 저장

##### Selected Start

###### Working Procedure

1. 로컬 앱 온보딩은 [sample-app](sample-app/README.md)을 복사해 시작한다.
2. Kubernetes version이나 ingress 선택이 바뀌면 관련 README와 예시를 같은 변경에서 갱신한다.
3. 변경 후 `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick`을 실행한다.

###### Link Basis

이 README의 링크 기준 위치는 `examples/`다.

- 같은 폴더의 파일과 하위 경로는 현재 README 위치 기준 상대 링크로 연결한다.
- 상위 저장소 문서나 다른 stage 문서는 필요한 만큼 `../`로 올라가서 연결한다.
- 다른 README의 상대 링크를 그대로 복사하지 말고, 이 파일 위치 기준으로 다시 계산한다.

###### Reference Links

- [Root README](../README.md)
- [GitOps README](../gitops/README.md)
- [Ingress NGINX retirement statement](https://kubernetes.io/blog/2026/01/29/ingress-nginx-statement/)

###### 사용 방법

각 예시 디렉터리의 `README.md`를 참조한다. 새 앱 온보딩 시 `sample-app/`은 active onboarding template으로 시작점 역할을 하며, 복사 후 플레이스홀더 교체와 검증을 마쳐야 `gitops/workloads/<appname>` active desired state로 다룬다. fuller active reference는 `gitops/workloads/adminer/`와 비교한다.

```bash
cp -r examples/sample-app gitops/workloads/<appname>
```

###### 구현 참조

로컬 앱 패턴을 확인할 때는 활성 GitOps 구현과 예시 템플릿을 구분한다.

- [`../gitops/workloads/adminer`](../gitops/workloads/adminer) — DB 관리 UI (Rollout + AnalysisTemplate + PeerAuthentication)

#### Checks

##### Readiness

복사한 예시에 맞춰 `"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick`,
`bash scripts/validate-k8s-manifests.sh .`,
`bash scripts/check-secret-handling.sh .`를 실행한다. 이 저장소 정적 검사는
provider나 live cluster의 준비 상태를 증명하지 않는다.

##### Failure Handling

이 문서는 참조 전용 예시를 다루며 live 환경을 변경하지 않으므로 관측과 복구 절차가 없다.

###### Runbook Links

이 문서는 참조 전용 예시를 다루므로 runbook 링크가 없다.
