---
title: "Main Release Preparation"
version: "3.1.1"
type: "workspace/process-policy"
status: "active"
owner: "platform"
updated: "2026-12-31"
artifact_id: "WS-PRC-0005"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-13"
---

# Main Release Preparation

## 문서 개요

### 목적과 독자

이 런북은 Main Release Preparation 작업이나 장애를 수행·복구할 운영자와 검토자에게 실제 절차를 제공한다. 시작 조건은 [Trigger](#trigger)에 기록한다.

### 책임과 적용 범위

규칙은 [규범 규칙 표](#규범-규칙-표)에, 집행과 승인 흐름은 [상태 전이 및 승인 절차](#상태-전이-및-승인-절차)에, 예외와 한계는 [예외 처리 및 만료 규칙](#예외-처리-및-만료-규칙)에 둔다.

<a id="trigger"></a>

이 Runbook은 main의 검토된 변경을 정규 `CHANGELOG.md`에 기록하고 한
생산자로 SemVer tag와 GitHub Release를 준비하는 순서를 제공한다.

main에 통합된 공개 계약 변경을 릴리스하려는 경우 사용한다.

<a id="targets"></a>

릴리스는
저장소의 공개 계약 이력이다. k3d·ArgoCD·OpenBao의 배포 완료나 live 검증을
증명하지 않는다. 계약은 이 Runbook과 `scripts/release.py`가 소유하며,
실제 실행 증적은 해당 변경의 Task가 소유한다.

관련 문서: [`CHANGELOG.md`](../../../CHANGELOG.md), [`scripts/release.py`](../../../scripts/release.py)

## 내용 계약

### 본문과 규칙

#### 규범 규칙 표

<a id="preflight"></a>

- **Type**: Repository release preparation and publication
- **Executor**: 검토된 main revision과 원격 Release 권한을 확인한 운영자,
  또는 version과 asset을 명시한 운영자의 현재 요청에 따라 행동하는 agent
- **Boundary**: PR 준비와 로컬 검사는 저장소 작업이다. tag·Release 게시,
  원격 설정·자산 조작은 대상과 승인 출처가 확인된 operator 단계다. 게시의
  별도 승인은 그 운영자 요청이며, operator 승인 경로로 해당 Task에 기록한다.

Python과 구현의 trusted resolver가 받아들이는 `git`, `git-cliff`, `gh`
도구를 사전에 확인한다. 일반 PATH에서 명령이 보이는 것만으로 이 조건이
충족되지는 않는다. 특히 `git-cliff`의 사용자별 NVM 경로는 신뢰 경로로 받아들여지지
않는다. 운영자는 실제 도구 설치와 신뢰 경로를
준비하고 해당 릴리스 Task에 관측 결과를 기록한다. 환경 미확보는 그 실행의
`DEFER`이며 업무 기한이나 검증 reserve 승인으로 바꾸지 않는다.

관련 문서: [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml), [Main protection ruleset](../../../.github/rulesets/main-protection.md), [WS-ADR-0006](../02.architecture/02.decisions/0006-local-qa-and-semver-release-ownership.md), [WS-ADR-0007](../02.architecture/02.decisions/0007-single-main-trunk-branch-strategy.md)

먼저
[Git Policy](0004-git.md)와
[Quality Policy](../04.quality/0001-quality.md)를 읽고,
실제 main commit·기존 tag/Release·release 설정을 확인한다.

#### 상태 전이 및 승인 절차

<a id="procedure"></a>

번호는 아래 절차 표의 단계와 같다.

<!-- DIAGRAM:START id="release-publication-flow" type="process"
mermaid:
flowchart LR
  SCOPE["1 범위 검토<br/>호환성 영향"]
  PREPARE["2 준비 PR<br/>CHANGELOG"]
  CHECK["3 검사와 리뷰<br/>main SHA 확정"]
  REMOTE{"4 원격 상태와<br/>승인 일치"}
  PUBLISH["5 게시<br/>운영자 승인 후"]
  STOP["게시 중단<br/>원인 기록"]
  VERIFY["6 원격 재조회<br/>Task 기록"]
  NEXT["다음 버전에서<br/>정정"]
  SCOPE ==> PREPARE
  PREPARE ==> CHECK
  CHECK ==> REMOTE
  CHECK -.->|"실패 · 미실행"| STOP
  REMOTE ==>|"예"| PUBLISH
  REMOTE ==>|"아니오"| STOP
  PUBLISH ==> VERIFY
  VERIFY -.->|"오류 발견"| NEXT
  VERIFY -.->|"불일치 · 결과 없음"| STOP
-->

![릴리스는 범위 검토, CHANGELOG 준비 PR, 검사와 리뷰, 원격 상태와 승인 확인을 거쳐 운영자 승인 후 게시하고 재조회한다. 검사가 실패하거나 실행되지 않은 경우, 원격 상태나 승인이 다른 경우, 게시 결과가 다르거나 관측되지 않는 경우에는 중단하고, 게시 뒤 오류는 다음 버전에서 정정한다](../02.architecture/03.diagrams/release-publication-flow.svg)

<!-- DIAGRAM:END -->

| Step | Action | Expected Result | On Failure |
| --- | --- | --- | --- |
| 1 | main에 통합된 범위와 공개 호환성 영향을 검토한다. 지원 CLI/options, JSON Schema, 문서 profile/frontmatter, GitOps desired state, 외부 서비스 인터페이스의 변경을 분류한다. | 릴리스 범위와 실제 변경 근거가 Task/PR에 연결된다. | 기존 릴리스의 공개 계약이나 배포 결과를 추측해야 한다. |
| 2 | main에서 `release/vX.Y.Z` 브랜치를 만들고 release tool의 `prepare` preview로 제안 내용을 확인한 뒤, 명시적 `--write`로 정규 `CHANGELOG.md`를 작성해 release-preparation PR을 연다. 1.0 이후 breaking/additive compatible/compatible fix는 major/minor/patch다. 첫 0.y는 운영자가 version과 호환성 약속을 명시한다. | 릴리스 노트가 실제 통합 내용에 대응한다. | 검토된 준비 PR 없이 다른 산출물로 정규 이력을 대신하려 한다. |
| 3 | 변경 입력에 해당하는 focused·affected·exact-index 및 명명된 목적·보안 단위 검사를 수행하고 로컬 커밋 직전 최종 index의 필수 lint·format을 확인한다. 오래 걸리는 full/ci 일괄 검사와 blanket unit discovery는 완료 조건으로 실행하지 않는다. semantic review 결과, 별도 PR SHA/run의 hosted `ci-summary` 및 `style-pr`에서 선택된 style·affected purpose 결과와 정상 PR/merge 결과를 확인한다. 현재 hosted 선택과 fail-closed 집계는 [QUAL-R006](../04.quality/0001-quality.md#requirements)과 [WS-ADR-0017](../02.architecture/02.decisions/0017-affected-pr-gitops-validation.md)을 따른다. | Task에 서로 다른 입력의 결과, 도구, 승인 경계와 최종 main SHA가 기록된다. | 선택된 필수 검사 실패, `NOT_RUN`, 중요한 리뷰 finding, 또는 SHA 불일치가 있다. |
| 4 | 게시 직전 현재 main commit, 해당 SemVer tag의 부재(같은 tag가 있으면 대상이 같아도 `RELEASE-TAG-COLLISION`이며 재개 경로가 없다)와 남은 draft Release 유무, 변경된 승인 조건을 원격에서 확인한다. | 정확한 대상과 재시도 가능 조건이 확정된다. | 기존 tag를 이동해야 하거나 remote 설정·권한이 미관측이다. |
| 5 | release tool의 `publish` preview를 읽고, 원격 대상·승인·자산을 대조한 운영자, 또는 version과 asset을 명시한 운영자의 현재 요청에 따라 같은 대조를 마친 agent가 operator-approved 단계로 `--execute`를 사용한다. 구현은 정확한 main commit에서 추출한 `CHANGELOG.md`의 릴리스 노트와 모든 자산을 한 draft의 tag·target·prerelease 상태에 묶어 검증한 뒤 게시한다. 게시 후에도 같은 필드·본문과 자산을 재조회한다. immutable Release 설정이 실제 활성이라면 자산 확인 후에만 게시한다. | 하나의 SemVer tag와 Release가 검토된 main commit에 연결된다. | 승인 범위, main blob, 노트 본문, 자산, draft/게시 상태 또는 원격 설정이 다르다. |
| 6 | tag 대상, Release 상태, `CHANGELOG.md`가 반영된 main SHA를 다시 읽고 Task에 관측 사실을 기록한다. | publish 결과 또는 `DEFER` 원인이 한 owner에 남는다. | 원격 결과가 없으면 로컬 파일로 성공을 추정한다. |

준비 PR의 문서·링크·상태와 실제 index는 해당 Task의 local QA 증거로
검증한다. 아래는 구현된 `scripts/release.py`의 CLI이며, 현재 소스와
`--help`, `prepare --help`, `publish --help`에서 확인했다. 도움말 확인은
prepare 실행이나 원격 게시 성공을 증명하지 않는다.
`prepare`와 `publish`의 기본형은 읽기 전용 preview다.

GitHub는 125,000자를 넘는 Release 본문을 거부한다. 절이 그 이하이면 본문은 절
그대로이고, 넘으면 publish는 절 heading, `###` group별 항목 수와 tag 시점
`CHANGELOG.md` 링크로 된 요약을 본문으로 쓴다. publish preview는 `body_chars`와
`body=section|summary`로 이를 미리 보여 준다.

```bash
python3 scripts/release.py --root . prepare --version vX.Y.Z
python3 scripts/release.py --root . prepare --version vX.Y.Z --write
python3 scripts/release.py --root . publish --version vX.Y.Z --asset dist/<file>
```

`prepare --write`는 `release/vX.Y.Z` 브랜치에서만 정규 CHANGELOG를
작성한다. 게시 입력은 version, 깨끗한 정확한 local/remote main SHA, 저장소
identity, 그 SHA가 가리키는 main `CHANGELOG.md` blob의 section, tag 충돌
부재, `dist/`(Git 제외) 또는 `release-assets/` 아래의 일반 파일인 자산(최대 32개, 파일당 256 MiB, 합계 512 MiB, 파일 이름 중복 없음)을 확인해야 한다. 작업 트리에
우연히 남은 다른 CHANGELOG bytes는 main blob의 대체 입력이 아니다.

유효한 기존 SemVer tag가 하나도 없는 최초 릴리스(현재 원격에는 SemVer tag가 없으며, 2026-12-12 이력 초기화 전의 tag는 남아 있지 않음)에는 운영자가 첫 버전을
선택했다는 사실을 `prepare`와 `publish` 모두에서 명시적
`--initial-version`으로 전달한다. 이후 릴리스에서 이 flag는 거부된다.
`CHANGELOG.md`에 남아 있는 `[0.1.0]` 절은 tag가 없는 이력 초기화 전의 절이다.
`publish --version v0.1.0`은 `prepare` 없이도 이 옛 절을 그대로 게시할 수 있으므로,
`v0.1.0`을 쓰려면 검토된 PR에서 이 절을 먼저 지우고 `prepare`한다. 다른 version을
쓰면 새 절이 위에 추가되고 이 절은 tag 없이 남는다.
최초 릴리스의 preview와 쓰기/게시 형식은 다음과 같다.

```bash
python3 scripts/release.py --root . prepare --version vX.Y.Z --initial-version
python3 scripts/release.py --root . prepare --version vX.Y.Z --initial-version --write
python3 scripts/release.py --root . publish --version vX.Y.Z --initial-version --asset dist/<file>
```

다음 `--execute` 명령은 operator-approved 단계다. **별도 승인과 원격 검증
후** 운영자, 또는 version과 asset을 명시한 운영자의 현재 요청에 따라 agent가
실행한다. 별도 승인은 그 요청이며 operator 승인 경로로 Task에 기록하고, 원격
검증은 바뀌지 않는다.

```bash
python3 scripts/release.py --root . publish --version vX.Y.Z --asset dist/<file> --execute
```

최초 릴리스를 실제 게시할 때만 위 `--execute` 명령에도
`--initial-version`을 함께 전달한다. 이 flag는 승인 자체나 첫 버전의
적합성 증거가 아니며, 운영자의 선택·검토 결과를 Task에 별도로 남긴다.

게시 후에는 GitHub의 tag ref, Release target·draft·prerelease 상태와
릴리스 노트 본문, 자산 이름·내용 상태를 직접 확인한다.
원격 조회가 없으면 그 단계는 `DEFER`다. CLI 옵션과 동작이 실제 구현에서
달라지면 이 절차를 먼저 수정한다.

#### 예외 처리 및 만료 규칙

변경의 필수 로컬 검사가 실패했거나 미실행이고, operator 승인이나 원격 대상이
불확실하면 게시 단계에서 멈춘다.

- 현재 main commit과 release-preparation PR의 reviewed diff
- 실제 로컬 check receipt와 semantic review 결과가 붙은 Task
- GitHub tag ref, Release draft/published 상태와 필요한 자산 목록
- 정규 main `CHANGELOG.md`

GitHub의 표시와 정적 workflow 설정은 서로 다른 입력이다. 실제 게시 여부는
해당 원격 ref와 Release 관측으로만 판정한다.

릴리스 준비·게시의 연락 담당자는 [운영 담당자](../../05.operations/README.md#owners)에 기록한다.
담당자 지정은 현재 요청의 게시 승인이나 원격 대상 확인을 대신하지 않는다.
원격 결과가 불명확하거나 승인 범위가 달라지면 게시를 멈추고 해당 담당자에게
현재 Task의 사실과 필요한 결정을 전달한다.

게시 전에는 준비 PR에서 승인 범위에 해당하는 `CHANGELOG.md` 변경을 원래 main
내용과 대조해 되돌리고 preview를 다시 실행한다. 이미 main에 통합한 준비 변경은
아래 후속 정정 커밋(forward corrective commit) 절차를 사용한다. 게시 이후의 정정은 다음 승인된
버전에 반영하고 기존 태그와 Release 이력을 보존한다.

준비 PR의 내용 오류는 forward corrective commit으로 고친다. 이미 게시된
SemVer tag를 이동하거나 덮어쓰지 않는다. 게시 후 정정이 필요한 경우
operator가 새 버전의 범위와 승인·회복 경로를 결정하고, 원래 Task와
Release 이력을 보존한다. 원격 결과가 불명확하면 재시도 전에 동일 대상
존재 여부부터 조회한다.

## 관계와 출처

### 관련 문서

| Promoted owner | Trigger or control | Evidence or recovery owner |
| --- | --- | --- |
| N/A — no promoted owner | Reviewed main release-preparation PR, one SemVer producer and external publication boundary | Release Task and observed GitHub Release/tag |
