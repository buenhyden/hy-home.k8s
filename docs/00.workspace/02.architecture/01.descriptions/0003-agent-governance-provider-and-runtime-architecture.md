---
title: "에이전트 거버넌스·제공자·런타임 아키텍처"
version: "1.0.1"
type: "workspace/architecture-description"
status: "active"
owner: "platform"
updated: "2026-12-31"
artifact_id: "WS-AD-0003"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-30"
---

# 에이전트 거버넌스·제공자·런타임 아키텍처

## 내용 계약

### 본문과 규칙

#### 이해관계자와 관심사

이 문서는 세 지원 제공자(Claude, Codex, Antigravity)가 공유하는 중립 에이전트 거버넌스(`.agents/`), 제공자별 바인딩·프로젝션·훅 가드, 그리고 Git 제외 공유 런타임 저장소(`.workspace-memory/`)의 아키텍처를 설명한다. 에이전트 실행 규칙의 정본은 [.agents/governance/](../../../../.agents/README.md)가 소유하며, 제공자별 네이티브 동작과 관측 한계는 각 제공자 노트([Claude](../../../../.claude/provider.md), [Codex](../../../../.codex/provider.md), [Antigravity](../../../../.agents/providers/antigravity/provider.md))가 소유한다.

- **거버넌스 관리자(`governance-steward`)**: 중립 역할·스킬 레지스트리와 3개 제공자 프로젝션의 정합성을 권한 확대 없이 유지한다.
- **에이전트 세션(Claude / Codex / Antigravity)**: 공통 역할·스킬을 읽고 요청 브리프·쓰기 가드·승인 경계 안에서 작업한다.
- **품질 엔지니어(`quality-engineer`)·검토자(`code-reviewer`)**: 정적 프로젝션, 페어 스킬 평가 증거, 제공자 런타임 관측을 엄격히 구분한다.
- **작업 시스템 통합 개요**: [WS-AD-0001](./0001-workspace-agent-governance-platform.md).

##### Lifecycle Traceability

| Upstream requirement | Quality attribute or boundary | ADR / Spec |
| --- | --- | --- |
| [REQ-0003-FR-0001](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 공통 에이전트·스킬·규칙·훅·워크플로 단일 정본 소유권 | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |
| [REQ-0003-FR-0002](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 얇은 제공자 게이트웨이·어댑터(공통 정책 복사 금지) | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md), [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |
| [REQ-0003-FR-0003](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 스킬 출처 구분 및 미보유 스킬 실행 불가 경계 | [WS-ADR-0004](../02.decisions/0004-common-knowledge-and-prompt-surfaces.md) |
| [REQ-0003-FR-0004](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 작업 범위별 역할·승인 소유자 연결 | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-FR-0005](../../../01.requirements/0003-workspace-agent-governance-platform.md) | Task 지속 증거와 임시 체크포인트 분리 | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-FR-0007](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 최소 권한·시크릿 비노출·보호 행위 승인 경계 | [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |
| [REQ-0003-FR-0008](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 레지스트리 승인 3개 제공자 표면만 프로젝션 | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-FR-0009](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 정적 메타데이터 정합성과 인증 런타임 관측 분리 | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-FR-0010](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 역할·스킬 기계 레지스트리의 권한·중단·인계 단일 경계 | [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md), [WS-ADR-0015](../02.decisions/0015-registry-schema-version-semver.md) |
| [REQ-0003-FR-0011](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 무진전 중단·안전 체크포인트·압축·재개·에스컬레이션 | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-FR-0022](../../../01.requirements/0003-workspace-agent-governance-platform.md) | `.workspace-memory/` 공유 저장소와 Task 지속 증거 분리 | [WS-ADR-0014](../02.decisions/0014-work-residue-ledger-amendment.md) |
| [REQ-0003-FR-0025](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 위험·신뢰·감독·승인·추적·평가 의무의 현행 소유자 검증 | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-FR-0026](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 정적 선언과 제공자 런타임 증거 분리 | [WS-ADR-0005](../02.decisions/0005-agent-contract-and-resource-ownership.md) |
| [REQ-0003-FR-0031](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 페어 스킬 평가(`noSkill`/`withSkill`) 및 단일 집계 정본 | [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) |
| [REQ-0003-FR-0032](../../../01.requirements/0003-workspace-agent-governance-platform.md) | `.agents/knowledge/glossary.md` 공통 용어 정본 | [WS-ADR-0012](../02.decisions/0012-repository-vocabulary-in-knowledge-surface.md), [WS-ADR-0018](../02.decisions/0018-shared-vocabulary-and-workspace-ownership.md) |
| [REQ-0003-NFR-0001](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 레지스트리 파생 역할·어댑터 수 및 평가 기반 모델 적합성 | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |
| [REQ-0003-IF-0002](../../../01.requirements/0003-workspace-agent-governance-platform.md) | 외부 역할 카탈로그 비권위 출처 경계 | [WS-ADR-0001](../02.decisions/0001-authority-first-sdlc-and-agent-governance-convergence.md) |

#### 제어 평면 및 시스템 경계

에이전트 아키텍처는 **중립 거버넌스 코어(`.agents/`)**, **3개 제공자 어댑터·프로젝션**, **공유 요청 브리프·쓰기 가드**, **Git 제외 로컬 런타임 저장소(`.workspace-memory/`)** 의 4개 계층으로 분리된다. Gemini CLI와 로컬 어댑터는 지원 대상이 아니다.

```mermaid
flowchart TB
  subgraph Core["중립 거버넌스 코어 (.agents/)"]
    REG["roles/registry.json<br/>(역할·권한 클래스·스킬·핸드오프)"]
    GOV["governance/<br/>(execution · context · model · A-half SAFE)"]
    KNOW["knowledge/ & prompts/ & workflows/<br/>(공통 용어집 · 도메인 팩트 · work-lifecycle)"]
    SKL["skills/<br/>(공통 SKILL.md 패키지)"]
    EVAL["evaluations/<br/>(task · baseline · with-skill · score · results)"]
  end
  subgraph Providers["제공자 어댑터 및 프로젝션 (정적 설정)"]
    CL["Claude<br/>.claude/{bindings,settings,agents,skills,hooks}"]
    CX["Codex<br/>.codex/{bindings,config,hooks,agents,rules}"]
    AG["Antigravity<br/>.agents/{providers/antigravity,hooks.json,agents}"]
  end
  subgraph Guard["공유 훅 가드 및 런타임 저장소"]
    BR["request_brief.py + provider_write_guard.py<br/>(.git/request-briefs/)"]
    MEM[".workspace-memory/ (Git 제외)<br/>identity.json · memory.sqlite3<br/>sessions.sqlite3 · analysis.sqlite3<br/>runtime/forecast.sqlite3"]
  end
  REG --> CL
  REG --> CX
  REG --> AG
  SKL --> CL
  SKL --> CX
  SKL --> AG
  GOV --> Core
  CL -->|"PreToolUse / UserPromptSubmit"| BR
  CX -->|"PreToolUse / UserPromptSubmit"| BR
  AG -->|"PreToolUse / PreInvocation (antigravity_hook.py)"| BR
  CL -.->|"session_capture / workspace_memory"| MEM
  CX -.->|"session_capture / workspace_memory"| MEM
  AG -.->|"session_capture / workspace_memory"| MEM
```

| Architecture ID | Constraint | Affected Components |
| --- | --- | --- |
| AGT-ARCH-001 | `.agents/roles/registry.json`이 역할 ID, 4개 중립 권한 클래스, 핸드오프, 스킬 멤버십, 제공자 바인딩 경로의 단일 기계 정본이며, 제공자 바인딩은 중립 권한 상한을 초과할 수 없다 (`REQ-0003-FR-0010`). | `.agents/roles/registry.json`, `.claude/bindings.json`, `.codex/bindings.json`, `.agents/providers/antigravity/bindings.json`, `scripts/validate-agent-governance.py` |
| AGT-ARCH-002 | W/A 정책 분할(`SDLC-R036`)에 따라 에이전트 전용 실행·컨텍스트·모델·안전(`SAFE-R011/012/017~019`) 규칙은 `.agents/governance/`가 단독 소유하며, Git 공통·에이전트 전달 규칙(`GIT-R001~017`)은 `docs/00.workspace/03.process/0004-git.md`로 단일화된다. | `.agents/governance/`, `docs/00.workspace/03.process/0004-git.md`, `docs/99.templates/registry.json` (`policy_rule_ids`) |
| AGT-ARCH-003 | Antigravity의 런타임 제공자 ID는 `antigravity`이며 모델명(Gemini)은 별도 메타데이터다. `.agents/agents/*.md` 13개 전 역할이 클래스별 `tools`, `commandExecutionPolicy`, `subagent: true`를 정적 투영으로 채택했으나, 네이티브 런타임 강제 여부는 별도 실측 전까지 미관측(`unobserved`)으로 구분한다. | `.agents/providers/antigravity/provider.md`, `.agents/providers/antigravity/bindings.json`, `.agents/agents/*.md` |
| AGT-ARCH-004 | `.workspace-memory/`의 SQLite 저장소(`memory.sqlite3`, `sessions.sqlite3`, `analysis.sqlite3`, `runtime/forecast.sqlite3`)와 `identity.json`은 Git 제외 보조 상태이며, Task 상태·증거·승인·수용 판정이 아니다 (`CTX-R009`, `CTX-R022`, `CTX-R023`). | `scripts/workspace_memory.py`, `scripts/session_capture.py`, `scripts/session_analysis.py`, `scripts/work_forecast.py`, `scripts/work_observe.py` |
| AGT-ARCH-005 | 프로젝트 설정으로 제공자 네이티브 메모리를 비활성화하며, 원문 대화 전문이나 시크릿을 저장소·체크포인트에 기록하지 않는다 (`CTX-R009`, `SAFE-R014`). | `.claude/settings.json`, `.codex/config.toml`, `.agents/governance/context-and-memory.md` |

#### 구성 요소와 인터페이스

| Interface | Producer | Consumer | Contract | Failure |
| --- | --- | --- | --- | --- |
| 역할·스킬·프로젝션 검증 (`validate-agent-governance.py`) | `.agents/roles/registry.json`, 3개 제공자 `bindings.json`·프로젝션·훅 | 로컬 QA (`qa.py`), PR `style-pr` | [Agent Execution](../../../../.agents/governance/agent-execution.md), [Model Selection](../../../../.agents/governance/model-selection.md) | 권한 상한 초과, 미등록 스킬, 프로젝션·바인딩 불일치, 잘못된 훅 스키마를 fail-closed로 거절한다. |
| 요청 브리프·쓰기 가드 (`request_brief.py`, `provider_write_guard.py`, `antigravity_hook.py`) | 제공자 네이티브 훅 (`UserPromptSubmit`/`PreInvocation`, `PreToolUse`) | 쓰기·명령 도구 호출 | [Work Lifecycle](../../../../.agents/workflows/work-lifecycle.md#intake), [WS-ENV-0004](../../05.environment/0004-hook-inventory.md) | 브리프 미기록(`BRIEF-NOT-SHOWN`), 브랜치/정책 변경(`BRIEF-STALE`), 미허용 인자·워크스페이스 외부 경로는 `deny`를 반환한다. |
| 지식·용어 표면 (`validate-knowledge-surface.py`) | `.agents/knowledge/{README,domains,glossary,project-map}.md`, `01.project/0001-glossary.md` | 에이전트 탐색, 로컬 QA | [WS-ADR-0012](../02.decisions/0012-repository-vocabulary-in-knowledge-surface.md), [WS-ADR-0018](../02.decisions/0018-shared-vocabulary-and-workspace-ownership.md) | 용어 ID 중복, 정책 소유자 누락, 비허용 지식 파일 추가를 실패 처리한다. |
| 공유 런타임 저장소 (`workspace_memory.py`, `session_capture.py`, `session_analysis.py`, `work_forecast.py`, `work_observe.py`) | `.agents/config/shared-memory-contract.json`, `.agents/config/workspace-runtime-profile.json` | 대표 워크트리 세션 및 훅 | [Context and Memory](../../../../.agents/governance/context-and-memory.md) (`CTX-R009`, `CTX-R022`, `CTX-R023`) | 심볼릭 링크·경로 이탈·용량 초과 시 거절하며, `session_capture`는 stdout 오염 없이 비파괴 종료한다. |
| 페어 스킬 평가 표면 (`.agents/evaluations/`) | 실제 평가 사이클 (`task.md`, `baseline.md`, `with-skill.md`, `score.md`, `results.md`) | `quality-engineer`, 리뷰어 | [REQ-0003-FR-0031](../../../01.requirements/0003-workspace-agent-governance-platform.md), [WS-ADR-0006](../02.decisions/0006-local-qa-and-semver-release-ownership.md) | 출력 쌍이나 점수가 누락된 집계는 허용하지 않으며, 현재 관측 사이클 0건 갭을 그대로 보고한다. |

#### 실행·수명주기 관점

1. **세션 시작 및 요청 접수**: 제공자 훅(`SessionStart`, `UserPromptSubmit`/`PreInvocation`)이 `.git/request-briefs/`에 요청 영수증(프롬프트 해시, 현재 브랜치, `POLICY_FILES` 해시)을 기록하고 `session_capture.py`에 수명주기 행을 남긴다.
2. **브리프 표시 및 첫 변경 승인**: 에이전트는 사용자에게 목표·범위·유지·변경·질문·검증을 제시한 뒤 `request_brief.py record`로 영수증에 바인딩한다. 첫 변경은 비정책 파일에서 `provider_write_guard.py`가 승인(`admitted`)하며, 그 전에 브랜치나 `POLICY_FILES`가 바뀌면 `BRIEF-STALE`로 거절된다.
3. **권한·위임 경계**: Claude는 `.claude/skills/<id>` 일반 파일 미러 사본과 `disable-model-invocation: true`, Codex는 `.agents/skills/`와 sidecar 설정, Antigravity는 `.agents/skills/`(저장소 정책상 명시적 호출)와 `.agents/agents/`를 사용한다. Codex의 현재 ChatGPT 계정 모델 제한으로 인한 위임 `DEFER`와 호스트 `bwrap` 실패, Antigravity의 `tools` 정적 투영 대비 런타임 강제 미관측·세션 모델 상속 미관측 등 제공자별 런타임 한계는 각 제공자 노트가 정본으로 유지한다.
4. **압축·재개 및 메모리**: 긴 작업은 시크릿·원문 전문을 제외한 체크포인트와 `.workspace-memory/memory.sqlite3` 의사결정 맥락으로 재개하되, 실행 상태와 완료 증거는 항상 Stage 03 Task와 Git 이력에서 재관측한다.

#### 품질 속성 및 제약

| Quality attribute | Stimulus | Environment | Response | Measure |
| --- | --- | --- | --- | --- |
| 권한 격리 | 제공자 프로젝션이 역할 권한 클래스를 초과하려 함 | `registry.json` + 3개 제공자 `bindings.json` | 독립 권한 상한 검증이 정적 단계에서 즉시 거절 | `validate-agent-governance.py` 권한 확대 부정 테스트 PASS |
| 쓰기 가드 안전성 | 브리프 미기록 또는 워크스페이스 외부 쓰기 시도 | Claude/Codex/Antigravity `PreToolUse` | 가드가 `deny`(Antigravity는 fail-open 방지를 위해 exit 0 + `deny`) 반환 | `tests/`의 `request_brief`, `provider_write_guard`, `antigravity_hook` 테스트 PASS |
| 증거 분리 | 정적 프로젝션 검증 통과 | 저장소 정적 vs 제공자 런타임 | 정적 PASS를 네이티브 탐색·인증·샌드박스 강제로 승격하지 않음 | 각 제공자 노트의 관측 버전·날짜·`UNKNOWN`/`DEFER` 분리 기록 |
| 컨텍스트 무결성 | 다중 세션/워크트리 동시 접근 | `.workspace-memory/` SQLite 저장소 | 요청 단위 잠금·용량 상한·원자적 백업 교체 적용, 심볼릭 링크 미추적 | `workspace_memory`·`session_capture` 계약 테스트 PASS |

**트레이드오프**: 중립 코어(`.agents/`)와 3개 제공자 어댑터를 분리하면 프로젝션 정합성 검증이 필요하지만, 정책 본문 복사와 특정 벤더 종속을 막고 새 제공자 관측 한계를 투명하게 격리할 수 있다.

## 관계와 출처

### 관련 문서

- [WS-AD-0001 워크스페이스 작업 시스템 통합 아키텍처](./0001-workspace-agent-governance-platform.md)
- [공통 에이전트 거버넌스 README](../../../../.agents/README.md)
- [역할 책임 안내](../../../../.agents/roles/README.md)
- [Agent Execution Policy](../../../../.agents/governance/agent-execution.md)
- [Context and Memory Policy](../../../../.agents/governance/context-and-memory.md)
- [Model Selection Policy](../../../../.agents/governance/model-selection.md)
- [Claude 제공자 노트](../../../../.claude/provider.md)
- [Codex 제공자 노트](../../../../.codex/provider.md)
- [Antigravity 제공자 노트](../../../../.agents/providers/antigravity/provider.md)
- [후크 인벤토리](../../05.environment/0004-hook-inventory.md)

### 외부 근거

- [Antigravity hooks](https://antigravity.google/docs/hooks), [Antigravity subagents](https://antigravity.google/docs/subagents/) — Antigravity 훅 fail-open 특성 및 서브에이전트 필드 명세(2026-12-22 확인).
- Claude Code 및 OpenAI Codex 공식 훅·설정 문서는 각 제공자 노트의 외부 근거 표가 소유한다.
