---
title: "로컬 검증 환경 준비 가이드"
version: "2.0.7"
type: "workspace/environment-spec"
status: "active"
owner: "platform"
updated: "2026-12-30"
artifact_id: "WS-ENV-0001"
scope:
  subject: "hy-home.k8s"
  layer: "workspace"
created: "2026-12-12"
---

# 로컬 검증 환경 준비 가이드

## 문서 개요

### 목적과 독자

로컬 QA나 Git hook을 실행하는 개발자와 검증 담당자가 대상 독자다. 독자는
현재 checkout, 계정이 소유한 환경 경로, 선택할 Python을 알고 있어야 한다.

이 가이드는 검토된 hash lock으로 checkout 밖의 Python 환경을 준비하고,
실제로 선택된 interpreter·도구 identity를 확인하도록 돕는다. 주된 학습 목적은
`how-to`다. 검증 의무와 결과 판정은 [Quality Policy](../04.quality/0001-quality.md)가
소유한다.

**Boundaries**

이 절차는 로컬 환경 준비에 한정한다. [Git Policy](../03.process/0004-git.md)는
hook 연결과 `hyhome.validationVenv`의 fail-closed 조건을,
[scripts README](../../../scripts/README.md)는 QA 진입점과 실행 범위를
소유한다. [Codex provider note](../../../.codex/provider.md)와
[Claude provider note](../../../.claude/provider.md)는 각자의 native
sandbox·permission 설정을 소유한다. 이 가이드는 비밀 값, live cluster
상태나 provider-native 실행 결과를 다루지 않는다. 지원 제공자는 Claude, Codex, Antigravity 세 가지다. Antigravity의 native 훅·서브에이전트 프로젝션 계약과 관측 한계는 [Antigravity provider note](../../../.agents/providers/antigravity/provider.md)가 소유한다. 필요하지 않은 별도 제품 sandbox는 만들지 않는다.

## 내용 계약

### 본문과 규칙

#### 지원 OS 및 툴체인 매트릭스

- 현재 checkout의 [검토된 hash lock](../../../.github/requirements/ci-validation.txt).
  헤더는 Python 3.14에서 생성되었다고 명시한다. 선택한 Python의 버전과
  실제 경로를 확인하고, lock과 대상 플랫폼에서 설치 가능한 wheel인지
  준비 단계에서 확인한다.
- 런타임 기준 버전. CI와 로컬이 같은 기준을 쓰며, 패치는 고정하지 않고 설치된
  최신을 쓴다. 기준을 올릴 때는 표의 적용 위치를 같은 변경에서 모두 바꾼다.
  [`tests/test_validation_tooling_ownership.py`](../../../tests/test_validation_tooling_ownership.py)가 README와 CI 계약 검사를 뺀
  위치의 일치를 검사하고, [CI 계약 검사](../../../scripts/validate-ci-python-contract.py)는 워크플로와의 일치를 스스로 검사한다.

  | 대상 | 기준 | 적용 위치 |
  | --- | --- | --- |
  | Python | 3.14 | [`.python-version`](../../../.python-version), CI 워크플로 4개([`ci.yml`](../../../.github/workflows/ci.yml)·[`pr-metadata.yml`](../../../.github/workflows/pr-metadata.yml)·[`cache-warm.yml`](../../../.github/workflows/cache-warm.yml)·[`upstream-versions.yml`](../../../.github/workflows/upstream-versions.yml)), [CI 계약 검사](../../../scripts/validate-ci-python-contract.py), [Ruff 대상](../../../.ruff.toml), [lock](../../../.github/requirements/ci-validation.txt), [루트 README](../../../README.md). |
  | Node | 26 | [`.node-version`](../../../.node-version), [`.nvmrc`](../../../.nvmrc), [pre-commit 설정](../../../.pre-commit-config.yaml)(nodeenv 제약으로 26 계열의 정확한 버전), [루트 README](../../../README.md). Node hook(markdownlint)이 사용한다. |
  | ECMAScript | ES2025 | 현재 JavaScript·TypeScript 파일이 없어 설정 파일도 없다. 처음 추가할 때 `target`과 lint의 언어 버전을 ES2025로 정한다. |

- 계정이 소유하고 group·other가 쓸 수 없는 checkout 바깥의 환경 경로.
  사용 가능한 `python3`, `pip` 또는 이미 설치된 `uv`가 필요하다.
- 필요한 도구 cache는 계정 소유 경로에 둔다. hook과 QA가 다른 Python이나
  shell 도구를 해석할 수 있으므로 가상환경 활성화 여부만으로 identity를
  판단하지 않는다.

#### AI Agent 샌드박스 및 권한 경계

[Approval and Safety Policy](../04.quality/0002-approval-and-safety.md)에 따라
자신의 계정 환경과 저장소 로컬 검증만 준비한다. 전역 Git 설정을 변경하거나
외부 서비스에 접근하기 전에 해당 행위의 현재 권한을 확인한다. 이 문서에 적힌
명령은 실행 증거 또는 별도의 승인 자체가 아니다.

#### 러너(Runner) 및 시크릿 경계

1. checkout에서 lock과 Python을 확인하고, checkout 바깥의 계정 소유
   환경 경로를 정한다. 다음 예시는 환경을 `$HOME/.venvs/hyhome-validation`에
   둔다. 이 경로의 기존 환경과 사용자 설정은 덮어쓰지 말고 먼저 확인한다.
2. 해당 경로에 환경을 만들고 hash lock을 설치한다. 먼저 `python3 --version`의
   minor가 `.python-version`과 같은지 확인하고, 다르면 그 버전의 Python을 직접 지정한다
   (예: `uv venv --python "$(cat .python-version)" "$HOME/.venvs/hyhome-validation"`). `umask`는 새 파일의
   group·other 쓰기를 막는다. `pip`가 제공되지 않는 Python이라면 이미 설치된
   `uv`의 `uv venv`와 `uv pip install --require-hashes`로 같은 lock을 설치할 수
   있다. 둘 중 실제 선택한 도구와 판본을 기록한다. `uv venv`가 만든 환경 루트의
   `.lock`은 group·other가 쓸 수 있으므로 설치를 마친 뒤 `chmod 644`로 고친다. 그대로 두면 hook이
   `HOOK-ENV`로 거부한다.

   ```bash
   python3 --version
   python3 -c 'import sys; print(sys.executable)'
   umask 022
   python3 -m venv "$HOME/.venvs/hyhome-validation"
   "$HOME/.venvs/hyhome-validation/bin/python" -m pip install \
     --disable-pip-version-check --only-binary :all: --require-hashes \
     --requirement .github/requirements/ci-validation.txt
   ```

3. 검증에 쓸 Python과 `pre-commit`의 실제 경로·판본, 환경 내부 파일과
   해석된 `python3` 실체(`$python_target`)의 소유자(실행 계정 또는 root)와
   쓰기 권한을 확인한다([`chained-hook.sh`](../../../scripts/githooks/chained-hook.sh)의
   검사 조건과 동일하게 symlink 자체는 제외한다). 선택한 환경의 경로,
   lock revision, interpreter와 도구 identity를 소유 Task에 기록한다. QA의
   Python gate는 호출한 interpreter를 사용하지만 shell validator는 닫힌
   시스템 `PATH`를 사용하므로 두 identity를 구분한다.

   ```bash
   "$HOME/.venvs/hyhome-validation/bin/python" -c 'import sys; print(sys.executable)'
   "$HOME/.venvs/hyhome-validation/bin/python" --version
   "$HOME/.venvs/hyhome-validation/bin/pre-commit" --version
   stat -c '%U %a %n' "$HOME/.venvs/hyhome-validation"
   python_target="$(realpath -e -- "$HOME/.venvs/hyhome-validation/bin/python3")"
   find "$HOME/.venvs/hyhome-validation" "$python_target" ! -type l \( -perm /022 -o \( ! -uid "$(id -u)" ! -uid 0 \) \) -print
   ```

4. hook에서 이 환경을 쓸 때는 [Git Policy](../03.process/0004-git.md)의
   `hyhome.validationVenv` 연결 절차와 fail-closed 조건을 확인한다. QA는
   [scripts README](../../../scripts/README.md)의 현재 변경 입력에 맞는 진입점을
   선택한다. lock이 바뀌면 기존 환경을 그대로 재사용하지 말고 새 lock으로
   재구성한 뒤 identity와 선택된 검사를 다시 확인한다.

#### 미지원·미관측 경계

- `ensurepip` 또는 `pip`가 없다면 이미 설치된 `uv`의 동일 hash lock 설치
  경로를 사용하거나 환경 담당에게 도구 준비를 요청한다.
- 환경의 `bin/python`이 가리키는 시스템 Python의 minor 버전이 바뀌면(예: OS
  업그레이드) 설치된 패키지를 불러오지 못한다. 환경을 새로 만든다.
- hash 또는 wheel 설치가 실패하면 lock·Python·플랫폼의 조합을 확인한다.
  hash 검사를 끄거나 다른 미고정 의존성을 섞지 않는다.
- `HOOK-ENV`는 Git option 누락, checkout 안의 환경, 실행 파일 누락,
  소유자 또는 mode 불일치 중 하나를 뜻한다. 정확한 조건은
  [Git Policy](../03.process/0004-git.md)가 소유한다.
- `STYLE-TOOL`/`NONSTYLE-TOOL`은 선택한 Python의 `pre_commit` module
  부재 등을 확인할 신호다. QA의 자세한 진단은
  [scripts README](../../../scripts/README.md)를 따른다.

환경 오류가 있으면 해당 검증을 실패 또는 미실행으로 기록하고 환경을
재구성한 뒤 같은 입력으로 다시 검사한다. 권한·설정·live 접근 문제가 있으면
그 대상 작업만 중단하고 [Approval and Safety Policy](../04.quality/0002-approval-and-safety.md)의
담당자에게 넘긴다. 문서나 합성 검사의 성공을 native 실행 관측으로 대체하지 않는다.

## 적용과 확인

### 확인 기준

checkout 밖의 계정 소유 환경에서 lock 설치가 성공하고, 기록한 interpreter와
`pre-commit` 경로가 실제 선택된 실행 파일과 일치한다. lock만 존재하거나
환경만 만들어진 상태는 QA PASS가 아니다. 실제 QA 결과는 명령·입력·환경과
함께 해당 Task에 따로 기록한다.

## 관계와 출처

### 관련 문서

| Promoted owner | Audience outcome | Operating surface |
| --- | --- | --- |
| N/A — no promoted owner | 개발자와 검증 담당자가 동일 lock과 실제 interpreter identity로 로컬 검증 환경을 준비한다. 원래 Spec·Plan의 승인 범위와 이번 요청의 실행 권한은 Task에서 구분한다. | 이 checkout의 로컬 Python 검증 환경과 Git hook 연결 전 준비 |
