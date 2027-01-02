---
title: "워크스페이스 3대 런타임 폴더 및 AI Agent 4계층 샌드박스 환경 명세"
version: "0.1.0"
type: "workspace/environment-spec"
status: "draft"
owner: "platform"
updated: "2027-01-03"
artifact_id: "WS-ENV-0005"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2027-01-03"
---

# 워크스페이스 3대 런타임 폴더 및 AI Agent 4계층 샌드박스 환경 명세

## 문서 개요

### 목적과 독자

`hy-home.k8s` 저장소에서 AI Agent 실행 환경을 구성·검증하는 운영자, 개발자 및 거버넌스 검토자가 대상 독자다. 이 문서는 레거시 `.workspace/`를 폐지한 뒤 도입된 3대 런타임 폴더(`.workspace-tmp/`, `.workspace-memory/`, `.workspace-sessions/`)의 최상위 공통 루트 바인딩 계약과, Linux `bubblewrap`(`bwrap`) 기반 4계층 AI Agent 샌드박스(`Sandbox-as-a-Tool`) 및 결정론적 셀프 테스트(`sandbox-check.sh`)의 실행 경계를 정의한다.

**Boundaries**

이 명세는 로컬 런타임 폴더 배치와 주문형 샌드박스 실행 경계에 한정한다. 승인·거부 정책과 보호 행위는 [Approval and Safety Policy](../04.quality/0002-approval-and-safety.md), 메모리 저장소 스키마와 수명주기는 [Context and Memory Policy](../../../.agents/governance/context-and-memory.md), 공급자 네이티브 훅 등록은 [후크 인벤토리 가이드](./0004-hook-inventory.md)가 계속 소유한다. 이 문서는 실클러스터 변경이나 시크릿 열람 권한을 부여하지 않는다.

## 내용 계약

### 본문과 규칙

#### 지원 OS 및 툴체인 매트릭스

- **지원 OS**: Linux (`hy-home.k8s` 호스트 `192.168.0.13`, POSIX Shell + `git` + Linux unprivileged user/network namespaces).
- **핵심 샌드박스 및 런타임 도구**:
  - `bwrap` (`bubblewrap 0.11.1+`): 비특권 파일시스템(`--ro-bind`) 및 네트워크(`--unshare-net`) 격리 러너.
  - `scripts/workspace-runtime.sh`: `git rev-parse --path-format=absolute --git-common-dir` 기반 최상위 공통 루트 리졸버, `.workspace-tmp/<sid>` 생성·완전 삭제, `.workspace-sessions/<sid>/state.json` 초기화, PID+TTL 잠금 및 크래시 복구.
  - `scripts/sandbox-run.sh`: 주문형 4계층 샌드박스 실행기(`Sandbox-as-a-Tool`).
  - `scripts/sandbox-check.sh`: 양성·음성 5대 경계 셀프 테스트(`scripts/verify-fast.sh` 게이트 10 연계).
  - `scripts/worktree-bootstrap.sh`: `.worktrees/<task-id>` 콜드 스타트 초기화 및 공통 루트 바인딩 검증.
- **3대 런타임 폴더 배치 및 수명주기** (모두 `.gitignore` 격리, 비추적):

  | 폴더 | 책임 및 저장 대상 | 수명주기 및 정리 규칙 |
  | --- | --- | --- |
  | `.workspace-tmp/` | 대용량 도구 출력 오프로딩, 일회성 패치·스크래치 파일(`.workspace-tmp/<session-id>/`) | 필요 시에만 생성하며, 작업 종료(`scripts/stop-verify-cleanup.sh` 또는 `workspace-runtime.sh tmp-clean`) 시 세션 하위 폴더와 빈 `.workspace-tmp/` 폴더 자체를 완전 삭제한다. 잔존 시 `verify-fast.sh`가 종료 코드 `2`로 차단한다. |
  | `.workspace-memory/` | Claude·Codex·Antigravity 공용 메모리 저장소(`memory.sqlite3`, `sessions.sqlite3`, `analysis.sqlite3`, `identity.json`, `facts/`) | `git-common-dir`로 해석한 최상위 공통 루트 단일 인스턴스만 참조한다. 상시 사실과 휘발성 로그를 분리하고 시크릿 원문 저장을 금지한다. |
  | `.workspace-sessions/` | 세션 체크포인트(`state.json`), 요청 브리프(`briefs/`), 역할 RBAC(`explorer`/`evaluator`/`implementer`/`curator`), PID+TTL 동시성 잠금(`locks/`, 예: `merge-queue.lock`) | 최상위 공통 루트 단일 인스턴스에 위치한다. 세션 시작·부트스트랩 시 `workspace-runtime.sh recover`로 죽은 PID 잠금·만료 TTL 잠금·고아 `.workspace-tmp/`를 회수하고 손상된 JSON 상태를 격리한다. |

#### AI Agent 샌드박스 및 권한 경계

`hy-home.k8s` AI Agent 샌드박스는 공급자 네이티브 설정(`.claude/settings.json` deny 규칙, `.codex/config.toml` `sandbox_mode = "workspace-write"` 및 `network_access = false`, `.agents/hooks.json` fail-closed 쓰기 가드)과 함께 아래 4계층 OS 격리를 주문형 도구(`scripts/sandbox-run.sh`)로 제공한다.

1. **계층 1 — 파일시스템 경계**: OS 루트(`/`) 전체를 `--ro-bind / /` 읽기 전용으로 마운트하고, 활성 워크트리(또는 `--rw <path>`로 지정한 워크트리 내부 경로)와 명시적으로 허용된 `.workspace-tmp/<sid>`·`.workspace-sessions/<sid>`에만 쓰기를 허용한다. 워크트리 외부 경로 지정이나 `..` 탈출은 종료 코드 `2`로 즉시 거부한다.
2. **계층 2 — 시크릿 블라인드(`Secret-Blind`)**: 워크트리 및 공통 루트의 `.env`와 `.env.*`(`.env.example` 제외)를 `/dev/null` 읽기 전용 바인드로 마스킹하고, `secrets/` 및 호스트 자격 증명 디렉터리(`~/.ssh`, `~/.aws`, `~/.kube`, `~/.config/gh`, `~/.vault-token`, 공급자 인증 파일)를 빈 `tmpfs` 또는 `/dev/null`로 가린다. 환경변수는 `--clearenv`로 초기화한 뒤 최소 허용 목록(`PATH`, `HOME`, `USER`, `LANG`, `LC_ALL`, `TERM`, `TZ`, `HYK8S_SANDBOX=1`)만 주입한다.
3. **계층 3 — 네트워크 및 프로세스 격리**: 기본적으로 `--unshare-net`, `--die-with-parent`, `--new-session`을 적용해 비인가 외부 통신과 고아 프로세스를 차단한다. 네트워크 접근이 꼭 필요한 검증 단계에서만 명시적 `--allow-net` 옵션을 사용한다.
4. **계층 4 — 주문형 도구화(`Sandbox-as-a-Tool`) 및 셀프 테스트**: 상시 컨테이너 지연 없이 격리 실행이 필요한 명령만 `bash scripts/sandbox-run.sh -- <cmd>`로 실행하며, `bash scripts/sandbox-check.sh`가 양성·음성 5대 시나리오를 결정론적으로 검증한다.

#### 러너(Runner) 및 시크릿 경계

1. 워크트리 내부든 메인 체크아웃이든 `bash scripts/workspace-runtime.sh canonical-root`는 동일한 최상위 공통 루트를 반환한다.
2. 격리 실행 검증 예시는 다음과 같다.

   ```bash
   bash scripts/sandbox-run.sh -- sh -c 'test "$HYK8S_SANDBOX" = 1 && test -r .env.example'
   bash scripts/sandbox-check.sh
   bash scripts/workspace-runtime.sh recover
   ```

3. 병합 직렬화(`scripts/guarded-merge.sh`)는 `.workspace-sessions/locks/merge-queue.lock`을 획득한 뒤 로컬 `verify-fast.sh`, 독립 검수 `VERDICT: PASS`, 원격 CI 통과, 충돌 없음 및 `BEHIND` 아님을 확인한다.
4. `scripts/stop-verify-cleanup.sh`는 종료 직전 `.workspace-tmp/`를 완전 삭제하고 `verify-fast.sh`를 실행하며, 동일 실패 시그니처가 `2`회 이상 반복되면 종료 코드 `3`으로 진동 루프를 중단해 상위 모델 에스컬레이션을 유도한다.

#### 미지원·미관측 경계

- `bwrap`이 설치되지 않은 제한된 원격 CI 러너에서는 `verify-fast.sh`의 `sandbox-check` 게이트가 `SKIP`으로 보고되며, 이는 격리 통과로 간주하지 않는다.
- `scripts/sandbox-run.sh`는 Linux 커널 네임스페이스 기반이며 Windows 호스트는 대상이 아니다(Windows 저장소는 각 저장소 네이티브 격리 도구를 사용한다).
- `scripts/sandbox-check.sh` 통과는 로컬 호스트 `bwrap` 경계 동작을 입증하며, 공급자 클라우드 백엔드나 라이브 k3d 클러스터 권한 통제를 대체하지 않는다.

## 적용과 확인

### 확인 기준

`bash scripts/sandbox-check.sh`가 5/5 게이트(양성 실행·`.env.example` 읽기, 루트 외부 쓰기 차단, 시크릿 환경·`.env`·`secrets/` 블라인드, 네트워크 네임스페이스 격리, 공통 루트 해석 및 `.workspace-tmp/` 완전 삭제)를 통과하고, `bash scripts/verify-fast.sh`가 10/10 게이트를 통과하며, `shellcheck` 경고가 0건이어야 한다.

## 관계와 출처

### 관련 문서

| Promoted owner | Audience outcome | Operating surface |
| --- | --- | --- |
| N/A — no promoted owner | 개발자와 에이전트가 3대 런타임 폴더의 공통 루트 바인딩과 Linux `bwrap` 4계층 AI Agent 샌드박스를 일관되게 운영·검증한다. | `scripts/workspace-runtime.sh`, `scripts/sandbox-run.sh`, `scripts/sandbox-check.sh`, `scripts/verify-fast.sh` |

- [로컬 검증 환경 준비 가이드](./0001-local-validation-environment.md)
- [후크 인벤토리 가이드](./0004-hook-inventory.md)
- [Approval and Safety Policy](../04.quality/0002-approval-and-safety.md)
- [Context and Memory Policy](../../../.agents/governance/context-and-memory.md)

### 외부 근거

- Linux `bubblewrap` (`bwrap 0.11.1`) unprivileged mount/network namespace isolation behavior observed on `192.168.0.13` (`2027-01-03`).
- OWASP Agentic Security least-privilege and secret-blind execution principles adapted to `hy-home.k8s` local GitOps workflows.
