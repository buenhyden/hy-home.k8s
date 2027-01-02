#!/usr/bin/env bash
# check-anti-tamper.sh — Deterministic reward-hacking & lint/test suppression guard (#17)
# Usage: bash scripts/check-anti-tamper.sh [--base <ref>] [--staged] [--help]
#
# Scans added diff lines (plus untracked non-ignored files in default mode) outside
# tests/fixtures/ and docs/98.archive/ for unapproved lint/type suppression directives,
# kube-linter ignore-all annotations, markdownlint-disable, or test skips without an
# explicit `anti-tamper-allow:` rationale comment. Fails closed (exit 2) on violations or git errors.
set -eu

MODE="worktree"
BASE_REF="main"

usage() {
  cat <<'EOF'
Usage: bash scripts/check-anti-tamper.sh [--base <ref> | --staged]

Checks added diff lines (and untracked files in default mode) for reward-hacking / suppression patterns:
  - Code files: # noqa / # type: ignore / # shellcheck disable= / kube-linter.io/ignore-all / @unittest.skip / pytest.mark.skip / .skipTest(
  - Markdown files: <!-- markdownlint-disable
Lines with an explicit `anti-tamper-allow:` justification are exempt.
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
  --base)
    if [ "$#" -lt 2 ]; then
      printf 'ERR ANTI-TAMPER-ARG: --base requires a Git ref.\n' >&2
      exit 2
    fi
    shift
    MODE="base"
    BASE_REF="$1"
    ;;
  --staged)
    MODE="staged"
    ;;
  -h | --help)
    usage
    exit 0
    ;;
  *)
    printf 'ERR ANTI-TAMPER-ARG: unknown argument "%s".\n' "$1" >&2
    exit 2
    ;;
  esac
  shift
done

SCRIPT_DIR="$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)"
ROOT_DIR="$(CDPATH='' cd -- "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"

case "$MODE" in
staged)
  if ! diff_out="$(git diff --cached --unified=0 --no-color -- . ':!tests/fixtures' ':!docs/98.archive' ':!scripts/check-anti-tamper.sh')"; then
    printf 'ERR ANTI-TAMPER-GIT: failed to read staged diff.\n' >&2
    exit 2
  fi
  ;;
base)
  if ! git rev-parse --verify "${BASE_REF}^{commit}" >/dev/null 2>&1; then
    printf 'ERR ANTI-TAMPER-GIT: base ref "%s" does not resolve to a commit.\n' "$BASE_REF" >&2
    exit 2
  fi
  if ! diff_out="$(git diff --unified=0 --no-color "${BASE_REF}...HEAD" -- . ':!tests/fixtures' ':!docs/98.archive' ':!scripts/check-anti-tamper.sh')"; then
    printf 'ERR ANTI-TAMPER-GIT: failed to diff against base "%s".\n' "$BASE_REF" >&2
    exit 2
  fi
  ;;
*)
  if ! diff_out="$(git diff HEAD --unified=0 --no-color -- . ':!tests/fixtures' ':!docs/98.archive' ':!scripts/check-anti-tamper.sh')"; then
    printf 'ERR ANTI-TAMPER-GIT: failed to read worktree diff against HEAD.\n' >&2
    exit 2
  fi
  ;;
esac

CODE_PATTERN='(# *noqa\b|# *type:[[:space:]]*ignore\b|# *shellcheck[[:space:]]+disable=|kube-linter\.io/ignore-all|@unittest\.skip|pytest\.mark\.skip|\.skipTest\()'
MD_PATTERN='<!-- *markdownlint-disable'

violations=0
inspected=0

check_line() {
  file_path="$1"
  text_line="$2"
  inspected=$((inspected + 1))
  case "$file_path" in
  *.md)
    if printf '%s\n' "$text_line" | grep -qE "$MD_PATTERN"; then
      if ! printf '%s\n' "$text_line" | grep -q 'anti-tamper-allow:'; then
        printf '[FAIL] anti-tamper: %s -> %s\n' "$file_path" "$text_line" >&2
        violations=$((violations + 1))
      fi
    fi
    ;;
  *)
    if printf '%s\n' "$text_line" | grep -qE "$CODE_PATTERN"; then
      if ! printf '%s\n' "$text_line" | grep -q 'anti-tamper-allow:'; then
        printf '[FAIL] anti-tamper: %s -> %s\n' "$file_path" "$text_line" >&2
        violations=$((violations + 1))
      fi
    fi
    ;;
  esac
}

if [ -n "$diff_out" ]; then
  current_file=""
  while IFS= read -r line; do
    case "$line" in
    "+++ b/"*)
      current_file="${line#+++ b/}"
      ;;
    "+"*)
      case "$line" in
      "+++"*) continue ;;
      esac
      check_line "$current_file" "${line#+}"
      ;;
    esac
  done <<EOF
$diff_out
EOF
fi

# In default worktree mode, also scan untracked non-ignored files
if [ "$MODE" = "worktree" ]; then
  untracked="$(git ls-files --others --exclude-standard -- . ':!tests/fixtures' ':!docs/98.archive' ':!scripts/check-anti-tamper.sh')"
  if [ -n "$untracked" ]; then
    while IFS= read -r ufile; do
      [ -f "$ufile" ] || continue
      file_label="$ufile"
      while IFS= read -r uline || [ -n "$uline" ]; do
        check_line "$file_label" "$uline"
      done <"$ufile"
    done <<EOF
$untracked
EOF
  fi
fi

if [ "$violations" -ne 0 ]; then
  printf 'ERR ANTI-TAMPER: %d unapproved suppression/skip addition(s). Fix the root cause instead of suppressing checks, or document an explicit anti-tamper-allow: reason.\n' "$violations" >&2
  exit 2
fi

printf 'PASS anti-tamper (0 violations, %d line(s) inspected)\n' "$inspected"
