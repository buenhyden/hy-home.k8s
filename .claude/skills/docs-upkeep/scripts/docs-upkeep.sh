#!/usr/bin/env bash
# docs-upkeep.sh — Native POSIX-compatible documentation hygiene scanner for hy-home.k8s
# Usage: bash .agents/skills/docs-upkeep/scripts/docs-upkeep.sh [--max-lines N] [--help]
set -eu

MAX_LINES=450

usage() {
  cat <<'EOF'
Usage: bash .agents/skills/docs-upkeep/scripts/docs-upkeep.sh [--max-lines N] [--help]

Scans docs/ (excluding docs/98.archive/ and docs/99.templates/02.templates/) and root dirs for:
  1. Forbidden legacy paths (.agent/, docs/02.architecture/, GEMINI.md, CLAUDE.local.md, CODEX.md)
  2. Tracked permanent root directory README.md presence (#5)
  3. Cross-provider skill mirror parity (.agents/skills <-> .claude/skills) (#14)
  4. Oversized documents exceeding --max-lines (default: 450)
  5. Documents missing YAML frontmatter `updated:` field or carrying non-archive deprecated/retired status
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
  --max-lines)
    shift
    MAX_LINES="${1:-450}"
    ;;
  -h | --help)
    usage
    exit 0
    ;;
  *)
    printf 'ERR docs-upkeep: unknown argument: %s\n' "$1" >&2
    exit 2
    ;;
  esac
  shift
done

SCRIPT_DIR="$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)"
ROOT_DIR="$(CDPATH='' cd -- "$SCRIPT_DIR/../../../.." && pwd)"
cd "$ROOT_DIR"

legacy_hits=0
for legacy_path in .agent .gemini .cursor .windsurf .workspace .workspace-test docs/02.architecture GEMINI.md AGENTS.override.md CLAUDE.local.md .codex/CODEX.md; do
  if [ -e "$ROOT_DIR/$legacy_path" ] || [ -L "$ROOT_DIR/$legacy_path" ]; then
    printf '[FAIL] legacy-path: %s\n' "$legacy_path" >&2
    legacy_hits=$((legacy_hits + 1))
  fi
done

if [ "$legacy_hits" -gt 0 ]; then
  printf 'FAIL docs-upkeep: %d forbidden legacy path(s) present\n' "$legacy_hits" >&2
  exit 2
fi

missing_root_readmes=0
for root_folder in docs examples gitops infrastructure policy scripts secrets tests; do
  if [ -d "$ROOT_DIR/$root_folder" ] && [ ! -s "$ROOT_DIR/$root_folder/README.md" ]; then
    printf '[FAIL] missing-root-readme: %s/README.md\n' "$root_folder" >&2
    missing_root_readmes=$((missing_root_readmes + 1))
  fi
done
if [ "$missing_root_readmes" -gt 0 ]; then
  printf 'FAIL docs-upkeep: %d permanent root folder(s) missing README.md\n' "$missing_root_readmes" >&2
  exit 2
fi

if [ -d "$ROOT_DIR/.agents/skills" ] && [ -d "$ROOT_DIR/.claude/skills" ]; then
  if ! diff -rq "$ROOT_DIR/.agents/skills" "$ROOT_DIR/.claude/skills" >/dev/null 2>&1; then
    printf '[FAIL] skill-mirror-drift: .claude/skills differs from .agents/skills\n' >&2
    exit 2
  fi
fi

checked=0
oversized=0
missing_updated=0
deprecated_active=0

while IFS= read -r doc; do
  [ -n "$doc" ] || continue
  checked=$((checked + 1))
  lines="$(wc -l <"$doc" | tr -d ' ')"
  if [ "$lines" -gt "$MAX_LINES" ]; then
    printf '[WARN] oversized (%s lines > %s): %s\n' "$lines" "$MAX_LINES" "$doc"
    oversized=$((oversized + 1))
  fi
  base="$(basename -- "$doc")"
  if [ "$base" != "AGENTS.md" ] && [ "$base" != "CLAUDE.md" ]; then
    if ! head -n 20 "$doc" | grep -qE '^updated:'; then
      printf '[WARN] missing-updated-frontmatter: %s\n' "$doc"
      missing_updated=$((missing_updated + 1))
    fi
    if head -n 20 "$doc" | grep -qE '^status:[[:space:]]*"?(deprecated|retired|superseded)"?'; then
      printf '[WARN] non-archive-deprecated: %s\n' "$doc"
      deprecated_active=$((deprecated_active + 1))
    fi
  fi
done <<EOF
$(find docs -path docs/98.archive -prune -o -path docs/99.templates/02.templates -prune -o -type f -name '*.md' -print | sort)
EOF

printf 'PASS docs-upkeep: checked=%d oversized=%d missing_updated=%d deprecated=%d root_readmes_ok=8/8 legacy=%d\n' \
  "$checked" "$oversized" "$missing_updated" "$deprecated_active" "$legacy_hits"
