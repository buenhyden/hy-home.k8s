---
title: "00.workspace/05.environment"
version: "1.0.6"
type: "common/readme"
status: "active"
owner: "platform"
updated: "2027-01-03"
---

# 00.workspace/05.environment

## 내용 계약

### 본문과 규칙

#### Responsibility

##### Purpose

이 collection은 로컬 작업과 검증에 필요한 재현 가능한 환경 준비를 안내한다.
검증 의무와 결과 판정은 [Quality Policy](../04.quality/0001-quality.md)가 소유한다.

###### Inputs and Outputs

검토된 [Python 의존성 lock](../../../.github/requirements/ci-validation.txt)과
현재 checkout을 입력으로 삼아, checkout 밖의 계정 소유 검증 환경을 준비하는
가이드를 제공한다. 환경 준비 결과는 실제 선택된 interpreter와 도구 identity로
확인한다.

##### Excluded Responsibilities

Git hook 연결·실패 조건은 [Git Policy](../03.process/0004-git.md), QA 명령과
구현은 [scripts README](../../../scripts/README.md), native provider의
권한·sandbox·후크 등록은 `.claude/`, `.codex/`, `.agents/providers/antigravity/`(및 `.agents/hooks.json`·`.agents/agents/`)가 소유한다. 이 collection은
비밀 값, live cluster 접근, 전역 설정의 현재 값을 기록하지 않는다. 이 stage의 영속 workspace 규칙과 다른 stage의 경계는 [Workspace README](../README.md#excluded-responsibilities)를 따르며 이 목록은 그 규칙을 복제하지 않는다.

#### Current Contents

##### Paths

| Path | Purpose |
| --- | --- |
| [0001-local-validation-environment.md](./0001-local-validation-environment.md) | 로컬 검증 venv의 준비·identity 확인·lock 갱신 안내 |
| [0002-independent-review-environment.md](./0002-independent-review-environment.md) | Codex·Claude 독립 검토의 실제 읽기 전용 경로 준비·권한 확인 안내 |
| [0003-selective-execution-environment.md](./0003-selective-execution-environment.md) | 선택형 k3d 환경의 준비·자원 제한·격리 확인 절차 안내 |
| [0004-hook-inventory.md](./0004-hook-inventory.md) | 세 공급자·Git·GitHub Actions 후크의 등록 목록과 대조 안내 |
| [0005-workspace-runtime-and-sandbox.md](./0005-workspace-runtime-and-sandbox.md) | 3대 런타임 폴더(`.workspace-tmp`, `.workspace-memory`, `.workspace-sessions`)와 Linux `bwrap` 4계층 AI Agent 샌드박스 명세 (`WS-ENV-0005`) |

##### Owners

현재 하위 문서는 로컬 검증, 독립 검토, 선택형 실행 환경과 후크 인벤토리 가이드다. lock은 `.github/requirements/`에,
실행 계약은 `scripts/`에 남으며 이 README는 두 원본의 내용을 복제하지 않는다.

#### Usage

##### Entry Points

로컬 검증 환경을 새로 만들거나 lock이 바뀌었으면
[WS-ENV-0001](./0001-local-validation-environment.md)에서 시작한다. 새 guide는
[Environment spec form](../../99.templates/02.templates/00.workspace/ws-environment-spec.template.md)을
따라 이 collection에 번호가 붙은 파일로 추가한다.

독립 검토의 실제 권한 경로는 [WS-ENV-0002](./0002-independent-review-environment.md)에서
준비하고 확인한다.

선택한 k3d 구성의 준비와 격리 확인 순서는
[WS-ENV-0003](./0003-selective-execution-environment.md)에서 찾는다.

등록된 후크의 event·handler·timeout과 소비자는
[WS-ENV-0004](./0004-hook-inventory.md)에서 찾는다.

3대 런타임 폴더의 최상위 공통 루트 바인딩과 Linux `bwrap` 4계층 AI Agent 샌드박스
운용·셀프 테스트는 [WS-ENV-0005](./0005-workspace-runtime-and-sandbox.md)에서 찾는다.

###### Upstream and Downstream

- [Workspace README](../README.md)
- [Quality collection](../04.quality/README.md)
- [Git process collection](../03.process/README.md)

###### Policy and Templates

- [Document Authoring Policy](../03.process/0002-document-authoring.md)
- [Environment spec form](../../99.templates/02.templates/00.workspace/ws-environment-spec.template.md)

##### Checks

문서 형식·링크·상태는 [Document Authoring Policy](../03.process/0002-document-authoring.md)와
[Document Lifecycle Policy](../03.process/0003-document-lifecycle.md)의 선택된 검사를 따른다.
환경이 실제로 설치되거나 hook이 실행되었는지는 문서 검사만으로 증명하지 않는다.
