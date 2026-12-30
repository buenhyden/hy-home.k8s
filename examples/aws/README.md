---
title: "AWS Executable Examples"
version: "1.0.7"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-30"
---
# AWS Executable Examples

## 내용 계약

### 본문과 규칙


#### Service

##### Purpose

| 경로 | 역할 | 권한 경계 |
| --- | --- | --- |
| [`terraform/`](terraform/) | VPC, EKS, 데이터, 캐시, secret 서비스 Terraform 예시 | 실행 가능한 참조 자산. 사용 전에 provider 지원 범위와 계정 입력값을 검토한다. |
| [`kubernetes/`](kubernetes/) | Karpenter, External Secrets, 외부 서비스 Kubernetes 예시 | 실행 가능한 참조 자산. 이 저장소의 로컬 ArgoCD 트리가 reconcile하지 않는다. |

- [Examples index](../README.md)
- REQ-0004 — 현재 플랫폼 요구사항 (`docs/01.requirements/README.md`)
- PROD-AD-0003 — 현재 플랫폼 아키텍처 (`docs/02.architecture/01.descriptions/README.md`)

###### Current authority transfer

원래의 이전 요구사항·아키텍처 설명 program 계보는 역사적 맥락으로만 남는다.
현재 플랫폼 요구사항은 REQ-0004(`docs/01.requirements/README.md`)가, 원하는 상태는
`gitops/`가, 운영 사실은 Stage 05 정책(`docs/05.operations/02.policies/README.md`)이 소유하고 공통 routing, 승인, QA는 REQ-0003(`docs/01.requirements/README.md`)과
WS-AD-0001(`docs/00.workspace/02.architecture/01.descriptions/README.md`)이 소유한다. 이전 Spec
0047..0051은 후속 없이 종료되어 tree를 떠났고 Git 이력에만 남는다.

이 진입점은 실행 가능한 AWS 예시 자산의 경계를 정한다. Terraform과
Kubernetes 파일은 참조 구현이다. 활성 로컬 desired state가 아니며 현재의 AWS
지원, 계정 준비 상태, 비용, provider 최신 설정을 증명하지도 않는다.

##### Interfaces

이 문서는 참조 자산의 경계만 다루며 별도의 외부 입출력 계약을 정의하지 않는다.

###### Security Boundary

보안 경계는 Usage > Prerequisites에 적혀 있다.

#### Usage

##### Prerequisites

AWS credential, 공개 승인을 받지 않은 계정 식별자, Terraform state,
kubeconfig, 토큰, 키, 인증서, secret 값은 커밋하지 않는다. 버전 제약은 각
Terraform·Kubernetes 파일이 직접 소유한다. 승인된 용도로 쓰기 전에 AWS와
provider의 공식 지원 범위를 다시 확인한다.

##### Selected Start

이 자산은 provider 운영 절차를 정의하지 않는다. provider나 live cluster에
손대기 전에 정확한 소스 diff, 현재 AWS·provider 공식 지원 범위, credential
경계, 비용, 롤백을 검토하고 사람의 승인을 받는다.

#### Checks

##### Readiness

먼저 저장소 정적 검사를 실행한다.

```bash
"$HOME/.venvs/hyhome-validation/bin/python" scripts/validate-cloud-examples.py --root .
bash scripts/validate-k8s-manifests.sh .
bash scripts/check-secret-handling.sh .
"$HOME/.venvs/hyhome-validation/bin/python" scripts/qa.py quick
```

`scripts/validate-cloud-examples.py`(`cloud-examples` 게이트, `REQ-0004-FR-0009`)가
자격 증명이나 `apply` 없이 `examples/aws/terraform/*.tf`의 오프라인 HCL 구문·참조·시크릿
계약을 검증하고, 호스트 `tofu`/`terraform` 또는 로컬에 캐시된 digest-pinned
OpenTofu 컨테이너(`--network none --read-only`)로 포맷 검사를 함께 실행한다.

위 명령은 AWS에 인증하지 않으며 live EKS, IAM, 네트워크, 비용, secret,
provider 준비 상태를 증명하지 않는다.

##### Failure Handling

이 문서는 참조 전용 예시를 다루며 live 환경을 변경하지 않으므로 관측과 복구 절차가 없다.

###### Runbook Links

이 문서는 참조 전용 예시를 다루므로 runbook 링크가 없다.
