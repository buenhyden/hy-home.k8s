#!/usr/bin/env bash
# validate-policy-gates.sh — run the Conftest deployment-safety policy
# Usage: bash scripts/validate-policy-gates.sh [repo-root] [--changed-path=PATH ...]
#
# Conftest is required, not optional. A second built-in implementation of the
# same rules used to run alongside it, which meant the gate could report a
# clean result from an engine that had never evaluated the owning policy.
# `policy/conftest/` is now the only owner of these rules.
set -euo pipefail
VALIDATION_PYTHON="${HY_HOME_K8S_VALIDATION_PYTHON:-python3}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEFAULT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

usage() {
  printf 'Usage: bash scripts/validate-policy-gates.sh [repo-root] [--changed-path=PATH ...]\n'
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

ROOT_INPUT="${1:-$DEFAULT_ROOT}"
if (($#)); then shift; fi
if [[ ! -d "$ROOT_INPUT" ]]; then
  echo "ERR repo root does not exist: $ROOT_INPUT" >&2
  exit 1
fi
ROOT_DIR="$(cd "$ROOT_INPUT" && pwd)"
POLICY_DIR="$ROOT_DIR/policy/conftest"

for required_path in \
  "$ROOT_DIR/gitops" \
  "$ROOT_DIR/infrastructure" \
  "$ROOT_DIR/examples" \
  "$POLICY_DIR"; do
  if [[ ! -e "$required_path" ]]; then
    echo "ERR expected repo root at $ROOT_INPUT; missing ${required_path#"$ROOT_DIR"/}" >&2
    usage >&2
    exit 1
  fi
done

target_list=$(mktemp)
trap 'rm -f "$target_list"' EXIT
"$VALIDATION_PYTHON" "$SCRIPT_DIR/validation/platform/assurance.py" --root "$ROOT_DIR" --manifest-paths "$@" >"$target_list"
mapfile -d '' -t relative_targets <"$target_list"
# Conftest splits documents at a bare "---" between ordinary newlines only and
# may stop at the first complete value. Whatever it would not read, such as a
# broken document or a Secret, must not pass, so every document is parsed here.
(
  cd "$ROOT_DIR"
  "$VALIDATION_PYTHON" -I - "${relative_targets[@]}" <<'PY'
import re
import sys

import yaml

failed = False
for name in sys.argv[1:]:
    try:
        with open(name, "rb") as handle:
            text = handle.read().decode("utf-8")
        # Parse only: building values refuses some that Kubernetes accepts.
        for _ in yaml.compose_all(text, Loader=yaml.SafeLoader):
            pass
    except (OSError, UnicodeError, yaml.YAMLError) as error:
        print(f"ERR {name}: not readable as YAML: {type(error).__name__}", file=sys.stderr)
        failed = True
        continue
    if re.search("[\r\x85\u2028\u2029]", text) or re.search(r"(?m)^(?:---.+|\.\.\.)", text):
        print(
            f"ERR {name}: use LF line ends and separate documents with a bare ---",
            file=sys.stderr,
        )
        failed = True
sys.exit(failed)
PY
)

POLICY_TARGETS=()
for relative in "${relative_targets[@]}"; do
  POLICY_TARGETS+=("$ROOT_DIR/$relative")
done
if ((${#POLICY_TARGETS[@]} == 0)); then
  if (($#)); then
    echo 'POLICY-NOT_APPLICABLE: no selected manifests'
    exit 0
  fi
  echo 'ERR no policy target YAML files found' >&2
  exit 1
fi

# The validation runner resolves and validates the executable, then names it
# here. A direct invocation falls back to the caller's search path.
CONFTEST="${HY_HOME_K8S_CONFTEST_EXECUTABLE:-}"
if [[ -z "$CONFTEST" ]]; then
  CONFTEST="$(command -v conftest || true)"
fi
# Without a host binary, run the same release as CI from its official image,
# pinned by digest, with no network and the repository mounted read-only.
CONFTEST_IMAGE="openpolicyagent/conftest:v0.69.0@sha256:a38ba21668929a00dce2fe6ee43d1312228340bce5fd243f47dd0ce90516e558"
CONFTEST_MODE="binary"
if [[ -z "$CONFTEST" || ! -x "$CONFTEST" ]]; then
  if command -v docker >/dev/null 2>&1 && docker info >/dev/null 2>&1; then
    CONFTEST_MODE="container"
  else
    echo "ERR conftest is required for policy validation and was not found" >&2
    echo "    install it on the system path or at ~/.local/bin/conftest," >&2
    echo "    or make a Docker daemon available to run $CONFTEST_IMAGE" >&2
    exit 1
  fi
fi

run_conftest() {
  if [[ "$CONFTEST_MODE" == "binary" ]]; then
    "$CONFTEST" "$@"
    return
  fi
  docker run --rm --network none --read-only --tmpfs /tmp \
    --user "$(id -u):$(id -g)" \
    -v "$ROOT_DIR:/project:ro" -w /project \
    "$CONFTEST_IMAGE" "$@"
}

echo "=== validate-policy-gates ==="
echo "Target : $ROOT_DIR"
echo "Policy : $POLICY_DIR"
echo "Files  : ${#POLICY_TARGETS[@]}"
echo "Engine : conftest ($CONFTEST_MODE)"
echo ""

# Prove the rules still fire before trusting a clean manifest result.
echo "--- conftest verify ---"
if [[ "$CONFTEST_MODE" == "container" ]]; then
  # The container sees the repository at /project, so pass relative paths.
  POLICY_ARG="policy/conftest"
  POLICY_TARGETS=("${POLICY_TARGETS[@]#"$ROOT_DIR"/}")
else
  POLICY_ARG="$POLICY_DIR"
fi
run_conftest verify --policy "$POLICY_ARG"

echo ""
echo "--- conftest test ---"
run_conftest test --policy "$POLICY_ARG" "${POLICY_TARGETS[@]}"

echo ""
echo "=== done (exit: 0) ==="
