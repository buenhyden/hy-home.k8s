#!/usr/bin/env bash
# verify-fast.sh — POSIX-compatible Shell native fast verification gate for hy-home.k8s (target <= 15s)
# Usage: sh scripts/verify-fast.sh [--allow-workspace-tmp] [--help]
#
# Runs deterministic K8s GitOps + POSIX Shell + zero-residual checks using only
# native infrastructure CLIs (kustomize, kubectl, kube-linter, conftest, shellcheck)
# without requiring Python or Node runtimes.
set -eu

ALLOW_WORKSPACE_TMP=0

usage() {
  cat <<'EOF'
Usage: sh scripts/verify-fast.sh [--allow-workspace-tmp] [--help]

Fast native verification for hy-home.k8s (target <= 15s):
  1. .workspace-tmp/ zero-residual check (exit 2 if present unless --allow-workspace-tmp)
  2. forbidden legacy agent paths check (exit 2 on .agent/, .gemini/, .cursor/,
     .windsurf/, .workspace/, .workspace-test/, docs/02.architecture/, GEMINI.md,
     AGENTS.override.md, CLAUDE.local.md, CODEX.md)
  3. kustomize build across all gitops/**/kustomization.yaml overlays
  4. kubectl apply --dry-run=client --validate=false on gitops/clusters/local
     (reported as SKIP when no API server is reachable)
  5. kube-linter lint --config .kube-linter.yaml gitops/
  6. conftest verify + conftest test against policy/conftest/
  7. shellcheck on tracked POSIX/bash shell scripts
  8. tracked root folder README.md drift & untracked root directory whitelist
  9. .agents/skills <-> .claude/skills mirror parity
 10. 4-layer AI Agent Sandbox self-test (scripts/sandbox-check.sh)
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
  --allow-workspace-tmp)
    ALLOW_WORKSPACE_TMP=1
    ;;
  -h | --help)
    usage
    exit 0
    ;;
  *)
    printf 'ERR verify-fast: unknown argument: %s\n' "$1" >&2
    usage >&2
    exit 2
    ;;
  esac
  shift
done

SCRIPT_DIR="$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)"
ROOT_DIR="$(CDPATH='' cd -- "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"

START_TS="$(date +%s)"
FAILURES=0
PASSED=0
SKIPPED=0

resolve_bin() {
  name="$1"
  fallback="${2:-}"
  if command -v "$name" >/dev/null 2>&1; then
    command -v "$name"
    return 0
  fi
  if [ -n "$fallback" ] && [ -x "$fallback" ]; then
    printf '%s\n' "$fallback"
    return 0
  fi
  return 1
}

step_pass() {
  printf '[PASS] %s\n' "$1"
  PASSED=$((PASSED + 1))
}

step_skip() {
  printf '[SKIP] %s\n' "$1"
  SKIPPED=$((SKIPPED + 1))
}

step_fail() {
  printf '[FAIL] %s: %s\n' "$1" "$2" >&2
  FAILURES=$((FAILURES + 1))
}

# 1. Ephemeral .workspace-tmp/ zero-residual check (both current worktree & canonical top-level root, #13)
CANONICAL_ROOT="$ROOT_DIR"
if [ -f "$SCRIPT_DIR/workspace-runtime.sh" ]; then
  CANONICAL_ROOT="$(bash "$SCRIPT_DIR/workspace-runtime.sh" canonical-root 2>/dev/null || printf '%s' "$ROOT_DIR")"
fi
if [ "$ALLOW_WORKSPACE_TMP" -eq 0 ]; then
  if [ -e "$ROOT_DIR/.workspace-tmp" ] || [ -e "$CANONICAL_ROOT/.workspace-tmp" ]; then
    printf '[FAIL] workspace-tmp-clean: .workspace-tmp/ still exists (checked %s and %s); delete all temporary files and remove .workspace-tmp/ before finishing.\n' "$ROOT_DIR" "$CANONICAL_ROOT" >&2
    exit 2
  fi
fi
step_pass "workspace-tmp-clean"

# 2. Forbidden legacy agent directories and instruction files (2B-R1).
# Only .agents/, .claude/, .codex/ and AGENTS.md, CLAUDE.md are allowed.
forbidden_found=""
for legacy_dir in .agent .gemini .cursor .windsurf .workspace .workspace-test docs/02.architecture; do
  if [ -e "$ROOT_DIR/$legacy_dir" ] || [ -L "$ROOT_DIR/$legacy_dir" ]; then
    forbidden_found="$forbidden_found $legacy_dir/"
  fi
done
legacy_files="$(find . -path ./.git -prune -o -path ./.worktrees -prune -o -path ./node_modules -prune -o -type f -print 2>/dev/null |
  grep -E '/(GEMINI\.md|AGENTS\.override\.md|CLAUDE\.local\.md|CODEX\.md)$' | sed 's|^\./||' | sort || true)"
for legacy_file in $legacy_files; do
  forbidden_found="$forbidden_found $legacy_file"
done
if [ -n "$forbidden_found" ]; then
  printf '[FAIL] forbidden-legacy-paths:%s\n' "$forbidden_found" >&2
  printf '       Move valid content into .agents/, .claude/, .codex/, AGENTS.md or CLAUDE.md, then delete these paths.\n' >&2
  exit 2
fi
step_pass "forbidden-legacy-paths"

# 3. Kustomize build across all gitops overlays
if KUSTOMIZE_BIN="$(resolve_bin kustomize /usr/local/bin/kustomize)"; then
  kustomize_count=0
  kustomize_err=0
  for kfile in $(find gitops -name kustomization.yaml -type f | sort); do
    kdir="$(dirname -- "$kfile")"
    kustomize_count=$((kustomize_count + 1))
    if ! "$KUSTOMIZE_BIN" build "$kdir" >/dev/null 2>&1; then
      printf '  kustomize build failed: %s\n' "$kdir" >&2
      kustomize_err=1
    fi
  done
  if [ "$kustomize_count" -eq 0 ]; then
    step_fail "kustomize-build" "no gitops/**/kustomization.yaml files found"
  elif [ "$kustomize_err" -ne 0 ]; then
    step_fail "kustomize-build" "one or more overlays failed to render"
  else
    step_pass "kustomize-build ($kustomize_count overlays)"
  fi
else
  step_fail "kustomize-build" "kustomize binary not found in PATH"
fi

# 4. kubectl client-side dry-run on rendered local cluster entrypoint.
# Client dry-run still needs API discovery for CRDs; without a reachable API
# server the gate reports SKIP instead of a false failure.
if [ -n "${KUSTOMIZE_BIN:-}" ] && KUBECTL_BIN="$(resolve_bin kubectl /usr/local/bin/kubectl)"; then
  kubectl_rc=0
  kubectl_log="$("$KUSTOMIZE_BIN" build gitops/clusters/local | "$KUBECTL_BIN" apply --dry-run=client --validate=false -f - 2>&1 >/dev/null)" || kubectl_rc=$?
  if [ "$kubectl_rc" -eq 0 ] && ! printf '%s' "$kubectl_log" | grep -q 'unable to recognize'; then
    step_pass "kubectl-dry-run-client (gitops/clusters/local)"
  elif printf '%s' "$kubectl_log" | grep -qE 'connection refused|unable to connect|no such host|i/o timeout|error loading config file|permission denied'; then
    step_skip "kubectl-dry-run-client: no accessible kubeconfig/API server; kustomize render already validated"
  else
    step_fail "kubectl-dry-run-client" "kubectl apply --dry-run=client failed for gitops/clusters/local"
  fi
else
  step_fail "kubectl-dry-run-client" "kubectl or kustomize binary not found in PATH"
fi

# 5. kube-linter on gitops/
if KUBELINTER_BIN="$(resolve_bin kube-linter "$HOME/go/bin/kube-linter")"; then
  if "$KUBELINTER_BIN" lint --config .kube-linter.yaml gitops/ >/dev/null 2>&1; then
    step_pass "kube-linter (gitops/)"
  else
    "$KUBELINTER_BIN" lint --config .kube-linter.yaml gitops/ >&2 || true
    step_fail "kube-linter" "lint findings detected in gitops/"
  fi
else
  step_fail "kube-linter" "kube-linter binary not found in PATH or \$HOME/go/bin"
fi

# 6. Conftest policy unit verification + manifest evaluation
if CONFTEST_BIN="$(resolve_bin conftest "$HOME/.local/bin/conftest")"; then
  if ! "$CONFTEST_BIN" verify --policy policy/conftest >/dev/null 2>&1; then
    "$CONFTEST_BIN" verify --policy policy/conftest >&2 || true
    step_fail "conftest-verify" "policy/conftest unit tests failed"
  else
    manifest_list="$(find gitops infrastructure examples -type f \( -name '*.yaml' -o -name '*.yml' \) | sort)"
    if [ -z "$manifest_list" ]; then
      step_fail "conftest-test" "no YAML manifests found under gitops/ infrastructure/ examples/"
    else
      # shellcheck disable=SC2086
      if "$CONFTEST_BIN" test --policy policy/conftest $manifest_list >/dev/null 2>&1; then
        manifest_count="$(printf '%s\n' "$manifest_list" | wc -l | tr -d ' ')"
        step_pass "conftest (verify + $manifest_count manifests)"
      else
        # shellcheck disable=SC2086
        "$CONFTEST_BIN" test --policy policy/conftest $manifest_list >&2 || true
        step_fail "conftest-test" "policy/conftest violations found"
      fi
    fi
  fi
else
  step_fail "conftest" "conftest binary not found in PATH or \$HOME/.local/bin"
fi

# 7. ShellCheck on tracked shell scripts
if SHELLCHECK_BIN="$(resolve_bin shellcheck /usr/bin/shellcheck)"; then
  sh_list="$(find scripts infrastructure .claude/hooks .codex/hooks .agents/skills -maxdepth 3 -type f -name '*.sh' 2>/dev/null | sort)"
  if [ -z "$sh_list" ]; then
    step_pass "shellcheck (0 scripts)"
  else
    # shellcheck disable=SC2086
    if "$SHELLCHECK_BIN" $sh_list >/dev/null 2>&1; then
      sh_count="$(printf '%s\n' "$sh_list" | wc -l | tr -d ' ')"
      step_pass "shellcheck ($sh_count scripts)"
    else
      # shellcheck disable=SC2086
      "$SHELLCHECK_BIN" $sh_list >&2 || true
      step_fail "shellcheck" "shell lint issues detected"
    fi
  fi
else
  step_fail "shellcheck" "shellcheck binary not found in PATH"
fi

# 8. Tracked permanent root folder README.md drift & root directory whitelist (#5, #20)
readme_missing=""
for root_dir_name in docs examples gitops infrastructure policy scripts secrets tests; do
  if [ -d "$ROOT_DIR/$root_dir_name" ] && [ ! -s "$ROOT_DIR/$root_dir_name/README.md" ]; then
    readme_missing="$readme_missing $root_dir_name/README.md"
  fi
done
unknown_roots=""
for entry in "$ROOT_DIR"/* "$ROOT_DIR"/.*; do
  [ -d "$entry" ] || continue
  base="$(basename -- "$entry")"
  case "$base" in
  . | .. | .git | .github | .agents | .claude | .codex | .worktrees | .workspace-memory | .workspace-sessions | .workspace-tmp | .rtk | .ruff_cache | .pytest_cache | docs | examples | gitops | infrastructure | policy | scripts | secrets | tests | graphify-out)
    ;;
  *)
    unknown_roots="$unknown_roots $base/"
    ;;
  esac
done
if [ -n "$readme_missing" ] || [ -n "$unknown_roots" ]; then
  step_fail "root-readme-and-whitelist" "missing_readme=[${readme_missing# }] unknown_root_dirs=[${unknown_roots# }]"
else
  step_pass "root-readme-and-whitelist (8/8 permanent roots)"
fi

# 9. Cross-provider skill mirror parity (.agents/skills <-> .claude/skills) (#14)
if [ -d "$ROOT_DIR/.agents/skills" ] && [ -d "$ROOT_DIR/.claude/skills" ]; then
  if diff -rq "$ROOT_DIR/.agents/skills" "$ROOT_DIR/.claude/skills" >/dev/null 2>&1; then
    step_pass "skill-mirror-parity (.agents/skills <-> .claude/skills)"
  else
    diff -rq "$ROOT_DIR/.agents/skills" "$ROOT_DIR/.claude/skills" >&2 || true
    step_fail "skill-mirror-parity" ".claude/skills drifted from .agents/skills"
  fi
else
  step_fail "skill-mirror-parity" "missing .agents/skills or .claude/skills"
fi

# 10. 4-layer AI Agent Sandbox self-test (scripts/sandbox-check.sh)
if [ -f "$SCRIPT_DIR/sandbox-check.sh" ]; then
  if command -v bwrap >/dev/null 2>&1; then
    if bash "$SCRIPT_DIR/sandbox-check.sh" >/dev/null 2>&1; then
      step_pass "sandbox-check (5/5 bwrap isolation tests)"
    else
      bash "$SCRIPT_DIR/sandbox-check.sh" >&2 || true
      step_fail "sandbox-check" "one or more sandbox isolation tests failed"
    fi
  else
    step_skip "sandbox-check: bwrap not installed on this runner"
  fi
else
  step_fail "sandbox-check" "scripts/sandbox-check.sh not found"
fi

ELAPSED="$(($(date +%s) - START_TS))"
if [ "$FAILURES" -ne 0 ]; then
  printf 'FAIL verify-fast (%d failed, %d passed, %d skipped, %ss)\n' "$FAILURES" "$PASSED" "$SKIPPED" "$ELAPSED" >&2
  exit 1
fi

printf 'PASS verify-fast (%d passed, %d skipped, %ss)\n' "$PASSED" "$SKIPPED" "$ELAPSED"
