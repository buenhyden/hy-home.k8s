#!/usr/bin/env bash
# validate-k8s-manifests.sh — YAML syntax check on gitops/ and infrastructure/
# Idempotent: safe to run multiple times.
# Usage: bash scripts/validate-k8s-manifests.sh [repo-root] [--changed-path=PATH ...]
#
# kube-linter is owned by the pinned pre-commit hook, which installs the tool it
# needs and therefore reports a real result in every environment. Running it a
# second time here added no coverage and, because the copy was optional, it
# reported a clean manifest result in any environment that simply lacked the
# binary. This script owns manifest YAML syntax, which is the part the affected
# and staged lanes need and pre-commit does not cover there.
set -euo pipefail
VALIDATION_PYTHON="${HY_HOME_K8S_VALIDATION_PYTHON:-python3}"

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_INPUT="${1:-${PROJECT_DIR}}"
if (($#)); then shift; fi
EXIT_CODE=0

if [[ ! -d "$TARGET_INPUT" ]]; then
  echo "ERR repo root does not exist: $TARGET_INPUT" >&2
  exit 1
fi

TARGET="$(cd "$TARGET_INPUT" && pwd)"

for required_dir in gitops infrastructure; do
  if [[ ! -d "$TARGET/$required_dir" ]]; then
    echo "ERR expected repo root at $TARGET_INPUT; missing $required_dir/ under that root" >&2
    echo "Usage: bash scripts/validate-k8s-manifests.sh [repo-root] [--changed-path=PATH ...]" >&2
    exit 1
  fi
done

if ! command -v "$VALIDATION_PYTHON" &>/dev/null; then
  echo "ERR python3 is required for YAML syntax validation" >&2
  exit 1
fi

if ! "$VALIDATION_PYTHON" -c 'import yaml' &>/dev/null; then
  echo "ERR python3 PyYAML package is required for YAML syntax validation" >&2
  exit 1
fi

target_list=$(mktemp)
trap 'rm -f "$target_list"' EXIT
"$VALIDATION_PYTHON" "$PROJECT_DIR/scripts/validation/platform/assurance.py" --root "$TARGET" --manifest-paths "$@" >"$target_list"
mapfile -d '' -t relative_files <"$target_list"
YAML_FILES=()
for relative in "${relative_files[@]}"; do
  YAML_FILES+=("$TARGET/$relative")
done
if ((${#YAML_FILES[@]} == 0)); then
  if (($#)); then
    echo 'MANIFEST-NOT_APPLICABLE: no selected manifests'
    exit 0
  fi
  echo "ERR no YAML manifests matched under repo root: $TARGET" >&2
  exit 1
fi

echo "=== validate-k8s-manifests ==="
echo "Target : $TARGET"
echo "Files  : ${#YAML_FILES[@]}"

# YAML syntax check in a single Python process to avoid O(N) interpreter startups.
echo ""
echo "--- YAML syntax check ---"
if ! "$VALIDATION_PYTHON" - "${YAML_FILES[@]}" <<'PY'; then
import sys
import yaml

failed = False
for path in sys.argv[1:]:
    try:
        with open(path, "r", encoding="utf-8") as handle:
            list(yaml.safe_load_all(handle))
        print(f"  OK  {path}")
    except Exception as exc:
        print(exc)
        print(f"  ERR {path}")
        failed = True
sys.exit(1 if failed else 0)
PY
  EXIT_CODE=1
fi

echo ""
echo "=== done (exit: $EXIT_CODE) ==="
exit $EXIT_CODE
