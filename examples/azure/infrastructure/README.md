---
title: "Azure Infrastructure (Bicep)"
version: "1.0.2"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2026-12-30"
---
# Azure Infrastructure (Bicep)

## 내용 계약

### 본문과 규칙


#### Service

##### Purpose

> 이 경로는 Bicep을 이용한 Azure 리소스 프로비저닝 코드를 관리한다.

본 디렉토리는 Azure Kubernetes Service (AKS), Application Gateway for Containers (AGC), Azure Database for PostgreSQL, Azure Cache for Redis 등 하드 인프라를 정의하고 배포하는 Bicep 템플릿을 포함한다. 2026년 표준인 Azure CNI Overlay 및 Workload Identity 설정을 코드로 구현한다.

```text
infrastructure/
├── main.bicep      # 전체 리소스 오케스트레이션
├── aks.bicep       # AKS 클러스터 정의
├── agc.bicep       # Application Gateway for Containers 정의
├── network.bicep   # 가상 네트워크 정의
├── database.bicep  # PostgreSQL 서버 정의
├── redis.bicep     # Redis 캐시 정의
└── README.md       # 본 문서
```

- [Azure executable example entrypoint](../README.md)

###### Audience

이 README의 주요 독자:

- DevOps Engineers
- Cloud Platform Team

##### Interfaces

이 문서는 참조 자산의 경계만 다루며 별도의 외부 입출력 계약을 정의하지 않는다.

###### Security Boundary

보안 경계는 Usage > Prerequisites에 적혀 있다.

#### Usage

##### Prerequisites

provider 상태, credential, secret 값을 하드코딩하지 말고 배포 매개변수로
주입한다. 이 Bicep 예시는 작성 시점이 고정된 저장소 정적 참조 자료다. 배포나
what-if 증거를 얻으려면 승인된 Azure 구독과 운영자가 소유한 runtime이 필요하다.

###### Scope

<a id="in-scope"></a>
**In Scope**

- Bicep 기반 인프라 정의 파일 (main, agc 등)
- 리전, 노드 수, 티어 등 인프라 파라미터 관리
- 시스템 할당 및 사용자 할당 관리 ID 설정
- 가상 네트워크(VNet) 및 서브넷(Delegation 포함) 정의

<a id="out-of-scope"></a>
**Out of Scope**

- Kubernetes 내부 매니페스트 (kubernetes/ 참조)
- GitOps 설정 (gitops/ 참조)
- 애플리케이션 소스 코드

##### Selected Start

###### Working Procedure

1. [main.bicep](main.bicep)을 통해 전체 리소스 관계를 파악한다.
2. 배포 전 `az bicep lint` 명령어로 코드 무결성을 검증한다.
3. 리소스 생성 시 [Azure example boundary](../README.md)와 현재 Azure 공식 자료를 함께 검토한다.
4. 배포 전 검토 명령어 예시:

   ```bash
   az deployment group what-if --resource-group <rg-name> --template-file main.bicep
   ```

###### Link Basis

이 README의 링크 기준 위치는 `examples/azure/infrastructure/`다.

- 같은 폴더의 파일과 하위 경로는 현재 README 위치 기준 상대 링크로 연결한다.
- 상위 저장소 문서나 다른 stage 문서는 필요한 만큼 `../`로 올라가서 연결한다.
- 다른 README의 상대 링크를 그대로 복사하지 말고, 이 파일 위치 기준으로 다시 계산한다.

###### Reference Links

- **Example boundary**: [Azure reference implementation](../README.md)
- **Repository architecture**: Current local GitOps platform (`docs/02.architecture/01.descriptions/README.md`)
- **GitOps**: [../gitops/README.md](../gitops/README.md)

#### Checks

##### Readiness

저장소 정적 검사는 `"$HOME/.venvs/hyhome-validation/bin/python" scripts/validate-cloud-examples.py --root .`
(`cloud-examples` 게이트, `REQ-0004-FR-0009`)로 자격 증명과 배포 없이 Bicep 구문·모듈
계약을 검증한다. 호스트 `bicep`/`az` 또는 캐시된 digest-pinned 컨테이너가 없으면
네이티브 빌드는 `DEFER`로 보고되고 오프라인 정적 계약 검사가 강제된다. 문서에 적힌
`az deployment group what-if --resource-group <rg-name> --template-file main.bicep`는
승인된 provider 환경에서만 실행한다. 정적 검증은 Azure 배포 준비 상태를
증명하지 않는다.

##### Failure Handling

이 문서는 참조 전용 예시를 다루며 live 환경을 변경하지 않으므로 관측과 복구 절차가 없다.

###### Runbook Links

이 문서는 참조 전용 예시를 다루므로 runbook 링크가 없다.
